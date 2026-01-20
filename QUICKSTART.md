# Project Aegis Quick Start Guide

Get up and running with Project Aegis in 10 minutes!

## Prerequisites

- Docker and Docker Compose installed
- Google Gemini API key (get one at https://makersuite.google.com/app/apikey)
- At least 8GB RAM and 4 CPU cores available
- Network access (for testing scope configuration)

## Step 1: Setup

```bash
# Clone the repository
git clone <repository-url>
cd project-aegis

# Copy environment template
cp .env.template .env

# Edit .env with your API key
nano .env  # or use your preferred editor
```

**Minimum required in .env:**
```bash
GEMINI_API_KEY=your-actual-api-key-here
NEO4J_PASSWORD=secure-password-here
REDIS_PASSWORD=secure-password-here
AEGIS_N8N_PASSWORD=secure-password-here
```

## Step 2: Deploy

```bash
# Make deployment script executable
chmod +x deploy.sh

# Deploy everything
./deploy.sh deploy
```

This will:
- Pull all Docker images
- Start all services
- Initialize databases
- Wait for everything to be ready

**Expected output:**
```
╔══════════════════════════════════════════════════════════════════════════════╗
║                              PROJECT AEGIS                                  ║
║                    Autonomous AI Red Team Pentester                         ║
╚══════════════════════════════════════════════════════════════════════════════╝

[INFO] Checking prerequisites...
[SUCCESS] All prerequisites satisfied
[INFO] Setting up environment...
...
[SUCCESS] Project Aegis deployment completed successfully!
```

## Step 3: Configure Scope

Edit `config/scope.json` with your authorized testing targets:

```json
{
  "allowed_ips": ["192.168.1.0/24"],
  "excluded_ips": ["192.168.1.1"],
  "allowed_ports": [22, 80, 443, 3389],
  "allowed_attack_types": ["Scanning", "Enumeration"],
  "human_in_the_loop": {
    "enabled": true,
    "approval_required_for": ["Exploitation"]
  }
}
```

## Step 4: Access Dashboards

Once deployment completes, access these services:

- **n8n (Workflow Engine)**: http://localhost:5678
  - Login: `aegis-admin` / (password from .env)

- **Neo4j (Knowledge Graph)**: http://localhost:7474  
  - Login: `neo4j` / (password from .env)

- **Qdrant (Vector DB)**: http://localhost:6333/dashboard

## Step 5: Start an Engagement

### Option A: Using n8n Workflows (Recommended)

1. **Import workflows** in n8n:
   - Go to http://localhost:5678
   - Click "Import from File"
   - Import from `workflows/ooda-main-workflow.json`
   - Repeat for all workflow files

2. **Configure credentials**:
   - Add Google Gemini API credentials
   - Add Slack webhook (optional)
   - Add Jira credentials (optional)

3. **Activate the main workflow**:
   - Open "Aegis OODA Main Loop"
   - Click "Activate"
   - The system will start scanning automatically

### Option B: Manual Trigger

```bash
# Trigger a scan manually
curl -X POST http://localhost:5678/webhook/observe-subworkflow \
  -H "Content-Type: application/json" \
  -d '{
    "engagement_id": "quickstart-001",
    "observation_type": "manual_trigger",
    "target": "192.168.1.0/24"
  }'
```

## Step 6: Monitor Progress

### Real-time Monitoring

**Slack Notifications** (if configured):
- `#aegis-logs`: Execution progress
- `#aegis-findings`: Discovered vulnerabilities
- `#aegis-critical-alerts`: Critical findings

**n8n Execution View**:
- See live workflow execution
- View detailed logs
- Monitor decision-making process

### Check Results

**Reports** are automatically generated:
```bash
# List generated reports
ls -la reports/

# View latest OPTRS report
ls -t reports/optrs-*.json | head -1 | xargs cat | jq .
```

**Knowledge Graph** in Neo4j:
```cypher
// View discovered assets
MATCH (a:Asset) RETURN a LIMIT 10

// View network topology  
MATCH (a1:Asset)-[:CONNECTS_TO]->(a2:Asset) RETURN a1, a2 LIMIT 10
```

## Step 7: Human-in-the-Loop

For high-risk actions, the system will:

1. **Send approval request** to Slack
2. **Pause execution** until approved
3. **Require human authorization** for:
   - Exploitation attempts
   - Privilege escalation
   - Data exfiltration
   - Persistence mechanisms

### Approve Actions

In Slack, click the "Approve" button when prompted.

### Rejection Handling

If rejected, the system will:
- Re-evaluate the situation
- Propose alternative actions
- Continue with lower-risk approaches

## Common Commands

```bash
# Check service status
make status

# View logs
make logs SERVICE=n8n

# Get shell access
make shell SERVICE=neo4j

# Create backup
make backup

# Stop everything
make stop

# Restart services
make restart

# Update to latest version
make update

# Clean up completely (WARNING: Deletes all data)
make clean
```

## Troubleshooting

### Service Won't Start

```bash
# Check what's wrong
./deploy.sh logs

# Common issues:
# 1. Port conflicts - change ports in docker-compose.yml
# 2. Low memory - increase Docker memory limit
# 3. Network issues - check firewall settings
```

### API Key Issues

```bash
# Verify API key is set
grep GEMINI_API_KEY .env

# Test API connectivity
curl -H "Authorization: Bearer YOUR_API_KEY" \
  "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
```

### Scope Violations

```bash
# Check scope configuration
cat config/scope.json | jq .

# Test scope validation
curl http://localhost:8080/mcp/discovery
```

### Database Connection Issues

```bash
# Check Redis
docker-compose exec redis redis-cli -a $REDIS_PASSWORD ping

# Check Neo4j
docker-compose exec neo4j cypher-shell -u neo4j -p $NEO4J_PASSWORD "RETURN 1"
```

## Next Steps

1. **Customize scope** for your environment
2. **Configure integrations** (Slack, Jira, Notion)
3. **Review findings** and remediate issues
4. **Schedule regular assessments**
5. **Monitor system performance**

## Getting Help

- **Documentation**: See README.md for detailed information
- **Issues**: Check logs with `make logs`
- **Support**: Review troubleshooting section above

## Security Reminder

⚠️ **IMPORTANT**: Only test systems you own or have explicit permission to test. Unauthorized scanning may violate laws.

---

**You're ready to start autonomous penetration testing with Project Aegis!**