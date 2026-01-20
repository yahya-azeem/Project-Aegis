# Project Aegis Concurrent Multi-Goal Usage Examples

This document provides practical examples of how to use the new concurrent, multi-goal, and recursive capabilities of Project Aegis.

## 🚀 Quick Start: Concurrent Engagement

### Example 1: Network-Wide Penetration Test

Instead of testing one subnet at a time, spawn multiple goals concurrently:

```bash
# Start a concurrent engagement
curl -X POST http://localhost:5678/webhook/goal-orchestrator \
  -H "Content-Type: application/json" \
  -d '{
    "engagement_id": "aegis-network-pentest-001",
    "max_concurrent_goals": 20,
    "max_recursive_depth": 4,
    "goals": [
      {
        "objective": "Map and penetrate subnet 10.0.1.0/24",
        "priority": 1,
        "depth": 0,
        "scope": {
          "allowed_ips": ["10.0.1.0/24"],
          "allowed_ports": [22, 80, 443, 3389],
          "forbidden_ports": [135, 445]
        },
        "resources": {
          "max_execution_time": 3600,
          "tools_allowed": ["nmap", "masscan", "ffuf", "metasploit"]
        }
      },
      {
        "objective": "Map and penetrate subnet 10.0.2.0/24", 
        "priority": 1,
        "depth": 0,
        "scope": {
          "allowed_ips": ["10.0.2.0/24"],
          "allowed_ports": [22, 80, 443, 3389],
          "forbidden_ports": [135, 445]
        }
      },
      {
        "objective": "Test web applications on discovered hosts",
        "priority": 2,
        "depth": 0,
        "dependencies": ["subnet-001", "subnet-002"],
        "recursive_patterns": [
          "discover_technologies",
          "test_authentication",
          "test_input_validation",
          "test_authorization"
        ]
      },
      {
        "objective": "Social engineering assessment - gather email addresses",
        "priority": 3,
        "depth": 0,
        "scope": {
          "allowed_domains": ["company.com"],
          "osint_sources": ["linkedin", "github", "twitter"]
        }
      }
    ]
  }'
```

## 🔁 Recursive Self-Calling Examples

### Example 2: Web Application Deep Testing

A goal discovers a web application and recursively spawns deeper testing:

```json
{
  "goal_id": "aegis-webapp-initial-001",
  "objective": "Test web application https://app.company.com",
  "priority": 1,
  "depth": 0,
  "recursive_patterns": [
    {
      "pattern": "discover_technologies",
      "priority": 1,
      "tools": ["whatweb", "wappalyzer"]
    },
    {
      "pattern": "test_authentication", 
      "priority": 2,
      "tools": ["burpsuite", "ffuf"],
      "conditions": ["login_form_found"]
    },
    {
      "pattern": "test_input_validation",
      "priority": 3,
      "tools": ["sqlmap", "xsstrike"],
      "conditions": ["input_fields_found"]
    },
    {
      "pattern": "test_authorization",
      "priority": 4,
      "tools": ["burpsuite"],
      "conditions": ["multiple_roles_found"]
    }
  ],
  "subgoals": [
    {
      "objective": "Technology discovery for https://app.company.com",
      "priority": 1,
      "depth": 1,
      "tools": ["whatweb", "wappalyzer", "nmap"],
      "expected_outputs": ["tech_stack", "server_info", "frameworks"]
    },
    {
      "objective": "Directory and file enumeration",
      "priority": 2, 
      "depth": 1,
      "tools": ["ffuf", "dirb"],
      "wordlists": ["common.txt", "api.txt"]
    }
  ]
}
```

### Example 3: Network Service Enumeration

Recursive enumeration that deepens based on findings:

```json
{
  "goal_id": "aegis-service-enum-001",
  "objective": "Enumerate services on 10.0.1.100",
  "priority": 1,
  "depth": 0,
  "recursive_patterns": [
    {
      "pattern": "initial_scan",
      "depth": 0,
      "tools": ["nmap", "masscan"],
      "ports": "top-1000"
    },
    {
      "pattern": "service_versioning", 
      "depth": 1,
      "tools": ["nmap", "nc"],
      "ports": "discovered_open_ports",
      "conditions": ["services_found"]
    },
    {
      "pattern": "deep_enumeration",
      "depth": 2,
      "tools": ["nmap", "unicornscan"],
      "ports": "all-65535",
      "conditions": ["high_value_target"]
    },
    {
      "pattern": "vulnerability_scanning",
      "depth": 3,
      "tools": ["nmap", "vulners"],
      "conditions": ["service_versions_known"]
    }
  ]
}
```

## 🎯 Advanced Patterns

### Pattern 1: Parallel Exploration with Priority

```json
{
  "engagement_id": "aegis-parallel-explore-001",
  "goals": [
    {
      "objective": "Explore web applications",
      "priority": 1,
      "subgoals": [
        {
          "objective": "Test https://app1.company.com",
          "priority": 1,
          "depth": 1
        },
        {
          "objective": "Test https://app2.company.com", 
          "priority": 2,
          "depth": 1
        },
        {
          "objective": "Test https://api.company.com",
          "priority": 3,
          "depth": 1
        }
      ]
    },
    {
      "objective": "Network infrastructure assessment",
      "priority": 2,
      "subgoals": [
        {
          "objective": "Map DMZ network",
          "priority": 1,
          "depth": 1
        },
        {
          "objective": "Map internal network",
          "priority": 2,
          "depth": 1
        },
        {
          "objective": "Test network segmentation",
          "priority": 3,
          "depth": 1
        }
      ]
    }
  ]
}
```

### Pattern 2: Conditional Recursive Spawning

```json
{
  "goal_id": "aegis-conditional-001",
  "objective": "Comprehensive web testing with conditional recursion",
  "recursive_conditions": [
    {
      "trigger": "login_form_found",
      "action": "spawn_auth_testing",
      "subgoal": {
        "objective": "Test authentication mechanisms",
        "priority": 1,
        "tools": ["burpsuite", "ffuf"],
        "recursive_patterns": [
          {
            "pattern": "brute_force_login",
            "conditions": ["weak_password_policy"],
            "priority": 1
          },
          {
            "pattern": "session_testing",
            "conditions": ["session_tokens_found"],
            "priority": 2
          }
        ]
      }
    },
    {
      "trigger": "admin_interface_found",
      "action": "spawn_admin_testing",
      "subgoal": {
        "objective": "Test admin interface security",
        "priority": 1,
        "tools": ["burpsuite"],
        "recursive_patterns": [
          {
            "pattern": "privilege_escalation",
            "conditions": ["multiple_roles_found"],
            "priority": 1
          }
        ]
      }
    },
    {
      "trigger": "file_upload_found",
      "action": "spawn_upload_testing",
      "subgoal": {
        "objective": "Test file upload security",
        "priority": 2,
        "tools": ["burpsuite", "custom_upload_tester"]
      }
    }
  ]
}
```

### Pattern 3: Resource-Adaptive Recursion

```json
{
  "goal_id": "aegis-adaptive-001",
  "objective": "Adaptive penetration testing based on findings",
  "resource_limits": {
    "max_concurrent_subgoals": 5,
    "max_execution_time_per_subgoal": 1800,
    "priority_threshold": 3
  },
  "adaptive_patterns": [
    {
      "finding_type": "critical_vulnerability",
      "response": {
        "action": "spawn_exploitation",
        "priority": 1,
        "resources": {
          "max_concurrent": 3,
          "max_time": 3600,
          "tools": ["metasploit", "custom_exploits"]
        }
      }
    },
    {
      "finding_type": "high_value_target",
      "response": {
        "action": "spawn_deep_assessment",
        "priority": 2,
        "resources": {
          "max_concurrent": 2,
          "max_time": 2400,
          "tools": ["nmap", "burpsuite", "custom_scripts"]
        }
      }
    },
    {
      "finding_type": "low_value_target",
      "response": {
        "action": "spawn_basic_testing",
        "priority": 5,
        "resources": {
          "max_concurrent": 1,
          "max_time": 600,
          "tools": ["nmap"]
        }
      }
    }
  ]
}
```

## 📊 Monitoring Concurrent Goals

### Real-time Goal Tracking

```bash
# Check active goals
curl http://localhost:5678/webhook/goal-status \
  -H "Content-Type: application/json" \
  -d '{"engagement_id": "aegis-network-pentest-001"}'
```

### Expected Response
```json
{
  "engagement_id": "aegis-network-pentest-001",
  "active_goals": [
    {
      "goal_id": "aegis-goal-001",
      "objective": "Map subnet 10.0.1.0/24",
      "state": "active",
      "cycles_completed": 3,
      "actions_taken": 8,
      "depth": 0,
      "priority": 1,
      "started_at": "2024-01-15T10:00:00Z",
      "current_phase": "act"
    },
    {
      "goal_id": "aegis-goal-002", 
      "objective": "Map subnet 10.0.2.0/24",
      "state": "active",
      "cycles_completed": 2,
      "actions_taken": 5,
      "depth": 0,
      "priority": 1,
      "started_at": "2024-01-15T10:05:00Z",
      "current_phase": "orient"
    },
    {
      "goal_id": "aegis-goal-003",
      "objective": "Test web app on 10.0.1.50",
      "state": "active",
      "cycles_completed": 1,
      "actions_taken": 2,
      "depth": 1,
      "priority": 2,
      "parent_goal": "aegis-goal-001",
      "started_at": "2024-01-15T10:15:00Z",
      "current_phase": "decide"
    }
  ],
  "queued_goals": [
    {
      "objective": "Social engineering assessment",
      "priority": 3,
      "depth": 0
    }
  ],
  "completed_goals": [
    {
      "goal_id": "aegis-goal-004",
      "objective": "Initial reconnaissance",
      "completed_at": "2024-01-15T10:10:00Z",
      "cycles": 2,
      "actions": 3,
      "findings": ["3 open ports found", "web server detected"]
    }
  ],
  "failed_goals": [
    {
      "goal_id": "aegis-goal-005",
      "objective": "Test inaccessible subnet",
      "failed_at": "2024-01-15T10:08:00Z",
      "error": "Network unreachable",
      "retry_scheduled": false
    }
  ],
  "statistics": {
    "total_goals_spawned": 8,
    "active_count": 3,
    "completed_count": 4,
    "failed_count": 1,
    "max_recursive_depth": 2,
    "average_cycle_time": "4.2 minutes"
  }
}
```

## 🔧 Configuration Options

### Environment Variables

```bash
# Concurrency Settings
AEGIS_MAX_CONCURRENT_GOALS=50          # Max simultaneous goals
AEGIS_MAX_SUBGOALS_PER_GOAL=10         # Max sub-goals per goal
AEGIS_MAX_RECURSIVE_DEPTH=5            # Max recursion depth

# Resource Limits
AEGIS_MAX_GOAL_EXECUTION_TIME=3600     # Max seconds per goal
AEGIS_MAX_GOAL_MEMORY_MB=512           # Max memory per goal
AEGIS_MAX_AI_REQUESTS_PER_MINUTE=60    # AI API rate limit

# Retry Settings
AEGIS_MAX_RETRY_ATTEMPTS=3             # Max retries per goal
AEGIS_RETRY_BASE_DELAY=60              # Base retry delay (seconds)
AEGIS_RETRY_MAX_DELAY=3600             # Max retry delay (seconds)

# Queue Settings
AEGIS_GOAL_QUEUE_MAX_SIZE=1000         # Max queued goals
AEGIS_GOAL_QUEUE_TIMEOUT=86400         # Goal timeout (seconds)
```

### Goal-Specific Configuration

```json
{
  "goal_id": "aegis-custom-config-001",
  "objective": "Custom configured goal",
  "priority": 1,
  "depth": 0,
  "max_cycles": 20,
  "resources": {
    "max_execution_time": 7200,
    "max_memory_mb": 1024,
    "tools_allowed": ["nmap", "masscan", "burpsuite", "metasploit"],
    "tools_forbidden": ["destructive_exploits"],
    "max_concurrent_tools": 3
  },
  "retry": {
    "max_attempts": 5,
    "base_delay": 120,
    "max_delay": 7200,
    "backoff_multiplier": 2
  },
  "recursive": {
    "max_depth": 4,
    "max_subgoals": 15,
    "spawn_conditions": ["high_value_finding", "incomplete_coverage"]
  }
}
```

## 🎯 Best Practices

### 1. Goal Granularity
- **Fine-grained goals**: Better parallelization, easier debugging
- **Coarse-grained goals**: Less overhead, simpler management
- **Recommendation**: 15-30 minute execution time per goal

### 2. Priority Management
- **Priority 1**: Critical paths, high-value targets
- **Priority 2-3**: Standard testing
- **Priority 4-5**: Opportunistic, low-impact
- **Dynamic adjustment**: Based on findings

### 3. Recursive Depth Guidelines
- **Depth 0**: Main engagement goals
- **Depth 1-2**: Sub-goals based on discoveries
- **Depth 3-4**: Deep enumeration and testing
- **Depth 5+**: Specialized, targeted testing

### 4. Resource Management
- **Monitor Redis memory usage**
- **Set appropriate timeouts**
- **Use priority queues for resource contention**
- **Implement graceful degradation**

### 5. Failure Handling
- **Distinguish retryable vs non-retryable failures**
- **Use exponential backoff for retries**
- **Log comprehensive failure information**
- **Alert on high failure rates**

## 📈 Performance Optimization

### Concurrent Goal Tuning

```json
{
  "optimization_strategy": "adaptive",
  "resource_monitoring": {
    "redis_memory_threshold": 0.8,
    "ai_api_rate_limit_threshold": 0.9,
    "concurrent_goal_threshold": 0.8
  },
  "auto_scaling": {
    "enabled": true,
    "max_concurrent_goals": 100,
    "min_concurrent_goals": 5,
    "scale_up_threshold": 0.7,
    "scale_down_threshold": 0.3
  }
}
```

### Recursive Pattern Optimization

```json
{
  "pattern_optimization": {
    "cache_discovery_results": true,
    "deduplicate_similar_goals": true,
    "merge_overlapping_scopes": true,
    "prune_low_priority_branches": true
  },
  "learning": {
    "track_success_patterns": true,
    "adjust_priorities_based_on_findings": true,
    "optimize_tool_selection": true
  }
}
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Too Many Concurrent Goals
```bash
# Check active goal count
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  scard aegis:goals:active:aegis-engagement-001

# If too high, reduce max_concurrent_goals
# Restart orchestrator with lower limit
```

#### 2. Recursive Depth Too Deep
```bash
# Check max depth reached
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  get aegis:engagement:aegis-engagement-001:max_depth_reached

# Adjust AEGIS_MAX_RECURSIVE_DEPTH in .env
```

#### 3. Redis Memory Issues
```bash
# Check Redis memory usage
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD info memory

# If high, consider:
# - Lowering goal state retention
# - Reducing max concurrent goals
# - Adding Redis memory limits
```

#### 4. Goal Failures
```bash
# Check failed goals
docker exec aegis-redis redis-cli -a $REDIS_PASSWORD \
  lrange aegis:goals:errors:aegis-engagement-001 0 -1

# Analyze failure patterns
# Adjust retry settings or scope
```

## 🎉 Success Metrics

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

The concurrent multi-goal architecture enables Project Aegis to handle complex, distributed penetration testing scenarios with high efficiency and reliability. By leveraging parallel execution and recursive self-calling, Aegis can explore attack surfaces more comprehensively while maintaining fault tolerance and resource efficiency.