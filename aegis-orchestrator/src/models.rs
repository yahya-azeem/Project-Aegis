use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize, Default, Clone)]
pub struct Goal {
    pub objective: String,
    #[serde(default)]
    pub priority: u8,
    #[serde(default)]
    pub parent_goal_id: Option<String>,
    #[serde(default)]
    pub root_goal_id: Option<String>,
    #[serde(default)]
    pub depth: u8,
    #[serde(default)]
    pub max_depth: u8,
    #[serde(default = "default_max_cycles")]
    pub max_cycles: u32,
    #[serde(default = "default_max_retries")]
    pub max_retries: u32,
}

fn default_max_cycles() -> u32 {
    10 // Default value from n8n workflow
}

fn default_max_retries() -> u32 {
    3 // Default value from n8n workflow
}

#[derive(Debug, Serialize, Deserialize, Default, Clone)]
pub struct GoalState {
    pub goal_id: String,
    pub parent_goal_id: Option<String>,
    pub root_goal_id: String,
    pub engagement_id: String,
    pub priority: u8,
    pub depth: u8,
    pub max_depth: u8,
    pub created_at: String,
    pub objective: String,
    pub state: String,
    #[serde(default)]
    pub cycles_completed: u32,
    #[serde(default)]
    pub actions_taken: u32,
    #[serde(default)]
    pub findings: Vec<String>,
    #[serde(default)]
    pub subgoals: Vec<Goal>,
    #[serde(default)]
    pub completed_at: Option<String>,
    #[serde(default)]
    pub failed_at: Option<String>,
    #[serde(default)]
    pub error_message: Option<String>,
    #[serde(default)]
    pub retry_count: u32,
    #[serde(default = "default_max_cycles")]
    pub max_cycles: u32,
    #[serde(default = "default_max_retries")]
    pub max_retries: u32,
}