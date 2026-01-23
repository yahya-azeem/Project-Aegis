use std::env;
use std::time::Duration;
use tokio::sync::mpsc;
use tokio::time::sleep;
use uuid::Uuid;
use redis::AsyncCommands;

pub mod models;
pub mod redis_utils;

use models::*;
use redis_utils::RedisClient;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    dotenv::dotenv().ok();

    let redis_host = env::var("REDIS_HOST").unwrap_or_else(|_| "redis".to_string());
    let redis_port = env::var("REDIS_PORT").unwrap_or_else(|_| "6379".to_string());
    let redis_password = env::var("REDIS_PASSWORD").unwrap_or_else(|_| "aegis-redis-pass".to_string());

    let redis_url = format!("redis://:{}@{}:{}/", redis_password, redis_host, redis_port);
    
    let redis_client = RedisClient::new(&redis_url)?;
    let mut con = redis_client.get_async_connection().await?;

    let engagement_id = env::var("ENGAGEMENT_ID").unwrap_or_else(|_| "aegis-engagement-1".to_string());
    let max_concurrent_goals: usize = env::var("AEGIS_MAX_CONCURRENT_GOALS")
        .unwrap_or_else(|_| "10".to_string())
        .parse()?;
    let max_recursive_depth: u8 = env::var("AEGIS_MAX_RECURSIVE_DEPTH")
        .unwrap_or_else(|_| "5".to_string())
        .parse()?;

    println!("Starting Aegis Orchestrator for engagement: {}", engagement_id);
    println!("Max concurrent goals: {}", max_concurrent_goals);
    println!("Max recursive depth: {}", max_recursive_depth);

    // Channel to receive completion signals from OODA loops
    let (tx, mut rx) = mpsc::channel(max_concurrent_goals);

    // Removed dummy goal initialization
    // let queue_len: usize = con.llen::<_, usize>(&format!("aegis:goals:queue:{}", engagement_id)).await?;
    // if queue_len == 0 {
    //     println!("Goal queue is empty. Adding some dummy goals for testing.");
    //     let dummy_goal1 = Goal {
    //         objective: "Scan subnet 10.0.1.0/24".to_string(),
    //         priority: 1,
    //         max_depth: max_recursive_depth,
    //         ..Default::default()
    //     };
    //     let dummy_goal2 = Goal {
    //         objective: "Test web application example.com".to_string(),
    //         priority: 2,
    //         max_depth: max_recursive_depth,
    //         ..Default::default()
    //     };
    //     con.rpush::<_, _, ()>(&format!("aegis:goals:queue:{}", engagement_id), serde_json::to_string(&dummy_goal1)?).await?;
    //     con.rpush::<_, _, ()>(&format!("aegis:goals:queue:{}", engagement_id), serde_json::to_string(&dummy_goal2)?).await?;
    // }


    loop {
        let active_goal_count: usize = con.scard::<_, usize>(&format!("aegis:goals:active:{}", engagement_id)).await?;

        if active_goal_count < max_concurrent_goals {
            let goal_json: Option<String> = con.lpop::<_, Option<String>>(&format!("aegis:goals:queue:{}", engagement_id), Default::default()).await?;

            if let Some(goal_json) = goal_json {
                let goal: Goal = serde_json::from_str(&goal_json)?;
                let goal_id = format!("aegis-goal-{}", Uuid::new_v4());

                let goal_state = GoalState {
                    goal_id: goal_id.clone(),
                    parent_goal_id: goal.parent_goal_id,
                    root_goal_id: goal.root_goal_id.unwrap_or_else(|| engagement_id.clone()),
                    engagement_id: engagement_id.clone(),
                    priority: goal.priority,
                    depth: goal.depth,
                    max_depth: goal.max_depth,
                    created_at: chrono::Utc::now().to_rfc3339(),
                    objective: goal.objective,
                    state: "queued".to_string(), // Initial state is queued
                    max_cycles: goal.max_cycles,
                    max_retries: goal.max_retries,
                    ..Default::default()
                };

                let goal_state_json = serde_json::to_string(&goal_state)?;
                con.set::<_, _, ()>(&format!("aegis:goal:{}:state", goal_id), goal_state_json).await?;
                con.sadd::<_, _, ()>(&format!("aegis:goals:active:{}", engagement_id), &goal_id).await?;

                println!("Spawning goal: {} (Objective: {})", goal_id, goal_state.objective);
                let ooda_tx = tx.clone();
                let ooda_redis_url = redis_url.clone();
                let ooda_engagement_id = engagement_id.clone(); // Clone engagement_id for the spawned task
                tokio::spawn(async move {
                    if let Err(e) = run_ooda_loop(goal_id.clone(), ooda_engagement_id, ooda_redis_url, ooda_tx).await {
                        eprintln!("Error in OODA loop for goal {}: {}", goal_id, e);
                    }
                });
            } else {
                // No goals in queue
                if active_goal_count == 0 {
                    println!("No more goals in queue and no active goals. Orchestrator shutting down.");
                    break;
                }
                println!("Goal queue empty, waiting for active goals to complete...");
                sleep(Duration::from_secs(5)).await;
            }
        } else {
            println!("Max concurrent goals reached ({}). Waiting for active goals to complete...", max_concurrent_goals);
            sleep(Duration::from_secs(5)).await;
        }

        // Process completion signals
        while let Ok(completed_goal_id) = rx.try_recv() {
            println!("Received completion signal for goal: {}", completed_goal_id);
            // The OODA loop itself handles updating Redis, so we just acknowledge here.
        }
    }

    Ok(())
}

async fn run_ooda_loop(
    goal_id: String,
    engagement_id: String,
    redis_url: String,
    tx: mpsc::Sender<String>,
) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let redis_client = RedisClient::new(&redis_url)?;
    let mut con = redis_client.get_async_connection().await?;

    // Load initial goal state
    let mut goal_state: GoalState = {
        let state_json: String = con.get::<_, String>(&format!("aegis:goal:{}:state", goal_id)).await?;
        serde_json::from_str(&state_json)?
    };

    println!("OODA loop for goal {} (Objective: {}) started.", goal_id, goal_state.objective);

    // Mark goal as active
    goal_state.state = "active".to_string();
    // goal_state.created_at = chrono::Utc::now().to_rfc3339(); // This is created_at, not activated_at
    con.set::<_, _, ()>(&format!("aegis:goal:{}:state", goal_id), serde_json::to_string(&goal_state)?).await?;

    // Simulate OODA loop cycles
    let max_cycles = goal_state.max_cycles;
    for cycle in 0..max_cycles {
        println!("Goal {} - Cycle {}/{}", goal_id, cycle + 1, max_cycles);

        // 1. Observe
        // In a real scenario, this would call an external service or execute tools
        sleep(Duration::from_secs(2)).await;
        println!("Goal {} - Observe complete.", goal_id);

        // 2. Orient
        sleep(Duration::from_secs(1)).await;
        println!("Goal {} - Orient complete.", goal_id);

        // 3. Decide
        sleep(Duration::from_secs(1)).await;
        println!("Goal {} - Decide complete.", goal_id);

        // 4. Act (simulate an action)
        let action_taken = true; // Simulate if an action was taken
        if action_taken {
            sleep(Duration::from_secs(3)).await;
            println!("Goal {} - Act complete.", goal_id);
            goal_state.actions_taken += 1;
        }

        // 5. Reflector (simulate approval)
        let reflector_approved = true; // Simulate if reflector approves
        if !reflector_approved {
            println!("Goal {} - Reflector disapproved. Retrying cycle.", goal_id);
            // In a real scenario, this might lead to re-orient/re-decide
            continue;
        }

        goal_state.cycles_completed += 1;
        con.set::<_, _, ()>(&format!("aegis:goal:{}:state", goal_id), serde_json::to_string(&goal_state)?).await?;

        // Simulate recursive spawning (simplified)
        if goal_state.depth < goal_state.max_depth && goal_state.cycles_completed == 1 { // Example condition
            println!("Goal {} - Simulating spawning sub-goals.", goal_id);
            let sub_goal = Goal {
                objective: format!("Sub-goal for {}", goal_state.objective),
                priority: goal_state.priority + 1,
                parent_goal_id: Some(goal_id.clone()),
                root_goal_id: Some(goal_state.root_goal_id.clone()),
                depth: goal_state.depth + 1,
                max_depth: goal_state.max_depth,
                max_cycles: goal_state.max_cycles,
                max_retries: goal_state.max_retries,
                ..Default::default()
            };
            con.rpush::<_, _, ()>(&format!("aegis:goals:queue:{}", engagement_id), serde_json::to_string(&sub_goal)?).await?;
            println!("Goal {} - Spawned a sub-goal.", goal_id);
        }

        sleep(Duration::from_secs(1)).await; // Small delay between cycles
    }

    // Mark as completed
    goal_state.state = "completed".to_string();
    goal_state.completed_at = Some(chrono::Utc::now().to_rfc3339());
    con.set::<_, _, ()>(&format!("aegis:goal:{}:state", goal_id), serde_json::to_string(&goal_state)?).await?;
    con.srem::<_, _, ()>(&format!("aegis:goals:active:{}", engagement_id), &goal_id).await?;
    con.lpush::<_, _, ()>(&format!("aegis:goals:completed:{}", engagement_id), serde_json::to_string(&goal_state)?).await?;

    println!("OODA loop for goal {} finished. State: {}", goal_id, goal_state.state);

    // Send completion signal to orchestrator
    tx.send(goal_id).await.map_err(|e| format!("Failed to send completion signal: {}", e))?;

    Ok(())
}
