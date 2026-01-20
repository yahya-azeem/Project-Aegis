# Gemini4Free Quick Start Guide

Get Project Aegis running in 5 minutes **without a Gemini API key** using Gemini4Free!

## 🚀 Quick Start (No API Key Required)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd project-aegis
```

### 2. Configure for Gemini4Free

```bash
# Copy the environment template
cp .env.template .env

# Edit .env to enable Gemini4Free
nano .env
```

Add these lines to your `.env` file:

```bash
USE_GEMINI4FREE=true
GEMINI_MODEL_FLASH=gemini-2.5-flash
GEMINI_MODEL_PRO=gemini-2.5-pro

# No GEMINI_API_KEY needed!
# You can leave it blank or commented out
```

### 3. Start All Services

```bash
docker-compose up -d
```

### 4. Verify Gemini4Free is Running

```bash
# Check health endpoint
curl http://localhost:8001/health

# Expected response:
# {"status": "healthy", "service": "gemini4free", "timestamp": "..."}
```

### 5. Run Integration Test

```bash
python3 test_gemini4free.py
```

If all tests pass, you're ready to go! 🎉

### 6. Access n8n Dashboard

Open your browser to: **http://localhost:5678**

- Import workflows from the `workflows/` directory
- Start the main OODA loop workflow
- Monitor progress via the dashboard

## 🔧 Optional: Test API Endpoints Manually

### OpenAI-Compatible Format

```bash
curl -X POST http://localhost:8001/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-2.5-flash",
    "messages": [{"role": "user", "content": "What is penetration testing?"}],
    "temperature": 0.1
  }'
```

### Gemini-Native Format

```bash
curl -X POST http://localhost:8001/v1beta/models/gemini-2.5-flash:generateContent \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{"parts": [{"text": "What is penetration testing?"}]}]
  }'
```

## 📋 What You Get

### Services Running

| Service | Port | Purpose |
|---------|------|---------|
| n8n | 5678 | Workflow orchestration |
| Gemini4Free | 8001 | Free Gemini AI access |
| Neo4j | 7474 | Knowledge graph |
| Redis | 6379 | Working memory |
| Qdrant | 6333 | Vector database |
| Kali MCP | 8080 | Security tools |

### Features Available

- ✅ **Autonomous pentesting** without API costs
- ✅ **OODA loop** with Gemini AI reasoning
- ✅ **Self-correction** through Reflector mechanism
- ✅ **Scope validation** and safety checks
- ✅ **Real-time monitoring** via n8n dashboard
- ✅ **Slack notifications** for human approval

## 🛠️ Troubleshooting

### Service Won't Start

```bash
# Check Docker status
docker-compose ps

# Check logs
docker-compose logs gemini4free

# Restart all services
docker-compose restart
```

### Gemini4Free Health Check Fails

```bash
# Check if container is running
docker ps | grep gemini4free

# Check container logs
docker logs aegis-gemini4free

# Restart Gemini4Free service
docker-compose restart gemini4free
```

### n8n Workflows Fail

1. Check that `USE_GEMINI4FREE=true` is set in `.env`
2. Verify Gemini4Free is healthy: `curl http://localhost:8001/health`
3. Check n8n logs: `docker logs aegis-n8n`
4. Restart n8n: `docker-compose restart n8n`

### Slow Response Times

- Gemini4Free uses shared resources - expect 500-1000ms latency
- For faster responses, consider using official Gemini API
- Check network connectivity and Docker resource allocation

## 🔄 Switching to Official Gemini API

If you later get a Gemini API key:

```bash
# Edit .env
USE_GEMINI4FREE=false
GEMINI_API_KEY=your-actual-api-key

# Restart services
docker-compose restart n8n
```

## ⚠️ Important Notes

- **Development/Testing**: Gemini4Free is perfect for development and testing
- **Production**: Consider using official Gemini API for production use
- **Rate Limits**: Subject to reverse proxy rate limits
- **Reliability**: No SLA - service may be unavailable without notice
- **Compliance**: Review Google's Terms of Service

## 📊 Monitoring

### Check Service Status

```bash
# All services
docker-compose ps

# Gemini4Free specific
docker logs aegis-gemini4free --tail 50 -f

# n8n workflow logs
docker logs aegis-n8n --tail 50 -f
```

### Access Dashboards

- **n8n**: http://localhost:5678
- **Neo4j Browser**: http://localhost:7474
- **Qdrant Dashboard**: http://localhost:6333/dashboard

## 🎯 Next Steps

1. **Configure scope** in `config/scope.json`
2. **Import workflows** from `workflows/` directory
3. **Start pentesting** with autonomous AI!
4. **Monitor results** via dashboards and notifications

## 📚 Additional Resources

- [Complete Gemini4Free Documentation](GEMINI4FREE_INTEGRATION.md)
- [Project Aegis README](README.md)
- [PhD Research Study](reference/phd-study-project-aegis.pdf)

---

**Happy (API-free) Hacking!** 🚀🔒