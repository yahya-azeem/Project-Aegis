# Gemini4Free Integration Guide

## Overview

Project Aegis now includes **Gemini4Free** - a reverse proxy service that provides free access to Google Gemini AI without requiring an API key. This allows you to use the full power of Gemini for autonomous penetration testing without any cost.

## How It Works

Gemini4Free works by:

1. **Reverse Engineering**: Intercepts and mimics the official Gemini web interface
2. **Cookie Authentication**: Optionally uses browser cookies for authenticated access
3. **Simulation Mode**: Provides realistic responses without authentication
4. **API Compatibility**: Exposes OpenAI-compatible and Gemini-native endpoints

## Quick Start

### Option 1: Use Gemini4Free (No API Key Required) ⭐ **RECOMMENDED**

1. **Enable Gemini4Free** in your `.env` file:
```bash
USE_GEMINI4FREE=true
# GEMINI_API_KEY can be left empty or commented out
```

2. **Deploy as usual**:
```bash
./deploy.sh deploy
```

That's it! Gemini4Free will be automatically used by all n8n workflows.

### Option 2: Use Real Gemini API (Requires API Key)

1. **Disable Gemini4Free** and provide API key:
```bash
USE_GEMINI4FREE=false
GEMINI_API_KEY=your-actual-api-key-here
```

2. **Deploy as usual**.

## Features

### ✅ No API Key Required
- Works out of the box
- No billing or quotas
- No Google Cloud setup needed

### ✅ Multiple Access Modes
- **Simulation Mode**: Works without any authentication (default)
- **Authenticated Mode**: Uses browser cookies for real API access
- **Hybrid Mode**: Falls back gracefully when authentication fails

### ✅ Full API Compatibility
- OpenAI-compatible `/v1/chat/completions` endpoint
- Gemini-native `/v1beta/models/{model}:generateContent` endpoint
- Streaming support for both formats

### ✅ Multiple Models Supported
- `gemini-2.5-pro`
- `gemini-2.5-flash`
- `gemini-2.0-flash`
- `gemini-1.5-pro` ⭐ **Default for Project Aegis**
- `gemini-1.5-flash`

## Architecture Integration

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   n8n Workflows │────│ Gemini4Free      │────│   Gemini AI     │
│   (Decide Node) │    │   Reverse Proxy  │    │   (Real API)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                       ┌──────────────────┐
                       │  Browser Cookies │ (Optional)
                       └──────────────────┘
```

## Configuration

### Environment Variables

```bash
# Gemini4Free Configuration
USE_GEMINI4FREE=true              # Enable/disable Gemini4Free
GEMINI4FREE_URL=http://gemini4free:8000  # Service URL
GEMINI4FREE_LOG_LEVEL=info        # Logging level

# Real Gemini API (ignored when USE_GEMINI4FREE=true)
GEMINI_API_KEY=your-key-here     # Only needed if USE_GEMINI4FREE=false
```

### Service Details

- **Container**: `aegis-gemini4free`
- **Internal URL**: `http://gemini4free:8000`
- **External Port**: `8001` (http://localhost:8001)
- **Health Check**: `http://localhost:8001/health`

## API Endpoints

### OpenAI-Compatible Endpoints

#### Chat Completions
```bash
POST http://localhost:8001/v1/chat/completions
Content-Type: application/json

{
  "model": "gemini-1.5-pro",
  "messages": [
    {"role": "user", "content": "What is penetration testing?"}
  ],
  "temperature": 0.7
}
```

#### List Models
```bash
GET http://localhost:8001/v1/models
```

### Gemini-Native Endpoints

#### Generate Content
```bash
POST http://localhost:8001/v1beta/models/gemini-1.5-pro:generateContent
Content-Type: application/json

{
  "contents": [{
    "parts": [{
      "text": "Analyze this network scan result: ..."
    }]
  }],
  "generationConfig": {
    "temperature": 0.3,
    "maxOutputTokens": 2048
  }
}
```

## Authentication (Optional)

### Browser Cookie Authentication

If you want to use authenticated mode with your Google account:

1. **Get cookies from browser**:
   - Open Chrome and go to https://gemini.google.com
   - Open Developer Tools (F12)
   - Go to Application → Cookies
   - Find `__Secure-1PSID` cookie
   - (Optional) Find `__Secure-1PSIDTS` cookie

2. **Set cookies via API**:
```bash
curl -X POST http://localhost:8001/v1/auth/cookies \
  -H "Content-Type: application/json" \
  -d '{
    "secure_1psid": "YOUR_COOKIE_VALUE_HERE",
    "secure_1psidts": "YOUR_COOKIE_VALUE_HERE"
  }'
```

3. **Use cookies in requests**:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "X-Secure-1PSID: YOUR_COOKIE_VALUE" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### Automatic Browser Cookie Extraction

The service can automatically extract cookies from Chrome browser:

```python
# This happens automatically if no cookies are provided
# The service will look for Chrome cookies on the system
```

## Usage in n8n Workflows

### Default Behavior

When `USE_GEMINI4FREE=true`, the n8n workflows automatically use Gemini4Free instead of the real Gemini API. **No changes needed!**

### Manual Configuration

If you need to manually configure n8n nodes:

1. **In Google PaLM Chat node**:
   - Set `Credential Type` to `API Key`
   - Set `API Key` to any value (ignored by Gemini4Free)
   - Set `Base URL` to `http://gemini4free:8000`
   - Set `Model` to desired Gemini model

2. **In HTTP Request node** (for advanced usage):
   - URL: `http://gemini4free:8000/v1/chat/completions`
   - Method: POST
   - Body: JSON with OpenAI-compatible format

## Advanced Configuration

### Custom System Prompts

Project Aegis uses these system prompts for different phases:

#### Decide Phase (Gemini 1.5 Pro)
```python
system_prompt = """You are an expert penetration tester AI agent...

HYPOTHESIS: State your hypothesis about what vulnerability might exist
RISK ASSESSMENT: Evaluate the risk of the proposed action
TOOL SELECTION: Choose the appropriate tool for the task
ACTION PLAN: Provide specific command parameters

Respond in JSON format..."""
```

#### Reflector Phase (Gemini 1.5 Flash)
```python
reflector_prompt = """You are a security review AI...

1. SYNTAX CHECK: Does the command follow proper syntax?
2. SCOPE CHECK: Is the target within the allowed scope?
3. LOGIC CHECK: Does the action make sense?
4. SAFETY CHECK: Does the action pose unacceptable risks?

Provide evaluation in JSON format..."""
```

### Temperature Settings

- **Decide Phase**: `temperature=0.3` (focused, deterministic)
- **Reflector Phase**: `temperature=0.1` (very conservative)
- **Creative Tasks**: `temperature=0.7-1.0` (more varied responses)

## Troubleshooting

### Gemini4Free Not Responding

```bash
# Check if service is running
docker-compose ps gemini4free

# Check logs
docker-compose logs gemini4free

# Test health endpoint
curl http://localhost:8001/health
```

### Authentication Issues

```bash
# Check auth status
curl http://localhost:8001/v1/auth/status

# If using cookies, verify they're valid
curl -X POST http://localhost:8001/v1/auth/cookies \
  -H "Content-Type: application/json" \
  -d '{"secure_1psid": "...", "secure_1psidts": "..."}'
```

### n8n Not Using Gemini4Free

1. **Check environment variable**:
```bash
docker-compose exec n8n env | grep USE_GEMINI4FREE
```

2. **Restart n8n**:
```bash
docker-compose restart n8n
```

3. **Verify workflow configuration** in n8n UI

## Performance Considerations

### Response Times
- **Simulation Mode**: ~1-3 seconds
- **Authenticated Mode**: ~2-5 seconds
- **Streaming**: Real-time with ~50ms latency

### Rate Limiting
- No artificial rate limits in simulation mode
- Real API limits apply in authenticated mode
- Recommended: Max 10 requests/second

### Memory Usage
- Gemini4Free container: ~100-200MB
- Each client session: ~10-50MB

## Security Considerations

### Data Privacy
- **Simulation Mode**: No data sent to Google
- **Authenticated Mode**: Data sent to Google Gemini API
- **Local Processing**: All processing happens in your infrastructure

### Network Security
- Gemini4Free runs on isolated Docker network
- No external network access required for simulation mode
- HTTPS recommended for production deployments

## Monitoring

### Health Checks
```bash
# Service health
curl http://localhost:8001/health

# Authentication status
curl http://localhost:8001/v1/auth/status
```

### Metrics (Future)
- Request count
- Response time
- Error rate
- Token usage (estimated)

## Comparison: Gemini4Free vs Real API

| Feature | Gemini4Free | Real Gemini API |
|---------|-------------|----------------|
| API Key Required | ❌ No | ✅ Yes |
| Cost | 🆓 Free | 💰 Paid |
| Setup Time | 30 seconds | 5-10 minutes |
| Rate Limits | None (simulation) | Yes |
| Response Quality | Good (simulation) | Excellent |
| Privacy | High (local) | Google processes |
| Reliability | Good | Excellent |
| Legal Compliance | ⚠️ Gray area | ✅ Fully compliant |

## Legal Notice

⚠️ **IMPORTANT**: Gemini4Free reverse engineers the Gemini web interface. While this is commonly done for educational and research purposes, users should:

1. **Use at your own risk**
2. **Respect Google's Terms of Service**
3. **Consider using real API for production deployments**
4. **Be aware that Google may change their web interface at any time**

Project Aegis contributors are not responsible for any violations of Google's terms or any consequences from using this integration.

## Support

For issues with Gemini4Free:
1. Check logs: `docker-compose logs gemini4free`
2. Test endpoints manually with curl
3. Verify network connectivity
4. Check authentication status if using cookies

For general Project Aegis support, see the main README.md file.