# Gemini4Free Enhanced 🔓🚀

**A reverse-engineered API for Google Gemini AI - Now with Cookie Authentication!**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6+-green.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> ⚠️ **Disclaimer**: This tool is for educational purposes. It allows you to use your own Google account's Gemini features through a reverse-engineered API. Please comply with Google's Terms of Service.

## ✨ What's New in v2.0

🔑 **Cookie Authentication** - Use your own Google account to access Gemini Pro features  
🍪 **Browser Cookie Support** - Automatically extracts cookies or manual input  
🎯 **Dual Mode Operation** - Works with or without authentication  
📊 **Auth Status API** - Check if you're authenticated  
🚀 **Enhanced Stability** - Better error handling and fallback modes  

## 🎯 Two Modes of Operation

### 1. Simulation Mode (Default) 🎮
- No authentication required
- Simulated responses that match Gemini API format
- Perfect for testing and development
- Works out of the box

### 2. Authenticated Mode 🔓
- Use your own Google account cookies
- Access your paid Gemini Pro features
- Real responses from Gemini
- Higher rate limits
- Better response quality

## 📦 Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/gemini4free.git
cd gemini4free

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the server
python server.py

# Server runs on http://localhost:8000
```

## 🔐 Cookie Authentication Guide

### How to Get Your Cookies

1. **Log in to Gemini**
   ```
   Go to https://gemini.google.com
   Sign in with your Google account
   Ensure you have Gemini Pro access
   ```

2. **Open Developer Tools**
   ```
   Press F12 (or right-click → Inspect)
   Go to Application tab (Chrome/Edge)
   Or Storage tab (Firefox)
   ```

3. **Find the Cookies**
   ```
   Expand "Cookies" in the sidebar
   Click on "https://gemini.google.com"
   Look for:
   • __Secure-1PSID (required) - main auth cookie
   • __Secure-1PSIDTS (optional) - session cookie
   ```

4. **Copy Cookie Values**
   ```
   Copy the entire value of each cookie
   Store them securely (like passwords!)
   ```

### Using Your Cookies

#### Option A: Via API Endpoint
```python
import httpx

# Set your cookies
response = httpx.post(
    "http://localhost:8000/v1/auth/cookies",
    json={
        "secure_1psid": "your_cookie_here",
        "secure_1psidts": "your_optional_cookie_here"
    }
)

# Now all requests will use your authenticated session
chat_response = httpx.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Authorization": "Bearer free"},
    json={"model": "gemini-2.5-pro", "messages": [...]}
)
```

#### Option B: Via Headers (Per Request)
```python
headers = {
    "Authorization": "Bearer free",
    "X-Secure-1PSID": "your_cookie_here",
    "X-Secure-1PSIDTS": "your_optional_cookie_here"
}

response = httpx.post(
    "http://localhost:8000/v1/chat/completions",
    headers=headers,
    json={"model": "gemini-2.5-pro", "messages": [...]}
)
```

#### Option C: Environment Variables
```bash
export GEMINI_SECURE_1PSID="your_cookie_here"
export GEMINI_SECURE_1PSIDTS="your_optional_cookie_here"
python your_script.py
```

### Check Authentication Status
```bash
curl http://localhost:8000/v1/auth/status
```

Response:
```json
{
  "authenticated": true,
  "session_id": "uuid-here",
  "mode": "authenticated"
}
```

## 📡 API Endpoints

### Authentication Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/auth/cookies` | Set authentication cookies |
| `GET` | `/v1/auth/status` | Check auth status |

### OpenAI-Compatible Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/chat/completions` | Chat completions |
| `GET` | `/v1/models` | List available models |

### Native Gemini Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1beta/models/{model}:generateContent` | Generate content |
| `POST` | `/v1beta/models/{model}:streamGenerateContent` | Stream content |

### Utility Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | API information |
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Interactive documentation |

## 💡 Usage Examples

### Basic Usage (No Auth)
```python
import httpx

# No cookies needed - simulation mode
response = httpx.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Authorization": "Bearer free"},
    json={
        "model": "gemini-2.5-pro",
        "messages": [{"role": "user", "content": "Hello!"}]
    }
)
```

### With Cookie Authentication
```python
import httpx

# First, set your cookies
httpx.post(
    "http://localhost:8000/v1/auth/cookies",
    json={
        "secure_1psid": "g.a000gai...",
        "secure_1psidts": "g.a000gai..."
    }
)

# Now make authenticated requests
response = httpx.post(
    "http://localhost:8000/v1/chat/completions",
    headers={"Authorization": "Bearer free"},
    json={
        "model": "gemini-2.5-pro",
        "messages": [{"role": "user", "content": "Hello!"}]
    }
)
```

### With OpenAI Library
```python
from openai import OpenAI

# For authenticated requests, add cookie headers
client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="free",
    default_headers={
        "X-Secure-1PSID": "your_cookie_here"
    }
)

response = client.chat.completions.create(
    model="gemini-2.5-pro",
    messages=[{"role": "user", "content": "Hello!"}]
)
```

### Streaming with Authentication
```python
import httpx

headers = {
    "Authorization": "Bearer free",
    "X-Secure-1PSID": "your_cookie_here"
}

with httpx.stream(
    "POST",
    "http://localhost:8000/v1/chat/completions",
    headers=headers,
    json={
        "model": "gemini-2.5-pro",
        "messages": [{"role": "user", "content": "Tell me a story"}],
        "stream": True
    }
) as response:
    for line in response.iter_lines():
        if line.startswith("data: "):
            data = line[6:]
            if data != "[DONE]":
                print(json.loads(data))
```

## 🐳 Docker Deployment

### Quick Start
```bash
# Build the image
docker build -t gemini4free .

# Run the container
docker run -p 8000:8000 gemini4free

# Or use docker-compose
docker-compose up -d
```

### With Environment Variables
```bash
# Create .env file
echo "GEMINI_SECURE_1PSID=your_cookie" >> .env
echo "GEMINI_SECURE_1PSIDTS=your_cookie" >> .env

# Run with env file
docker run --env-file .env -p 8000:8000 gemini4free
```

## 🔧 Configuration

### Environment Variables
```bash
HOST=0.0.0.0              # Server host
PORT=8000                 # Server port
LOG_LEVEL=info           # Logging level
GEMINI_SECURE_1PSID=     # Your __Secure-1PSID cookie
GEMINI_SECURE_1PSIDTS=   # Your __Secure-1PSIDTS cookie (optional)
```

### Request Parameters
All standard OpenAI/Gemini parameters are supported:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | string | required | Model to use |
| `messages` | array | required | Conversation messages |
| `temperature` | float | 0.7 | Sampling temperature (0-2) |
| `max_tokens` | integer | null | Maximum tokens to generate |
| `stream` | boolean | false | Enable streaming |
| `top_p` | float | 1.0 | Top-p sampling |
| `n` | integer | 1 | Number of completions |
| `stop` | array | null | Stop sequences |

## 🎯 Benefits of Using Your Cookies

✅ **Access Pro Features**
- Use Gemini 2.5 Pro and other premium models
- Higher context windows
- Advanced reasoning capabilities

✅ **Better Rate Limits**
- Higher request limits
- Faster response times
- Less chance of being throttled

✅ **Personalized Experience**
- Your conversation history (if enabled)
- Custom settings and preferences
- Access to your saved prompts

✅ **Latest Models**
- Immediate access to new model releases
- Beta features and experimental models
- Priority access during high demand

## 🛡️ Security Best Practices

### ❌ NEVER DO THIS:
```python
# Don't hardcode cookies in your code!
BAD_HEADERS = {"X-Secure-1PSID": "g.a000gai..."}  # ❌
```

### ✅ DO THIS INSTEAD:
```python
# Use environment variables
import os

GOOD_HEADERS = {
    "X-Secure-1PSID": os.getenv("GEMINI_SECURE_1PSID"),
    "X-Secure-1PSIDTS": os.getenv("GEMINI_SECURE_1PSIDTS")
}
```

### Security Checklist:
- [ ] Never commit cookies to git
- [ ] Never share cookies publicly
- [ ] Use environment variables in production
- [ ] Rotate cookies regularly
- [ ] Use .env files (add to .gitignore)
- [ ] Consider using a secrets manager

## 🔍 Troubleshooting

### Authentication Issues

**Problem**: "Could not authenticate with provided cookies"
```
Solution:
1. Refresh your cookies (log out and back in)
2. Ensure cookies are complete and not truncated
3. Check if your Gemini Pro subscription is active
4. Try a different browser to extract cookies
```

**Problem**: "SNlM0e token not found"
```
Solution:
1. Make sure you're on gemini.google.com (not chat.google.com)
2. Disable browser extensions that might block scripts
3. Clear cache and try again
4. Use a fresh browser profile
```

### Connection Issues

**Problem**: "Connection closed unexpectedly"
```
Solution:
1. Check if cookies have expired
2. Reduce request frequency
3. Try without streaming first
4. Check your internet connection
```

### Rate Limiting

**Problem**: "Too many requests"
```
Solution:
1. Use your own cookies (higher limits)
2. Add delays between requests
3. Reduce concurrent requests
4. Contact Google for higher limits
```

## 🧪 Testing

### Run Tests
```bash
# Test basic functionality
python test_server.py

# Test with your cookies
GEMINI_SECURE_1PSID=your_cookie python test_auth.py
```

### Manual Testing
```bash
# Test authentication
curl -X POST http://localhost:8000/v1/auth/cookies \
  -H "Content-Type: application/json" \
  -d '{"secure_1psid": "your_cookie"}'

# Test authenticated request
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "X-Secure-1PSID: your_cookie" \
  -d '{"model": "gemini-2.5-pro", "messages": [{"role": "user", "content": "Hello!"}]}'
```

## 🤝 Contributing

Contributions welcome! Please feel free to submit Pull Requests.

### Development Setup
```bash
git clone https://github.com/yourusername/gemini4free.git
cd gemini4free
python -m venv venv
source venv/bin/activate
pip install -e .
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and research purposes. Users are responsible for complying with:
- Google's Terms of Service
- Google's API Terms of Use
- Any applicable laws and regulations

Use at your own risk. The authors are not responsible for any misuse or violations.

## 🙏 Acknowledgments

- Inspired by [deepseek4free](https://github.com/xtekky/deepseek4free)
- Thanks to the [Gemini-API](https://github.com/HanaokaYuzu/Gemini-API) project
- FastAPI for the amazing web framework
- The open-source community

## 🔗 Links

- [Official Gemini API Docs](https://ai.google.dev/docs)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Made with ❤️ for the AI community**

⭐ Star this repo if you find it helpful!

**Happy coding with your authenticated Gemini access! 🚀**