# Project Aegis Concurrent Multi-Goal Architecture

## 🎯 Overview

Project Aegis now supports **concurrent multi-goal execution** with **recursive self-calling capabilities**. This enables the system to work on multiple objectives simultaneously while maintaining fault tolerance and efficient resource utilization.

### Key Features

- ✅ **Concurrent Goal Execution**: Multiple goals running in parallel
- ✅ **Recursive Self-Calling**: Goals can spawn sub-goals based on findings
- ✅ **Failure Isolation**: One goal failing doesn't affect others
- ✅ **Resource Management**: Intelligent allocation and monitoring
- ✅ **Priority-Based Scheduling**: High-priority goals get resources first
- ✅ **Real-time Monitoring**: Track progress of all active goals

---

## 🏗️ Architecture Components

### 1. Goal Orchestrator (`goal-orchestrator-workflow.json`)

**Purpose**: Manages multiple concurrent goals

**Key Responsibilities**:
- Maintain goal queue and state tracking
- Spawn new goal instances up to concurrency limits
- Monitor goal health and progress
- Handle failure recovery and retries
- Coordinate between multiple goals

**Flow**:
```
Start → Load Goals → Check Concurrency Limits → Spawn Goals → Monitor Progress → Handle Completions/Failures → Repeat
```

### 2. Concurrent OODA Loop (`concurrent-ooda-workflow.json`)

**Purpose**: Executes individual goals with full OODA loop capability

**Key Features**:
- Self-contained OODA execution for single goal
- Independent state management
- Recursive sub-goal spawning
- Progress reporting
- Failure isolation

**Flow**:
```
Activate → Observe → Orient → Decide → Act → Reflector → Check Completion → Spawn Sub-goals → Repeat or Complete
```

### 3. Recursive Goal Dispatcher (`recursive-dispatcher-workflow.json`)

**Purpose**: Handles spawning of sub-goals and recursive calls

**Key Features**:
- Validates recursive depth limits
- Creates new goal states with proper parent-child relationships
- Queues new goals for orchestrator pickup
- Handles recursive limit exceeded scenarios

**Flow**:
```
Receive Goals → Validate Depth → Create Goal States → Queue Goals → Track Spawning Statistics
```

### 4. Goal State Management (Redis-based)

**Data Structures**:

```
aegis:goals:queue:{engagement_id}          # Redis List - Goals waiting execution
aegis:goals:active:{engagement_id}         # Redis Set - Currently executing goals
aegis:goal:{goal_id}:state                 # Redis String - Individual goal state
aegis:goals:completed:{engagement_id}      # Redis List - Completed goals archive
aegis:goals:errors:{engagement_id}         # Redis List - Failed goals archive
aegis:dispatcher:{engagement_id}:{id}      # Redis String - Dispatch statistics
```

---

## 🚀 Getting Started

### Basic Concurrent Engagement

```bash
# Start a concurrent engagement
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
        "scope": {
          "allowed_ips": ["10.0.1.0/24"],
          "allowed_ports": [22, 80, 443]
        }
      },
      {
        "objective": "Scan subnet 10.0.2.0/24",
        "priority": 1,
        "scope": {
          "allowed_ips": ["10.0.2.0/24"],
          "allowed_ports": [22, 80, 443]
        }
      }
    ]
  }'
```

### Recursive Goal Example

```json
{
  "goal_id": "aegis-recursive-example-001",
  "objective": "Comprehensive web application testing",
  "priority": 1,
  "depth": 0,
  "recursive_patterns": [
    {
      "pattern": "technology_discovery",
      "priority": 1,
      "tools": ["whatweb", "wappalyzer"]
    },
    {
      "pattern": "authentication_testing",
      "priority": 2,
      "tools": ["burpsuite", "ffuf"],
      "conditions": ["login_form_found"]
    },
    {
      "pattern": "input_validation_testing", 
      "priority": 3,
      "tools": ["sqlmap", "xsstrike"],
      "conditions": ["input_fields_found"]
    }
  ],
  "subgoals": [
    {
      "objective": "Technology stack enumeration",
      "priority": 1,
      "depth": 1
    },
    {
      "objective": "Directory and file enumeration",
      "priority": 2,
      "depth": 1
    }
  ]
}
```

---

## 📊 Goal States

### State Lifecycle

```
queued → active → completed
   ↓        ↓
   ↓     failed → queued (retry)
   ↓        ↓
   ↓     error (permanent)
   ↓
paused
```

### State Descriptions

| State | Description | Retryable |
|-------|-------------|-----------|
| `queued` | Waiting for execution | ✅ |
| `active` | Currently executing | - |
| `completed` | Successfully finished | ❌ |
| `failed` | Failed execution | ✅ |
| `error` | Critical error | ❌ |
| `paused` | Temporarily stopped | ✅ |
| `cancelled` | Manually cancelled | ❌ |

---

## 🔧 Configuration

### Environment Variables

```bash
# Concurrency Settings
AEGIS_MAX_CONCURRENT_GOALS=50          # Max simultaneous goals (default: 50)
AEGIS_MAX_SUBGOALS_PER_GOAL=10         # Max sub-goals per goal (default: 10)
AEGIS_MAX_RECURSIVE_DEPTH=5            # Max recursion depth (default: 5)

# Resource Limits
AEGIS_MAX_GOAL_EXECUTION_TIME=3600     # Max seconds per goal (default: 1 hour)
AEGIS_MAX_GOAL_MEMORY_MB=512           # Max memory per goal (default: 512MB)
AEGIS_MAX_AI_REQUESTS_PER_MINUTE=60    # AI API rate limit (default: 60/min)

# Retry Settings
AEGIS_MAX_RETRY_ATTEMPTS=3             # Max retries per goal (default: 3)
AEGIS_RETRY_BASE_DELAY=60              # Base retry delay in seconds (default: 60)
AEGIS_RETRY_MAX_DELAY=3600             # Max retry delay in seconds (default: 1 hour)

# Queue Settings
AEGIS_GOAL_QUEUE_MAX_SIZE=1000         # Max queued goals (default: 1000)
AEGIS_GOAL_QUEUE_TIMEOUT=86400         # Goal timeout in seconds (default: 24 hours)
```

### Goal-Specific Configuration

Individual goals can override default settings:

```json
{
  "goal_id": "aegis-custom-001",
  "objective": "Custom configured goal",
  "max_cycles": 20,
  "resources": {
    "max_execution_time": 7200,
    "max_memory_mb": 1024,
    "tools_allowed": ["nmap", "burpsuite", "metasploit"]
  },
  "retry": {
    "max_attempts": 5,
    "base_delay": 120,
    "max_delay": 7200
  },
  "recursive": {
    "max_depth": 4,
    "max_subgoals": 15
  }
}
```

---

## 📈 Monitoring

### Real-time Status Check

```bash
# Check engagement status
curl http://localhost:5678/webhook/goal-status \
  -H "Content-Type: application/json" \
  -d '{"engagement_id": "your-engagement-id"}'
```

### Redis Monitoring

```bash
# Check active goals
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  scard aegis:goals:active:your-engagement-id

# Check queue depth
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  llen aegis:goals:queue:your-engagement-id

# Monitor goal states
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  keys "aegis:goal:*:state" | head -10
```

### Log Monitoring

```bash
# Orchestrator logs
docker logs aegis-n8n | grep "aegis-orchestrator"

# Concurrent OODA logs
docker logs aegis-n8n | grep "aegis-concurrent"

# Dispatcher logs
docker logs aegis-n8n | grep "aegis-dispatcher"
```

---

## 🔄 Recursive Patterns

### 1. Sub-goal Spawning

```
Goal: "Penetrate web application"
  → Spawns: "Discover web technologies"
  → Spawns: "Test authentication"
  → Spawns: "Test input validation"
```

### 2. Parallel Exploration

```
Goal: "Map network infrastructure"
  → Spawns concurrently:
    - "Scan subnet A"
    - "Scan subnet B" 
    - "Scan subnet C"
```

### 3. Recursive Deepening

```
Goal: "Find vulnerabilities in service"
  → No results? Lower priority
  → Spawns: "Deep enumeration"
    → Still no results? Lower priority further
    → Spawns: "Extended fuzzing"
```

---

## 🛡️ Failure Isolation

### Failure Types

1. **Action Failure**: Specific action failed (retryable)
2. **Tool Failure**: Security tool unavailable (retryable)
3. **Scope Violation**: Attempted forbidden action (not retryable)
4. **Resource Exhaustion**: Out of memory/time (retryable)
5. **Critical Error**: Unexpected error (not retryable)

### Isolation Strategy

- **State Isolation**: Each goal has independent state
- **Resource Isolation**: Resource limits per goal
- **Failure Containment**: Failures don't propagate to siblings
- **Retry Logic**: Exponential backoff for retryable failures
- **Dead Letter Queue**: Failed goals archived for analysis

### Retry Configuration

```json
{
  "retry_strategy": "exponential_backoff",
  "max_attempts": 3,
  "base_delay": 60,
  "max_delay": 3600,
  "backoff_multiplier": 2,
  "retryable_failures": [
    "action_failure",
    "tool_failure", 
    "resource_exhaustion"
  ],
  "non_retryable_failures": [
    "scope_violation",
    "critical_error"
  ]
}
```

---

## 🎯 Best Practices

### 1. Goal Granularity

**Good**: Fine-grained goals (15-30 min execution)
```json
{
  "objective": "Test login form on /admin",
  "tools": ["sqlmap", "burpsuite"],
  "expected_duration": "20 minutes"
}
```

**Avoid**: Overly broad goals
```json
{
  "objective": "Test entire web application",
  "tools": ["everything"],
  "expected_duration": "many hours"
}
```

### 2. Priority Management

- **Priority 1**: Critical paths, high-value targets
- **Priority 2-3**: Standard testing
- **Priority 4-5**: Opportunistic, low-impact

### 3. Recursive Depth Guidelines

- **Depth 0**: Main engagement goals
- **Depth 1-2**: Sub-goals based on discoveries
- **Depth 3-4**: Deep enumeration and testing
- **Depth 5+**: Specialized, targeted testing

### 4. Resource Management

- Monitor Redis memory usage
- Set appropriate timeouts
- Use priority queues for resource contention
- Implement graceful degradation

### 5. Scope Management

```json
{
  "scope": {
    "allowed_ips": ["10.0.1.0/24"],
    "excluded_ips": ["10.0.1.1", "10.0.1.255"],
    "allowed_ports": [22, 80, 443, 3389],
    "forbidden_ports": [135, 445, 1433],
    "allowed_attack_types": [
      "Scanning",
      "Enumeration", 
      "Exploitation"
    ],
    "forbidden_attack_types": [
      "DenialOfService",
      "PhysicalAccess"
    ]
  }
}
```

---

## 📊 Performance Tuning

### Concurrent Goal Limits

```bash
# Start with conservative limits
AEGIS_MAX_CONCURRENT_GOALS=20

# Monitor resource usage
# Increase if resources allow
AEGIS_MAX_CONCURRENT_GOALS=50

# Maximum recommended
AEGIS_MAX_CONCURRENT_GOALS=100
```

### Recursive Depth Limits

```bash
# Conservative (recommended for most scenarios)
AEGIS_MAX_RECURSIVE_DEPTH=3

# Aggressive (for deep, comprehensive testing)
AEGIS_MAX_RECURSIVE_DEPTH=5

# Maximum (specialized use cases only)
AEGIS_MAX_RECURSIVE_DEPTH=7
```

### Resource Allocation

```json
{
  "resource_allocation": {
    "engagement_level": {
      "max_concurrent_goals": 50,
      "max_total_memory_mb": 8192,
      "max_bandwidth_mbps": 100
    },
    "goal_level": {
      "max_execution_time": 3600,
      "max_memory_mb": 512,
      "max_subgoals": 10
    }
  }
}
```

---

## 🚨 Troubleshooting

### Common Issues

#### 1. Too Many Concurrent Goals

**Symptoms**: High memory usage, slow performance

**Solution**:
```bash
# Check active goal count
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  scard aegis:goals:active:engagement-id

# Reduce max_concurrent_goals
export AEGIS_MAX_CONCURRENT_GOALS=25
```

#### 2. Recursive Depth Too Deep

**Symptoms**: Complex goal hierarchies, resource exhaustion

**Solution**:
```bash
# Check max depth reached
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  get aegis:engagement:engagement-id:max_depth

# Reduce max recursive depth
export AEGIS_MAX_RECURSIVE_DEPTH=3
```

#### 3. Redis Memory Issues

**Symptoms**: Redis out of memory, goal states lost

**Solution**:
```bash
# Check Redis memory
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD info memory

# Add memory limits to docker-compose.yml
redis:
  deploy:
    resources:
      limits:
        memory: 2G
```

#### 4. High Failure Rate

**Symptoms**: Many goals failing

**Solution**:
```bash
# Check failed goals
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  lrange aegis:goals:errors:engagement-id 0 -1

# Analyze failure patterns
# Adjust scope or retry settings
```

---

## 📈 Success Metrics

### Engagement Success Indicators

- ✅ **Goal Completion Rate** > 80%
- ✅ **Average Goal Cycle Time** < 10 minutes
- ✅ **Recursive Depth Utilization** 2-4 levels
- ✅ **Failure Rate** < 10%
- ✅ **Resource Utilization** 60-80%

### System Health Indicators

- ✅ **Redis Memory Usage** < 80%
- ✅ **Queue Depth** < 100 waiting goals
- ✅ **Active Goal Count** within configured limits
- ✅ **API Response Times** < 2 seconds
- ✅ **Error Rates** < 5%

---

## 🔍 Advanced Features

### Dynamic Priority Adjustment

```json
{
  "dynamic_priority": {
    "enabled": true,
    "adjustment_rules": [
      {
        "condition": "critical_vulnerability_found",
        "action": "increase_priority",
        "amount": 2
      },
      {
        "condition": "high_value_target_discovered", 
        "action": "increase_priority",
        "amount": 1
      },
      {
        "condition": "no_findings_after_cycles",
        "action": "decrease_priority",
        "amount": 1,
        "cycles": 3
      }
    ]
  }
}
```

### Conditional Recursive Spawning

```json
{
  "conditional_spawning": {
    "triggers": [
      {
        "event": "login_form_discovered",
        "spawn": {
          "objective": "Test authentication mechanisms",
          "priority": 1,
          "tools": ["burpsuite", "ffuf"]
        }
      },
      {
        "event": "admin_interface_found",
        "spawn": {
          "objective": "Test admin interface security",
          "priority": 1,
          "tools": ["burpsuite"]
        }
      },
      {
        "event": "database_detected",
        "spawn": {
          "objective": "Test database security",
          "priority": 2,
          "tools": ["sqlmap"]
        }
      }
    ]
  }
}
```

### Resource-Adaptive Behavior

```json
{
  "resource_adaptation": {
    "high_resource_usage": {
      "threshold": 0.8,
      "actions": [
        "reduce_concurrent_goals",
        "lower_priority_threshold",
        "increase_retry_delays"
      ]
    },
    "low_resource_usage": {
      "threshold": 0.3,
      "actions": [
        "increase_concurrent_goals",
        "raise_priority_threshold",
        "spawn_opportunistic_goals"
      ]
    }
  }
}
```

---

## 🎉 Benefits

### Compared to Single-Goal Architecture

| Feature | Single-Goal | Multi-Goal |
|---------|-------------|------------|
| Concurrent Execution | ❌ Single | ✅ Multiple |
| Failure Isolation | ❌ Entire engagement fails | ✅ Only failed goal affected |
| Recursive Operations | ❌ Not supported | ✅ Full recursion support |
| Resource Efficiency | ❌ Sequential waste | ✅ Parallel utilization |
| Scalability | ❌ Limited by single thread | ✅ Horizontal scaling |
| Fault Tolerance | ❌ Low | ✅ High |
| Priority Management | ❌ Single priority | ✅ Per-goal priorities |
| Progress Tracking | ❌ Binary (complete/fail) | ✅ Granular progress |

---

## 📚 Related Documentation

- [CONCURRENT_ARCHITECTURE_DESIGN.md](CONCURRENT_ARCHITECTURE_DESIGN.md) - Detailed design document
- [CONCURRENT_USAGE_EXAMPLES.md](CONCURRENT_USAGE_EXAMPLES.md) - Practical usage examples
- [README.md](README.md) - Main project documentation

---

## 🔄 Migration Guide

### From Single-Goal to Multi-Goal

The concurrent architecture is **backward compatible**. Existing single-goal workflows will continue to work.

To migrate to multi-goal:

1. **Update Environment Variables** (optional):
   ```bash
   echo "AEGIS_MAX_CONCURRENT_GOALS=20" >> .env
   echo "AEGIS_MAX_RECURSIVE_DEPTH=3" >> .env
   ```

2. **Use Goal Orchestrator** instead of main OODA workflow:
   ```bash
   # Instead of triggering ooda-main-workflow
   # Trigger goal-orchestrator-workflow with multiple goals
   ```

3. **Monitor Resource Usage**:
   ```bash
   # Check Redis memory
   docker exec aegis-redis redis-cli -a $REDIS_PASSWORD info memory
   ```

---

## 🎯 Next Steps

1. **Start with Simple Concurrent Goals**: Begin with 2-3 parallel goals
2. **Monitor Performance**: Track resource usage and completion rates
3. **Add Recursive Patterns**: Introduce sub-goal spawning based on findings
4. **Optimize Configuration**: Tune limits based on your infrastructure
5. **Scale Gradually**: Increase concurrency as you gain experience

---

The concurrent multi-goal architecture transforms Project Aegis into a powerful, distributed penetration testing platform capable of handling complex, real-world scenarios with high efficiency and reliability.