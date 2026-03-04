"""Configuration for AI Company System"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Token Management
DAILY_TOKEN_LIMIT = int(os.getenv("DAILY_TOKEN_LIMIT", "100000"))
TOKEN_WARNING_THRESHOLD = int(os.getenv("TOKEN_WARNING_THRESHOLD", "80000"))

# LLM Models
PM_MODEL = os.getenv("PM_MODEL", "claude-3.5-sonnet")
DEVELOPER_MODEL = os.getenv("DEVELOPER_MODEL", "deepseek-v3")
QA_MODEL = os.getenv("QA_MODEL", "deepseek-v3")
REVIEWER_MODEL = os.getenv("REVIEWER_MODEL", "claude-3.5-sonnet")
SECRETARY_MODEL = os.getenv("SECRETARY_MODEL", "deepseek-v3")

# Repository Configuration
REPO_PATH = os.getenv("REPO_PATH", ".")
BACKLOG_FILE = os.getenv("BACKLOG_FILE", "backlog.md")
MEMORY_DIR = os.getenv("MEMORY_DIR", ".memory")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# Workflow Configuration
AUTO_MERGE_APPROVED_PRS = os.getenv("AUTO_MERGE_APPROVED_PRS", "true").lower() == "true"
GIT_COMMIT_PREFIX = os.getenv("GIT_COMMIT_PREFIX", "[AI]")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Notification Configuration (Optional)
DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK", "")
SLACK_WEBHOOK = os.getenv("SLACK_WEBHOOK", "")

# Feature Flags
ENABLE_LLM_INTEGRATION = os.getenv("ENABLE_LLM_INTEGRATION", "false").lower() == "true"
ENABLE_SANDBOX_EXECUTION = os.getenv("ENABLE_SANDBOX_EXECUTION", "false").lower() == "true"
ENABLE_NOTIFICATIONS = os.getenv("ENABLE_NOTIFICATIONS", "false").lower() == "true"

# Default values for testing
class Config:
    """Configuration class for type hints."""
    daily_token_limit: int = DAILY_TOKEN_LIMIT
    pm_model: str = PM_MODEL
    developer_model: str = DEVELOPER_MODEL
    repo_path: str = REPO_PATH
    memory_dir: str = MEMORY_DIR
