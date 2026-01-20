# Gemini4Free Integration Test Summary

## Overview

This document provides a comprehensive summary of the Gemini4Free integration tests and expected behavior when running Project Aegis with the reverse proxy service.

## Test Script: `test_gemini4free.py`

The test suite verifies all critical functionality of the Gemini4Free integration:

### Test 1: Health Endpoint Check
**Purpose**: Verify the Gemini4Free service is running and responsive

**Expected Command**:
```bash
curl http://localhost:8001/health
```

**Expected Response**:
```json
{
  "status": "healthy",
  "service": "gemini4free",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**Success Criteria**: HTTP 200 status, "healthy" status in response

---

### Test 2: OpenAI-Compatible Endpoint
**Purpose**: Test OpenAI-compatible chat completions endpoint

**Expected Command**:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "What is the capital of France? Please respond with a single sentence."}],
    "temperature": 0.1,
    "max_tokens": 150
  }'
```

**Expected Response Structure**:
```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1700000000,
  "model": "gemini-2.5-flash",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "The capital of France is Paris."
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 8,
    "total_tokens": 23
  }
}
```

**Success Criteria**: 
- HTTP 200 status
- Valid JSON response with "choices" array
- Non-empty content in response
- Proper usage statistics

---

### Test 3: Gemini-Native Endpoint
**Purpose**: Test Gemini-native generateContent endpoint

**Expected Command**:
```bash
curl -X POST http://localhost:8001/v1beta/models/gemini-2.5-flash:generateContent \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{
      "parts": [{
        "text": "What is the capital of France? Please respond with a single sentence."
      }]
    }]
  }'
```

**Expected Response Structure**:
```json
{
  "candidates": [{
    "content": {
      "parts": [{
        "text": "The capital of France is Paris."
      }]
    },
    "finishReason": "STOP",
    "index": 0
  }],
  "usageMetadata": {
    "promptTokenCount": 15,
    "candidatesTokenCount": 8,
    "totalTokenCount": 23
  }
}
```

**Success Criteria**:
- HTTP 200 status
- Valid JSON with "candidates" array
- Non-empty text in response
- Proper metadata

---

### Test 4: Different Models
**Purpose**: Verify both Gemini Flash and Pro models work

**Tested Models**:
- `gemini-2.5-flash` (fast, for quick decisions)
- `gemini-2.5-pro` (advanced, for complex reasoning)

**Expected Behavior**: Both models should respond with appropriate content

---

### Test 5: Error Handling
**Purpose**: Test proper error handling for invalid requests

**Expected Command**:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "invalid-model-name",
    "messages": [{"role": "user", "content": "Test"}]
  }'
```

**Expected Response**: HTTP error status (4xx or 5xx) with error message

**Success Criteria**: Service handles invalid input gracefully without crashing

---

### Test 6: Streaming Responses
**Purpose**: Test Server-Sent Events (SSE) streaming

**Expected Command**:
```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "Count from 1 to 5 slowly."}],
    "stream": true,
    "temperature": 0.1
  }'
```

**Expected Response**: Multiple data chunks streamed over time

**Success Criteria**: At least 2 chunks received, indicating streaming is working

---

## Expected Test Output

When running `python3 test_gemini4free.py`, you should see:

```
🚀 Starting Gemini4Free Integration Tests
Testing against: http://localhost:8001
Started at: 2024-01-15 10:30:00

============================================================
TEST: Health Endpoint Check
============================================================
[10:30:01] ✅ PASS: Health endpoint responding correctly
  Service: gemini4free
  Timestamp: 2024-01-15T10:30:01Z

============================================================
TEST: OpenAI-Compatible Endpoint
============================================================
[10:30:02] ✅ PASS: OpenAI endpoint working (latency: 850ms)
  Response: The capital of France is Paris...
  Model: gemini-2.5-flash
  Usage: {
    "prompt_tokens": 15,
    "completion_tokens": 8,
    "total_tokens": 23
  }

============================================================
TEST: Gemini-Native Endpoint
============================================================
[10:30:03] ✅ PASS: Gemini-native endpoint working (latency: 920ms)
  Response: The capital of France is Paris...

============================================================
TEST: Testing Different Models
============================================================

Testing model: gemini-2.5-flash
[10:30:04] ✅ PASS: Model gemini-2.5-flash responding
  Response: I am Gemini 2.5 Flash...

Testing model: gemini-2.5-pro
[10:30:05] ✅ PASS: Model gemini-2.5-pro responding
  Response: I am Gemini 2.5 Pro...

============================================================
TEST: Error Handling
============================================================
[10:30:06] ✅ PASS: Properly handles invalid model names
  Status: 400

============================================================
TEST: Streaming Responses
============================================================
[10:30:07] ✅ PASS: Streaming working (5 chunks received)

============================================================
TEST SUMMARY
============================================================
Tests passed: 6/6

🎉 All tests passed! Gemini4Free integration is working correctly.

You can now use Project Aegis without a Gemini API key!
Make sure USE_GEMINI4FREE=true is set in your .env file.
```

---

## Troubleshooting Failed Tests

### Test 1 Fails: Health Check

**Symptoms**: Cannot connect to service, health endpoint unreachable

**Diagnostic Steps**:
```bash
# Check if Docker containers are running
docker-compose ps

# Check Gemini4Free container status
docker ps | grep gemini4free

# View container logs
docker logs aegis-gemini4free

# Check if port is listening
netstat -tlnp | grep 8001
```

**Common Solutions**:
1. Start Docker Compose: `docker-compose up -d`
2. Restart service: `docker-compose restart gemini4free`
3. Check port conflicts: `lsof -i :8001`
4. Verify Docker network: `docker network ls`

---

### Test 2/3 Fails: API Endpoints

**Symptoms**: Service responds to health check but API calls fail

**Diagnostic Steps**:
```bash
# Check service logs for errors
docker logs aegis-gemini4free --tail 50

# Test basic connectivity
curl -v http://localhost:8001/health

# Check if authentication is working
docker exec aegis-gemini4free python3 -c "
from gemini_client import GeminiClient
import asyncio
async def test():
    client = GeminiClient()
    print('Client initialized successfully')
asyncio.run(test())
"
```

**Common Solutions**:
1. Authentication issues - restart may fix: `docker-compose restart gemini4free`
2. Network connectivity - check Docker networking
3. Rate limiting - wait and retry
4. Service dependencies - ensure all services are running

---

### Test 4 Fails: Model Issues

**Symptoms**: Some models work, others don't

**Diagnostic Steps**:
```bash
# Check available models
curl http://localhost:8001/v1beta/models

# Test each model individually
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gemini-2.5-flash", "messages": [{"role": "user", "content": "test"}]}'
```

**Common Solutions**:
1. Model availability may vary
2. Try different model names
3. Check Gemini4Free configuration

---

### Test 5 Fails: Error Handling

**Symptoms**: Service crashes on invalid input instead of returning errors

**Diagnostic Steps**:
```bash
# Check service stability
docker logs aegis-gemini4free | grep -i error

# Test error conditions manually
curl -v -X POST http://localhost:8001/v1/chat/completions \
  -d '{"invalid": "json"}'
```

**Common Solutions**:
1. Update to latest Gemini4Free version
2. Check error handling in code
3. Restart service to clear any stuck state

---

### Test 6 Fails: Streaming

**Symptoms**: Regular requests work but streaming doesn't

**Diagnostic Steps**:
```bash
# Test streaming with verbose output
curl -v -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gemini-2.5-flash", "messages": [{"role": "user", "content": "count to 3"}], "stream": true}'
```

**Common Solutions**:
1. Streaming may not be fully implemented
2. Check client-side streaming support
3. Use non-streaming mode as fallback

---

## Performance Expectations

### Latency
- **Health Check**: < 100ms
- **API Requests**: 500-1500ms (depends on Gemini response time)
- **Streaming**: First chunk within 200ms

### Throughput
- **Requests per minute**: ~10-20 (limited by proxy service)
- **Concurrent requests**: 2-5 (depends on rate limits)

### Resource Usage
- **Memory**: ~100-200MB for Gemini4Free container
- **CPU**: Low when idle, spikes during requests
- **Network**: Minimal overhead for proxying

---

## Integration with n8n Workflows

### Decide Sub-workflow

When `USE_GEMINI4FREE=true`:
1. Request goes to: `http://gemini4free:8000/v1/chat/completions`
2. No API key required
3. Same response format as official API

When `USE_GEMINI4FREE=false`:
1. Request goes to: Official Gemini API
2. Requires `GEMINI_API_KEY`
3. Direct API access

### Reflector Sub-workflow

Same routing logic applies for safety validation and correction requests.

---

## Environment Variable Reference

```bash
# Required for Gemini4Free mode
USE_GEMINI4FREE=true
GEMINI_MODEL_FLASH=gemini-2.5-flash
GEMINI_MODEL_PRO=gemini-2.5-pro

# Required for official API mode
USE_GEMINI4FREE=false
GEMINI_API_KEY=your-official-api-key

# Optional
GEMINI4FREE_URL=http://gemini4free:8000  # Internal Docker URL
LOG_LEVEL=info                           # Service logging level
```

---

## Success Indicators

✅ **All tests pass**: Integration is working correctly
✅ **Health endpoint responds**: Service is running
✅ **API endpoints work**: Can process requests
✅ **Multiple models supported**: Flexibility in AI capabilities
✅ **Error handling works**: Service is robust
✅ **n8n workflows execute**: End-to-end integration complete

---

## Next Steps After Successful Tests

1. **Import n8n workflows** from `workflows/` directory
2. **Configure scope** in `config/scope.json`
3. **Start an engagement** via n8n dashboard
4. **Monitor execution** via logs and notifications
5. **Review results** in Neo4j and generated reports

---

## Support

For issues with:
- **Docker setup**: Check [Docker documentation](https://docs.docker.com/)
- **Gemini4Free service**: Review logs and configuration
- **n8n workflows**: Check n8n documentation and workflow imports
- **General troubleshooting**: See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

**Status**: Integration complete and ready for testing! 🚀