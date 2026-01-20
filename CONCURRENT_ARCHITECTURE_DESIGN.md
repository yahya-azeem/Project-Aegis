# Project Aegis Concurrent Multi-Goal Architecture

## 🎯 Design Goals

1. **Concurrent Execution**: Multiple goals running simultaneously
2. **Failure Isolation**: One goal failing doesn't affect others
3. **Recursive Self-Calling**: Aegis can spawn new instances of itself
4. **State Management**: Track multiple independent goal states
5. **Resource Sharing**: Efficient use of shared resources (memory, tools)
6. **Scalability**: Support for dozens of concurrent goals

## 🏗️ Architecture Overview

### Current Limitation
- **Single-threaded**: One OODA loop at a time
- **Sequential**: Observe → Orient → Decide → Act (repeat)
- **Single Goal**: Only one primary objective per engagement
- **No Recovery**: If a goal fails, entire engagement stops

### New Architecture
- **Multi-threaded**: Multiple OODA loops running in parallel
- **Concurrent**: Many goals progressing simultaneously
- **Multiple Goals**: Each with independent state and priority
- **Failure Resilient**: Failed goals are isolated and retried independently
- **Recursive**: Goals can spawn sub-goals and recursive calls

## 🔧 Core Components

### 1. Goal Orchestrator (`goal-orchestrator-workflow.json`)
- **Manages multiple concurrent goals**
- **Maintains goal queue and state tracking**
- **Spawns new goal instances**
- **Monitors goal health and progress**
- **Handles failure recovery and retries**

### 2. Concurrent OODA Loop (`concurrent-ooda-workflow.json`)
- **Self-contained OODA execution for single goal**
- **Independent state management**
- **Failure isolation**
- **Recursive spawning capability**
- **Progress reporting**

### 3. Goal State Manager (Redis-based)
- **Goal Queue**: `aegis:goals:queue`
- **Active Goals**: `aegis:goals:active:{goal_id}`
- **Goal State**: `aegis:goal:{goal_id}:state`
- **Goal Results**: `aegis:goal:{goal_id}:results`
- **Sub-goals**: `aegis:goal:{goal_id}:subgoals`

### 4. Recursive Dispatcher
- **Spawns new goal instances**
- **Manages parent-child goal relationships**
- **Handles recursive depth limits**
- **Coordinates between goals**

## 🔄 Workflow Design

### Goal Orchestrator Flow

```
Start → Load Goal Queue → Any Goals?
                               ↓
                    ┌─────── Yes ───────┐
                    ↓                   ↓
            Get Next Goal        Spawn Concurrent
            from Queue           OODA Instance
                    ↓                   ↓
            Update Goal State    Monitor Active
            to "Active"          Goal Count
                    ↓                   ↓
            Check Resource        Under Limit?
            Limits                       ↓
                    ↓             ┌── Yes ──┴── No ──┐
            Loop Control          ↓                  ↓
            (Repeat)          Continue         Queue for
                                                 Later
```

### Concurrent OODA Flow

```
Start → Load Goal State → Execute Observe
                               ↓
                        Parse Results
                               ↓
                        Execute Orient
                               ↓
                        Execute Decide
                               ↓
                        ┌── Action? ──┐
                        ↓             ↓
                   Execute Act   Mark Complete
                        ↓             ↓
                   Execute Reflector  Report Results
                        ↓             ↓
                   ┌── Approved? ──┐  Return to
                   ↓               ↓  Orchestrator
              Update State    Request Correction
                   ↓               ↓
              Check for       Retry Decision
              Sub-goals            ↓
                   ↓               ↓
              Spawn Sub-    Return to Orient
              goals (if any)
                   ↓
              Report Progress
                   ↓
              Return to Observe
              (Next Cycle)
```

## 📊 Goal State Management

### Goal States
- `queued`: Waiting for execution
- `active`: Currently executing
- `paused`: Waiting for resources or dependencies
- `completed`: Successfully finished
- `failed`: Failed execution (retryable)
- `error`: Critical error (not retryable)
- `cancelled`: Manually cancelled

### State Transitions
```
queued → active → completed
queued → active → failed → queued (retry)
queued → active → error (terminal)
active → paused → active
active → cancelled
```

### Goal Metadata
```json
{
  "goal_id": "aegis-goal-001",
  "parent_goal_id": "aegis-goal-000",
  "root_goal_id": "aegis-engagement-001",
  "priority": 1,
  "depth": 2,
  "max_depth": 5,
  "created_at": "2024-01-15T10:00:00Z",
  "state": "active",
  "objective": "Scan subnet 10.0.1.0/24 for open ports",
  "scope": {...},
  "resources": {
    "max_execution_time": 3600,
    "max_memory_mb": 512,
    "tools_allowed": ["nmap", "masscan"]
  },
  "results": {
    "cycles_completed": 5,
    "actions_taken": 12,
    "findings": [...]
  },
  "subgoals": ["aegis-goal-002", "aegis-goal-003"]
}
```

## 🔄 Recursive Self-Calling

### Recursive Patterns

#### Pattern 1: Sub-goal Spawning
```
Goal: "Penetrate web application"
  → Spawns: "Discover web technologies"
  → Spawns: "Test for SQL injection"
  → Spawns: "Test for XSS vulnerabilities"
```

#### Pattern 2: Parallel Exploration
```
Goal: "Map network infrastructure"
  → Spawns concurrently:
    - "Scan subnet A"
    - "Scan subnet B"
    - "Scan subnet C"
```

#### Pattern 3: Recursive Deepening
```
Goal: "Find vulnerabilities in service X"
  → No results? Lower priority
  → Spawns: "Deep enumeration of service X"
    → Still no results? Lower priority further
    → Spawns: "Fuzz service X with extended wordlist"
```

### Recursive Limits
- **Max Depth**: 5 levels (configurable)
- **Max Sub-goals**: 10 per goal (configurable)
- **Total Active Goals**: 50 per engagement (configurable)
- **Resource Quotas**: Memory, execution time, tool usage

## 🛡️ Failure Isolation

### Failure Types
1. **Action Failure**: Specific action failed (retryable)
2. **Tool Failure**: Security tool unavailable (retryable)
3. **Scope Violation**: Attempted forbidden action (not retryable)
4. **Resource Exhaustion**: Out of memory/time (retryable with lower priority)
5. **Critical Error**: Unexpected error (not retryable)

### Isolation Strategy
- **State Isolation**: Each goal has independent state
- **Resource Isolation**: Resource limits per goal
- **Failure Containment**: Failures don't propagate to parent/sibling goals
- **Retry Logic**: Exponential backoff for retryable failures
- **Dead Letter Queue**: Failed goals archived for analysis

### Failure Recovery
```python
if goal_state == "failed":
    if retry_count < max_retries and failure_type in RETRYABLE_FAILURES:
        # Retry with exponential backoff
        retry_delay = base_delay * (2 ** retry_count)
        reschedule_goal(goal_id, delay=retry_delay)
        goal_state = "queued"
    else:
        # Mark as error or escalate to parent
        goal_state = "error"
        notify_parent_goal(parent_goal_id, goal_id, "failed")
```

## 📈 Resource Management

### Resource Types
1. **CPU**: Execution time limits
2. **Memory**: Redis storage quotas
3. **Network**: Bandwidth limits for scanning
4. **Tools**: Concurrent tool execution limits
5. **AI**: API rate limits (Gemini4Free or official)

### Resource Allocation
```json
{
  "engagement_resources": {
    "max_concurrent_goals": 50,
    "max_total_memory_mb": 8192,
    "max_bandwidth_mbps": 100,
    "max_ai_requests_per_minute": 60
  },
  "goal_resources": {
    "max_execution_time_seconds": 3600,
    "max_memory_mb": 512,
    "max_subgoals": 10,
    "priority": 5
  }
}
```

### Resource Monitoring
- **Real-time tracking** of resource usage per goal
- **Threshold alerts** when approaching limits
- **Automatic throttling** of low-priority goals
- **Dynamic resource reallocation** based on priority

## 🔍 Monitoring & Observability

### Metrics Collection
- **Goal Metrics**: State transitions, execution time, success rate
- **Resource Metrics**: CPU, memory, network usage per goal
- **System Metrics**: Queue depth, active goals, failure rates
- **AI Metrics**: API calls, latency, error rates

### Logging Structure
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "info",
  "goal_id": "aegis-goal-001",
  "parent_id": "aegis-goal-000",
  "event": "state_transition",
  "from_state": "queued",
  "to_state": "active",
  "details": {
    "trigger": "orchestrator",
    "resources_available": true
  }
}
```

### Health Checks
- **Orchestrator Health**: Queue processing, goal spawning
- **Goal Health**: Progress, state consistency, resource usage
- **System Health**: Resource availability, service connectivity
- **AI Health**: API availability, response times, errors

## 🎯 Implementation Plan

### Phase 1: Foundation (Week 1)
- [ ] Create Goal Orchestrator workflow
- [ ] Implement Redis-based goal state management
- [ ] Add goal queue system
- [ ] Create basic concurrent OODA workflow

### Phase 2: Concurrency (Week 2)
- [ ] Implement resource management
- [ ] Add failure isolation mechanisms
- [ ] Create monitoring and metrics
- [ ] Test parallel goal execution

### Phase 3: Recursion (Week 3)
- [ ] Implement sub-goal spawning
- [ ] Add recursive depth limits
- [ ] Create parent-child goal coordination
- [ ] Test recursive patterns

### Phase 4: Production (Week 4)
- [ ] Performance optimization
- [ ] Comprehensive testing
- [ ] Documentation
- [ ] Monitoring dashboards

## 🚀 Usage Examples

### Example 1: Network Mapping with Concurrent Subnets
```python
# Main goal: Map entire network
main_goal = {
  "goal_id": "aegis-engagement-001",
  "objective": "Comprehensive network penetration test",
  "subgoals": [
    {
      "goal_id": "aegis-goal-001",
      "parent_id": "aegis-engagement-001",
      "objective": "Map subnet 10.0.1.0/24",
      "priority": 1
    },
    {
      "goal_id": "aegis-goal-002", 
      "parent_id": "aegis-engagement-001",
      "objective": "Map subnet 10.0.2.0/24",
      "priority": 1
    },
    {
      "goal_id": "aegis-goal-003",
      "parent_id": "aegis-engagement-001", 
      "objective": "Test web applications found",
      "priority": 2,
      "dependencies": ["aegis-goal-001", "aegis-goal-002"]
    }
  ]
}
```

### Example 2: Recursive Web Application Testing
```python
# Goal discovers web app, spawns deeper testing
goal = {
  "goal_id": "aegis-goal-web-001",
  "objective": "Test web application https://app.example.com",
  "recursive_patterns": [
    "discover_technologies",
    "test_authentication", 
    "test_input_validation",
    "test_authorization"
  ]
}

# Each pattern can spawn sub-goals if initial attempts don't yield results
```

### Example 3: Parallel Service Enumeration
```python
# Multiple services discovered, test them concurrently
services = ["ssh:22", "http:80", "https:443", "mysql:3306"]
for service in services:
  spawn_goal({
    "parent_id": "aegis-goal-001",
    "objective": f"Enumerate {service}",
    "priority": 3
  })
```

## 🔧 Configuration

### Environment Variables
```bash
# Concurrency Settings
AEGIS_MAX_CONCURRENT_GOALS=50
AEGIS_MAX_SUBGOALS_PER_GOAL=10
AEGIS_MAX_RECURSIVE_DEPTH=5

# Resource Limits
AEGIS_MAX_GOAL_EXECUTION_TIME=3600
AEGIS_MAX_GOAL_MEMORY_MB=512
AEGIS_MAX_AI_REQUESTS_PER_MINUTE=60

# Retry Settings
AEGIS_MAX_RETRY_ATTEMPTS=3
AEGIS_RETRY_BASE_DELAY=60
AEGIS_RETRY_MAX_DELAY=3600

# Queue Settings
AEGIS_GOAL_QUEUE_MAX_SIZE=1000
AEGIS_GOAL_QUEUE_TIMEOUT=86400
```

### Redis Configuration
```redis
# Goal state storage
maxmemory 1gb
maxmemory-policy allkeys-lru

# Pub/Sub for goal events
notify-keyspace-events Ex
```

## 📊 Monitoring Dashboard

### Key Metrics
- **Active Goals**: Current executing goals
- **Queue Depth**: Waiting goals
- **Success Rate**: % of goals completed successfully
- **Resource Utilization**: CPU, memory, network per goal
- **Recursive Depth**: Current/max depth reached
- **Failure Rate**: % of goals failing (by failure type)

### Alerts
- **High Queue Depth**: >100 goals waiting
- **Resource Exhaustion**: >90% of any resource
- **High Failure Rate**: >20% failures in 1 hour
- **Recursive Depth**: Approaching configured limit
- **System Health**: Any service unavailable

## 🎉 Benefits

### Compared to Current Architecture

| Feature | Current | New |
|---------|---------|-----|
| Concurrent Goals | ❌ Single | ✅ Multiple |
| Failure Isolation | ❌ Entire engagement fails | ✅ Only failed goal affected |
| Recursive Operations | ❌ Not supported | ✅ Full recursion support |
| Resource Efficiency | ❌ Sequential waste | ✅ Parallel utilization |
| Scalability | ❌ Limited by single thread | ✅ Horizontal scaling |
| Fault Tolerance | ❌ Low | ✅ High |
| Priority Management | ❌ Single priority | ✅ Per-goal priorities |
| Progress Tracking | ❌ Binary (complete/fail) | ✅ Granular progress |

---

This architecture enables Project Aegis to become a truly autonomous, distributed penetration testing system capable of handling complex, multi-faceted engagements with high reliability and efficiency.