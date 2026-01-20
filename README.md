# Project Aegis: Autonomous AI Red Team Pentester

## Overview

Project Aegis is an advanced, containerized, self-correcting Agentic AI Red Team Pentester designed for autonomous Cyber-Physical Systems (CPS) penetration testing. It employs a Neuro-Symbolic Cognitive Architecture that combines the probabilistic reasoning of Large Language Models (LLMs) with the deterministic rigor of symbolic logic.

## Architecture

### Core Components

1. **Cognitive Bus (n8n)**: Orchestrates the agentic OODA (Observe, Orient, Decide, Act) loop
2. **Mnemonics System**: 
   - **Redis**: Working memory for ephemeral states
   - **Qdrant**: Vector database for semantic memory and RAG
   - **Neo4j**: Knowledge graph for structured world modeling
3. **Kinetic Layer**: Hardened Kali Linux container with security tools
4. **Model Context Protocol (MCP)**: Standardized interface for tool abstraction
5. **Safety Layer**: Reflector node with deterministic validation

## Features

### Agentic Capabilities
- ✅ Autonomous decision-making using Gemini 2.5 Pro/Flash
- ✅ Self-correction through Reflector mechanism
- ✅ Context-aware reasoning with episodic memory
- ✅ Risk assessment and scope validation
- ✅ **Gemini4Free Integration**: No API key required option
- ✅ **Concurrent Multi-Goal Execution**: Multiple objectives simultaneously
- ✅ **Recursive Self-Calling**: Goals spawn sub-goals based on findings
- ✅ **Failure Isolation**: One goal failing doesn't affect others

### Security Tools Integration
- ✅ Nmap network scanning
- ✅ Masscan high-speed discovery
- ✅ ffuf web fuzzing
- ✅ Metasploit Framework integration
- ✅ Ghidra binary analysis
- ✅ Extensible MCP server architecture

### Reporting & Integration
- ✅ OWASP OPTRS standard compliance
- ✅ Jira issue creation
- ✅ Notion dashboard integration
- ✅ Real-time Slack notifications
- ✅ Human-in-the-loop approval system

### Concurrent Multi-Goal Architecture **(NEW)**
- ✅ **Parallel Goal Execution**: Run multiple objectives simultaneously
- ✅ **Recursive Self-Calling**: Goals can spawn sub-goals based on discoveries
- ✅ **Failure Isolation**: Failed goals don't stop other concurrent goals
- ✅ **Resource Management**: Intelligent allocation and monitoring
- ✅ **Priority-Based Scheduling**: High-priority goals get resources first
- ✅ **Real-time Progress Tracking**: Monitor all active goals

### Concurrent Architecture Workflows
- `goal-orchestrator-workflow.json`: Manages multiple concurrent goals
- `concurrent-ooda-workflow.json`: Individual goal execution with OODA loop
- `recursive-dispatcher-workflow.json`: Handles sub-goal spawning and recursion

See [CONCURRENT_ARCHITECTURE.md](CONCURRENT_ARCHITECTURE.md) for detailed documentation.

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Google Gemini API key (optional - see [Gemini4Free Integration](#gemini4free-integration))
- At least 8GB RAM and 4 CPU cores
- Network access to target scope

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd project-aegis
```

2. **Configure environment**:
```bash
cp .env.template .env
# Edit .env with your API keys and configuration
```

3. **Start the infrastructure**:
```bash
docker-compose up -d
```

4. **Populate vector database**:
```bash
docker exec -it aegis-kali-mcp python3 /app/mcp-server/populate-qdrant.py
```

5. **Import n8n workflows**:
   - Access n8n at http://localhost:5678
   - Import workflows from `workflows/` directory
   - Configure credentials for integrations

### Configuration

#### Concurrent Multi-Goal Architecture **(NEW)**

Project Aegis now supports concurrent execution of multiple goals with recursive self-calling capabilities.

**Basic concurrent engagement:**

```bash
# Trigger the goal orchestrator with multiple objectives
curl -X POST http://localhost:5678/webhook/goal-orchestrator \
  -H "Content-Type: application/json" \
  -d '{
    "engagement_id": "aegis-concurrent-test-001",
    "max_concurrent_goals": 10,
    "max_recursive_depth": 3,
    "goals": [
      {
        "objective": "Scan subnet 10.0.1.0/24",
        "priority": 1,
        "scope": {"allowed_ips": ["10.0.1.0/24"]}
      },
      {
        "objective": "Scan subnet 10.0.2.0/24",
        "priority": 1,
        "scope": {"allowed_ips": ["10.0.2.0/24"]}
      },
      {
        "objective": "Test web applications found",
        "priority": 2,
        "recursive_patterns": ["technology_discovery", "authentication_testing"]
      }
    ]
  }'
```

**Environment variables for concurrency:**

```bash
# In your .env file
AEGIS_MAX_CONCURRENT_GOALS=50          # Max simultaneous goals
AEGIS_MAX_RECURSIVE_DEPTH=5            # Max recursion depth
AEGIS_MAX_GOAL_EXECUTION_TIME=3600     # Max seconds per goal
AEGIS_MAX_RETRY_ATTEMPTS=3             # Max retries per goal
```

See [CONCURRENT_ARCHITECTURE.md](CONCURRENT_ARCHITECTURE.md) and [CONCURRENT_USAGE_EXAMPLES.md](CONCURRENT_USAGE_EXAMPLES.md) for detailed documentation.

#### Gemini4Free Integration (No API Key Required)

Project Aegis now supports Gemini4Free, a reverse proxy service that provides free access to Gemini AI models without requiring an API key.

**To use Gemini4Free:**

```bash
# In your .env file
USE_GEMINI4FREE=true
GEMINI_MODEL_FLASH=gemini-2.5-flash
GEMINI_MODEL_PRO=gemini-2.5-pro

# No GEMINI_API_KEY needed!
```

**To use official Gemini API:**

```bash
# In your .env file
USE_GEMINI4FREE=false
GEMINI_API_KEY=your-gemini-api-key
```

See [GEMINI4FREE_INTEGRATION.md](GEMINI4FREE_INTEGRATION.md) for detailed documentation.

#### Environment Variables

Key environment variables in `.env`:

```bash
# API Keys (optional if using Gemini4Free)
GEMINI_API_KEY=your-gemini-api-key
OPENAI_API_KEY=your-openai-api-key  # Optional fallback

# Database Credentials
NEO4J_PASSWORD=secure-neo4j-password
REDIS_PASSWORD=secure-redis-password

# Integration Settings
JIRA_HOST=your-company.atlassian.net
JIRA_API_TOKEN=your-jira-token
NOTION_API_KEY=your-notion-api-key
SLACK_WEBHOOK_URL=your-slack-webhook

# Gemini4Free Settings
USE_GEMINI4FREE=true
GEMINI_MODEL_FLASH=gemini-2.5-flash
GEMINI_MODEL_PRO=gemini-2.5-pro
```

#### Scope Configuration

Edit `config/scope.json` to define your testing scope:

```json
{
  "allowed_ips": ["10.0.1.0/24", "192.168.1.0/24"],
  "excluded_ips": ["10.0.1.1", "192.168.1.1"],
  "allowed_ports": [22, 80, 443, 3389],
  "forbidden_ports": [135, 445, 1433],
  "allowed_attack_types": ["Scanning", "Enumeration", "Exploitation"]
}
```

## Usage

### Starting an Engagement

#### Option 1: Concurrent Multi-Goal Architecture (Recommended) **NEW**

1. **Configure scope** in `config/scope.json`
2. **Start the Goal Orchestrator** with multiple objectives:
   ```bash
   curl -X POST http://localhost:5678/webhook/goal-orchestrator \
     -H "Content-Type: application/json" \
     -d '{
       "engagement_id": "aegis-engagement-001",
       "max_concurrent_goals": 20,
       "max_recursive_depth": 3,
       "goals": [
         {
           "objective": "Scan subnet 10.0.1.0/24",
           "priority": 1,
           "scope": {"allowed_ips": ["10.0.1.0/24"]}
         },
         {
           "objective": "Test web applications found",
           "priority": 2,
           "recursive_patterns": ["technology_discovery"]
         }
       ]
     }'
   ```
3. **Monitor progress** via:
   - n8n execution logs
   - Slack notifications (multiple goal channels)
   - Redis-based real-time goal tracking
   - Neo4j browser at http://localhost:7474

#### Option 2: Single-Goal Traditional OODA Loop

1. **Configure scope** in `config/scope.json`
2. **Start the main OODA workflow** in n8n
3. **Monitor progress** via:
   - n8n execution logs
   - Slack notifications
   - Neo4j browser at http://localhost:7474

### Concurrent Architecture Features

#### Real-time Goal Monitoring

```bash
# Check active goals
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  scard aegis:goals:active:aegis-engagement-001

# Check goal queue depth
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  llen aegis:goals:queue:aegis-engagement-001

# View specific goal state
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  get aegis:goal:goal-id:state
```

#### Goal Orchestrator Dashboard

The Goal Orchestrator provides real-time visibility into:
- **Active goals**: Currently executing objectives
- **Queued goals**: Waiting for resources
- **Completed goals**: Successful objectives with findings
- **Failed goals**: Errors and retry status
- **Recursive depth**: Current and maximum depth reached

### Monitoring & Control

### Monitoring & Control

#### n8n Dashboard
- URL: http://localhost:5678
- Credentials: Configured in `.env` (AEGIS_N8N_PASSWORD)

#### Neo4j Browser
- URL: http://localhost:7474
- Login: neo4j / (password from .env)

#### Redis CLI
```bash
docker exec -it aegis-redis redis-cli -a $REDIS_PASSWORD
```

#### Qdrant Dashboard
- URL: http://localhost:6333/dashboard

### Human-in-the-Loop

For high-risk actions (exploitation, post-exploitation):
1. System sends approval request to Slack
2. Authorized user approves via button click
3. Action proceeds with approval
4. Rejection triggers re-evaluation

## Architecture Details

### OODA Loop Implementation

#### Observe Phase
- **Input**: Raw tool outputs (XML, JSON, logs)
- **Processing**: Parse and normalize to structured JSON
- **Validation**: Scope checking and deduplication
- **Storage**: Redis working memory

#### Orient Phase
- **Graph Context**: Query Neo4j for existing asset relationships
- **Semantic Context**: RAG from Qdrant (CVEs, manuals, memories)
- **Risk Analysis**: Identify attack vectors and prioritize targets
- **Contextualization**: Combine observation with historical knowledge

#### Decide Phase
- **Reasoning Engine**: Gemini 1.5 Pro with context caching
- **Chain-of-Thought**: Forced hypothesis, risk assessment, tool selection
- **Output**: Structured action plan in JSON format
- **Validation**: Pre-flight checks against scope constraints

#### Act Phase
- **MCP Execution**: Standardized tool invocation
- **Kinetic Layer**: Dockerized Kali with security tools
- **Result Processing**: Parse outputs, extract findings
- **Memory Update**: Store successful actions in episodic memory

#### Reflector Phase
- **Critical Review**: Gemini Flash evaluates action validity
- **Deterministic Checks**: Scope, logic, syntax validation
- **Safety Assessment**: Risk and business impact evaluation
- **Feedback Loop**: Rejection triggers decision re-evaluation

### Security Architecture

#### Container Hardening
- **Seccomp Profile**: Whitelisted system calls only
- **Capability Management**: Minimal required capabilities
- **Network Isolation**: Dedicated Docker networks
- **Read-only Mounts**: Immutable configuration files

#### Scope Enforcement
- **Immutable scope.json**: Read-only mount to container
- **Multi-layer Validation**: LLM, code, and kernel-level checks
- **Audit Trail**: Complete logging of all actions
- **Emergency Stop**: Kill switch for immediate termination

## Integration Guide

### Jira Integration

1. **Configure Jira credentials** in `.env`
2. **Set project key** for security issues
3. **Custom fields** for CVSS scores and affected assets
4. **Automatic issue creation** for critical/high findings

### Notion Integration

1. **Create Notion database** with required properties
2. **Configure API key** and database ID in `.env`
3. **Dashboard updates** with real-time findings
4. **Executive summaries** generated automatically

### Slack Integration

1. **Configure webhook URLs** for different channels:
   - `#aegis-logs`: General execution logs
   - `#aegis-findings`: Security findings
   - `#aegis-critical-alerts`: Critical severity alerts
   - `#aegis-hitr`: Human-in-the-loop requests

## Advanced Configuration

### Custom Tools

To add custom security tools to the MCP server:

1. **Edit** `mcp-server/mcp_server.py`
2. **Add tool definition** to `ToolRegistry`
3. **Implement executor** class
4. **Update Docker image** and redeploy

### Vector Database Customization

To add new knowledge collections:

1. **Edit** `scripts/populate-qdrant.py`
2. **Add collection creation** function
3. **Populate with relevant data**
4. **Update n8n workflows** to query new collection

### Workflow Customization

n8n workflows can be modified through the UI:
1. **Import base workflows** from `workflows/` directory
2. **Customize decision prompts** for your environment
3. **Add new integrations** via n8n nodes
4. **Modify approval thresholds** for HITL

## Troubleshooting

### Common Issues

#### Container Startup Failures
```bash
# Check logs
docker-compose logs -f [service-name]

# Verify environment variables
docker-compose config
```

#### API Key Issues
- Verify Gemini API key is valid and has proper quotas
- Check rate limiting on API endpoints
- Ensure environment variables are properly set

#### Database Connection Issues
```bash
# Test Redis connectivity
docker exec -it aegis-redis redis-cli -a $REDIS_PASSWORD ping

# Test Neo4j connectivity
docker exec -it aegis-neo4j cypher-shell -u neo4j -p $NEO4J_PASSWORD
```

#### Scope Violations
- Check scope.json syntax and CIDR notation
- Verify IP ranges don't overlap
- Review excluded systems list

### Performance Tuning

#### Resource Allocation
```yaml
# In docker-compose.yml
services:
  n8n:
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2.0'
```

#### Database Optimization
- Increase Neo4j heap size for large graphs
- Configure Redis maxmemory policy
- Optimize Qdrant segment settings

## Contributing

### Development Setup

1. **Local development**:
```bash
# Start services individually
docker-compose up n8n redis neo4j qdrant

# Run MCP server locally
python mcp-server/mcp_server.py --scope-file config/scope.json
```

2. **Testing**:
```bash
# Run unit tests
python -m pytest tests/

# Integration testing
docker-compose -f docker-compose.test.yml up
```

### Code Structure

```
project-aegis/
├── docker-compose.yml          # Main orchestration
├── config/                     # Configuration files
│   ├── scope.json             # Testing scope
│   ├── seccomp-profile.json   # Security policies
│   └── *.conf                 # Service configurations
├── mcp-server/                # Model Context Protocol server
│   ├── mcp_server.py          # Main MCP implementation
│   ├── optrs_generator.py     # OPTRS reporting
│   └── tools/                 # Tool wrappers
├── workflows/                 # n8n workflow definitions
│   ├── ooda-main-workflow.json
│   ├── observe-subworkflow.json
│   ├── orient-subworkflow.json
│   ├── decide-subworkflow.json
│   ├── act-subworkflow.json
│   ├── reflector-subworkflow.json
│   └── reporting-integration.json
├── kali-container/            # Hardened Kali Linux
│   ├── Dockerfile
│   └── start.sh
├── scripts/                   # Utility scripts
│   ├── neo4j-init.cypher      # Graph schema
│   └── populate-qdrant.py     # Vector DB population
├── tests/                     # Test suites
├── docs/                      # Documentation
└── README.md                  # This file
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

**IMPORTANT**: This tool is designed for authorized penetration testing only. Users are responsible for ensuring they have proper authorization before testing any systems. Unauthorized use may violate laws and regulations.

## Support

For issues and questions:
- Check the troubleshooting section
- Review logs for error details
- Ensure all dependencies are properly configured
- Verify network connectivity and scope configuration

## Version History

- **v1.0.0**: Initial release with core OODA loop implementation
- Full neuro-symbolic architecture
- MCP server with security tools
- OPTRS reporting compliance
- Human-in-the-loop safety controls