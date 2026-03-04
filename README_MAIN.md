# Autonomous AI Software House 🤖

An experimental system that demonstrates **autonomous AI agents** collaborating to plan, develop, test, review, and ship software—working autonomously every day within a token quota.

## Overview

This project implements a **multi-agent software development company** where specialized AI agents work together in a structured workflow:

```
🌅 Standup → 📋 Planning → 💻 Development → 🧪 Testing → 👀 Review → 📊 Reporting → 🛑 Shutdown
```

Each day, the system:

1. **Plans** what to build by reviewing the backlog
2. **Develops** code by implementing selected features
3. **Tests** the implementation
4. **Reviews** code quality and architecture
5. **Documents** progress and saves state
6. **Stops** when daily token quota is reached

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run a single daily cycle
python main.py
```

## Architecture

### Agent System

| Agent               | Responsibility                            |
| ------------------- | ----------------------------------------- |
| **PM Agent**        | Planning, prioritization, task assignment |
| **Developer Agent** | Code implementation, file creation        |
| **QA Agent**        | Testing, bug detection, coverage          |
| **Reviewer Agent**  | Code review, approval, merging            |
| **Secretary Agent** | Documentation, memory, reporting          |

### Project Structure

```
├── agents/              # Agent implementations
├── graph/              # LangGraph workflow
├── tools/              # Token tracking, memory, git integration
├── memory/             # Persistent state (generated)
├── main.py             # Entry point
├── backlog.md          # Project backlog
└── .github/workflows/  # GitHub Actions schedule
```

## Daily Workflow

The system executes 7 phases each day:

1. **Standup** - Load project state and backlog
2. **Planning** - PM selects daily goal and assigns tasks
3. **Development** - Developer implements features in a branch
4. **Testing** - QA runs tests and analyzes code quality
5. **Review** - Reviewer approves code and merges to main
6. **Reporting** - Secretary generates reports and saves state
7. **Shutdown** - Prepare for next day's run

## Core Features

- **🔄 Stateful Execution** - Persists memory and state across days
- **💰 Token Budget Management** - Daily quota enforcement with detailed tracking
- **🔐 Git Integration** - Full workflow with branches, commits, and PRs
- **📚 Multi-tier Memory System** - Company, project, and per-agent memory
- **📊 Daily Reporting** - Comprehensive progress reports and metrics
- **⚡ Automated Execution** - GitHub Actions scheduling for daily runs

## Agents

### PM Agent

- Reads backlog and prioritizes work
- Creates daily development goals
- Assigns tasks to other agents
- Handles routing based on results

### Developer Agent

- Implements code based on tasks
- Creates and modifies project files
- Works in feature branches
- Commits implementation to Git

### QA Agent

- Discovers and runs tests
- Analyzes code quality
- Reports bugs and issues
- Generates coverage reports

### Reviewer Agent

- Reviews code changes
- Checks architecture compliance
- Approves or rejects changes
- Merges approved code to main

### Secretary Agent

- Documents project progress
- Maintains company memory
- Generates daily reports
- Archives completed tasks

## Token Management

The system enforces a daily token limit to keep costs reasonable:

```
Daily Limit: 100,000 tokens
├── PM Planning:      8,000
├── Development:     25,000
├── Testing:        10,000
├── Review:          8,000
├── Reporting:       2,000
└── Buffer:         47,000
```

Token tracking includes:

- Total usage per day
- Breakdown by model
- Breakdown by agent
- Graceful shutdown when quota exceeded

## Memory System

### Company Memory

Stores:

- Agent decisions and reasoning
- Project-level metrics
- Historical decisions
- Company-wide insights

### Project State

Tracks:

- Current branch
- Completed features
- Fixed bugs
- Merged PRs
- Documentation updates

### Agent Memory

Each agent stores:

- Tasks completed
- Current tasks
- Feedback received
- Work history

## Getting Started

### Prerequisites

- Python 3.10+
- Git & GitHub
- Virtual environment (recommended)

### Installation

```bash
# Clone repository
git clone <repo-url>
cd Autonomous-AI-Software-House

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment (optional)
export DAILY_TOKEN_LIMIT=100000
export OPENAI_API_KEY=your-key-here
export ANTHROPIC_API_KEY=your-key-here
```

### Run Locally

```bash
# Execute one daily cycle
python main.py

# Expected output:
# - 7 workflow phases executed
# - State saved to .memory/
# - Reports generated
# - Changes committed (if any)
```

### Set Up Automatic Daily Runs

1. **Push repo to GitHub**
2. **GitHub Actions automatically triggers at 8 AM UTC**
3. **View results in Actions tab**

To customize schedule, edit `.github/workflows/daily-workflow.yml`:

```yaml
on:
  schedule:
    - cron: "0 8 * * *" # 8 AM UTC daily
```

## Output Files

### Memory Directory (`.memory/`)

- `company_memory.json` - Company decisions and metrics
- `project_state.json` - Current project state
- `*_memory.json` - Per-agent memory
- `daily_log.md` - Activity log
- `daily_report_YYYY-MM-DD.md` - Daily report

### Repository

- Feature branches created automatically
- Commits with meaningful messages
- PRs merged to main branch
- Status tracked in commit history

## Extending the System

### Add a Custom Agent

1. Create `agents/custom_agent.py`:

```python
class CustomAgent:
    def __init__(self, company_memory=None):
        self.name = "custom_agent"
        self.company_memory = company_memory or CompanyMemory()

    def execute_task(self, task):
        # Implementation
        pass
```

2. Register in `graph/workflow_graph.py`:

```python
self.custom_agent = CustomAgent(company_memory=self.company_memory)
```

### Change LLM Models

Edit agent files to use different models:

```python
# For reasoning tasks
model_name = "gpt-4"  # Expensive but powerful

# For coding tasks
model_name = "deepseek-v3"  # Fast and cheap
```

### Modify Workflow Phases

Edit `graph/workflow_graph.py` to customize agent interaction and flow.

## Limitations & Future Work

### Current Limitations

- Simplified agent implementations (no real LLM calls in current version)
- Single project focus
- Limited error recovery
- No multi-threaded execution

### Planned Features

- [ ] Real LLM integration (OpenAI, Anthropic, etc.)
- [ ] Advanced error recovery
- [ ] Multi-project support
- [ ] Webhook notifications (Discord, Slack)
- [ ] Issue tracker integration
- [ ] Parallel agent execution
- [ ] Predictive priority scoring

## Configuration

### Environment Variables

```bash
DAILY_TOKEN_LIMIT=100000
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=claude-...
GITHUB_TOKEN=ghp_...
```

### Backlog Management

Edit `backlog.md` to define project work. Format:

```markdown
## Features to Implement

- Feature name (priority)

## Bug Fixes

- Bug description

## Documentation

- Doc item
```

## Observability

### View Progress

- Check `.memory/daily_log.md` for all activities
- Check `.memory/daily_report_*.md` for summaries
- Review git commits for code changes
- Check token usage in `.memory/token_usage.json`

### Monitor Automatically

1. GitHub Actions tab shows run history
2. Artifacts store daily memory snapshots
3. Step summaries show key metrics

## Example Daily Run

```
🤖 AI COMPANY DAILY WORKFLOW
┌──────────────────────────────────────────────────────────────┐

🌅 STANDUP PHASE
✅ Loaded backlog with 10 items

📋 PLANNING PHASE
🎯 Daily goal: Implement authentication system
📌 Assigned 3 tasks

💻 DEVELOPMENT PHASE
🔨 Implementing: authentication system
✅ Created branch: feature/auth_system
✅ Created files: src/auth.py, tests/test_auth.py
✅ Committed changes

🧪 TESTING PHASE
📊 Test Results:
   Status: PASSED
   Coverage: 83%

👀 REVIEW PHASE
📝 Review Status: APPROVED
✅ PR approved and merged to main

📊 REPORTING PHASE
📈 Project Summary Generated
📋 Daily Report Created
💾 Token Usage: 68,500 / 100,000 (68.5%)

🛑 SHUTDOWN PHASE
✅ State saved to disk
✅ Ready for next day's run

└──────────────────────────────────────────────────────────────┘
✅ Workflow Complete
```

## Contributing

This is an experimental project exploring AI agent cooperation. Contributions welcome!

## License

MIT License - See LICENSE file

---

**The future of AI-driven development 🚀**

_Built with curiosity and Python_

Last Updated: 2026-03-05
