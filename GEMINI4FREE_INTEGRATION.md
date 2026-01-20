# Gemini4Free Integration for Project Aegis

This document describes the Gemini4Free integration that allows Project Aegis to use Gemini AI models without requiring an API key through a reverse proxy service.

## Overview

Gemini4Free is a reverse proxy service that provides free access to Google Gemini AI models. It authenticates using browser cookies and forwards requests to Google's Gemini API, making it compatible with existing OpenAI-compatible clients.

## Architecture

The integration consists of:

1. **Gemini4Free Service** (`gemini4free/`) - A FastAPI-based reverse proxy
2. **Wrapper Module** (`gemini4free/gemini_wrapper.py`) - n8n-compatible wrapper
3. **Workflow Integration** - Conditional routing in n8n workflows
4. **Environment Configuration** - Toggle between real API and reverse proxy

## Components

### 1. Gemini4Free Service

**Path**: `gemini4free/server.py`

Provides two API endpoints:
- `POST /v1/chat/completions` - OpenAI-compatible format
- `POST /v1beta/models/{model}:generateContent` - Gemini-native format

**Features**:
- Automatic cookie-based authentication
- Request/response format conversion
- Health monitoring endpoint
- Configurable logging

### 2. Client Implementation

**Path**: `gemini4free/gemini_client.py`

Handles authentication and communication with Google's Gemini API:
- Browser automation for cookie acquisition
- Automatic token refresh
- Support for both authenticated and simulation modes
- Rate limiting and retry logic

### 3. n8n Wrapper

**Path**: `gemini4free/gemini_wrapper.py`

Provides n8n-compatible interfaces:
- `Gemini4FreeWrapper` - Direct async interface
- `GeminiAPIAdapter` - OpenAI-compatible adapter
- Environment-based configuration

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# Gemini4Free Configuration
USE_GEMINI4FREE=true
GEMINI4FREE_URL=http://gemini4free:8000
GEMINI_MODEL_FLASH=gemini-2.5-flash
GEMINI_MODEL_PRO=gemini-2.5-pro

# Optional: Only needed if not using Gemini4Free
GEMINI_API_KEY=your-api-key-here
```

### Docker Compose

The `gemini4free` service is automatically included in `docker-compose.yml`:

```yaml
gemini4free:
  build:
    context: ./gemini4free
    dockerfile: Dockerfile
  container_name: aegis-gemini4free
  ports:
    - "8001:8000"
  environment:
    - HOST=0.0.0.0
    - PORT=8000
    - LOG_LEVEL=info
```

## Usage

### Starting the Services

```bash
# Start all services including Gemini4Free
docker-compose up -d

# Verify Gemini4Free is running
curl http://localhost:8001/health
```

### Workflow Integration

The integration automatically routes requests based on the `USE_GEMINI4FREE` environment variable:

- **When `USE_GEMINI4FREE=true`**: Requests go to the Gemini4Free service
- **When `USE_GEMINI4FREE=false`**: Requests use the real Gemini API with `GEMINI_API_KEY`

### Manual API Usage

You can manually test the Gemini4Free service:

```bash
# Test OpenAI-compatible endpoint
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "Hello, world!"}],
    "temperature": 0.7
  }'

# Test Gemini-native endpoint
curl -X POST http://localhost:8001/v1beta/models/gemini-2.5-flash:generateContent \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{"parts": [{"text": "Hello, world!"}]}]
  }'
```

## Updated Workflows

### 1. Decide Sub-workflow

**File**: `workflows/decide-subworkflow.json`

Changes:
- Added "Use Gemini4Free?" conditional node
- Added "Gemini4Free Reasoning" HTTP Request node
- Routes between real API and reverse proxy based on environment

### 2. Reflector Sub-workflow

**File**: `workflows/reflector-subworkflow.json`

Changes:
- Added "Use Gemini4Free?" conditional node
- Added "Gemini4Free Flash Review" HTTP Request node
- Added "Use Gemini4Free for Correction?" conditional node
- Added "Gemini4Free Correction" HTTP Request node

## Security Considerations

### Benefits

1. **No API Key Exposure**: Eliminates need to store/manage Gemini API keys
2. **Rate Limiting**: Built-in rate limiting prevents abuse
3. **Network Isolation**: Service runs within Docker network
4. **Audit Logging**: All requests are logged for security review

### Limitations

1. **Service Reliability**: Dependent on reverse proxy availability
2. **Rate Limits**: Subject to reverse proxy rate limits
3. **Terms of Service**: May violate Google's Terms of Service
4. **No SLA**: No service level agreement for availability

## Troubleshooting

### Common Issues

#### 1. Service Not Responding

```bash
# Check if service is running
docker ps | grep gemini4free

# Check logs
docker logs aegis-gemini4free

# Restart service
docker-compose restart gemini4free
```

#### 2. Authentication Errors

The service automatically handles authentication, but if issues persist:

```bash
# Check authentication status
curl http://localhost:8001/health

# Restart to re-authenticate
docker-compose restart gemini4free
```

#### 3. Rate Limiting

If you encounter rate limits:

```bash
# Check current rate limit status (if implemented)
curl http://localhost:8001/rate-limit-status

# Reduce request frequency in workflows
# Adjust workflow timing in n8n
```

### Health Checks

The service provides health monitoring:

```bash
# Basic health check
curl http://localhost:8001/health

# Expected response
{
  "status": "healthy",
  "service": "gemini4free",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Log Analysis

View service logs:

```bash
# Real-time logs
docker logs -f aegis-gemini4free

# Recent logs with timestamps
docker logs --tail 100 -t aegis-gemini4free
```

## Performance

### Benchmarks

Expected performance metrics:
- **Latency**: ~500-1000ms per request
- **Throughput**: ~10-20 requests per minute
- **Uptime**: >99% (dependent on proxy service)

### Optimization

To optimize performance:

1. **Enable Caching**: Use Redis for response caching
2. **Batch Requests**: Combine multiple prompts when possible
3. **Connection Pooling**: Reuse HTTP connections
4. **Monitor Resource Usage**: Scale based on load

## Monitoring

### Metrics

Key metrics to monitor:
- Request latency
- Error rates
- Authentication status
- Rate limit utilization

### Alerts

Set up alerts for:
- Service downtime
- High error rates (>5%)
- Authentication failures
- Rate limit exceeded

## Compliance and Legal

### Important Notice

This integration uses a reverse proxy service that may:
- Violate Google's Terms of Service
- Be subject to rate limiting or blocking
- Not be suitable for production use
- Change or become unavailable without notice

### Recommendations

1. **Development/Testing**: Use Gemini4Free for development and testing
2. **Production**: Use official Gemini API with proper API keys
3. **Compliance**: Review and comply with Google's Terms of Service
4. **Backup**: Maintain fallback to official API

## Migration

### Switching Between Modes

To switch from Gemini4Free to official API:

```bash
# Edit .env file
USE_GEMINI4FREE=false
GEMINI_API_KEY=your-official-api-key

# Restart services
docker-compose restart n8n
```

### Fallback Configuration

For critical production use, implement fallback logic:

```javascript
// Pseudo-code for fallback
if (gemini4FreeFails) {
  switchToOfficialAPI();
  logFallbackEvent();
}
```

## Future Enhancements

Potential improvements:
1. **Multi-Provider Support**: Add support for other free AI services
2. **Intelligent Routing**: Automatic failover based on performance
3. **Caching Layer**: Redis-based response caching
4. **Metrics Dashboard**: Real-time performance monitoring
5. **Load Balancing**: Distribute requests across multiple proxy instances

## Contributing

When contributing to this integration:

1. **Security First**: Never expose credentials or authentication tokens
2. **Error Handling**: Implement robust error handling and logging
3. **Testing**: Test with various Gemini models and request formats
4. **Documentation**: Update this document for any changes
5. **Compliance**: Ensure changes comply with relevant Terms of Service

## Support

For issues with:
- **Gemini4Free Service**: Check the service repository or logs
- **n8n Integration**: Review workflow configurations
- **Docker Setup**: Check container logs and network connectivity
- **Authentication**: Verify service health and connectivity

## Version History

- **v1.0.0**: Initial Gemini4Free integration
  - Basic reverse proxy functionality
  - OpenAI-compatible API
  - n8n workflow integration
  - Environment-based routing

---

**Note**: This integration is provided for educational and development purposes. Users should review and comply with all applicable Terms of Service and usage policies.