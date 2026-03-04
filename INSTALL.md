# Installation and Setup Guide

## Prerequisites

- **Python 3.10+** - Download from [python.org](https://www.python.org/downloads/)
- **Git** - Download from [git-scm.com](https://git-scm.com/)
- **GitHub Account** - For automatic daily runs (optional)

## Local Setup

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/Autonomous-AI-Software-House.git
cd Autonomous-AI-Software-House
```

### 2. Create Python Virtual Environment

**On macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment (Optional)

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` with your settings. Key variables:

```bash
# Token Management
DAILY_TOKEN_LIMIT=100000

# LLM API Keys (for actual LLM integration)
# OPENAI_API_KEY=your-key-here
# ANTHROPIC_API_KEY=your-key-here

# GitHub Integration
# GITHUB_TOKEN=your-github-token
```

### 5. Test Local Installation

Run a single daily cycle:

```bash
python main.py
```

Expected output:

```
🤖 AUTONOMOUS AI SOFTWARE HOUSE - DAILY ORCHESTRATOR

🔍 Checking environment...
   ✅ git_repo
   ✅ memory_dir
   ✅ src_dir
   ✅ tests_dir
   ✅ github_repo

📚 Initializing memory system...
💰 Token limit: 100,000 tokens/day

🚀 Initializing workflow...

📅 Starting daily workflow...

🌅 STANDUP PHASE
✅ Loaded backlog with 10 items
...
```

After successful run, you'll see:

- New branch created in git
- New files in `src/` and `tests/`
- Reports saved to `.memory/`

## GitHub Actions Setup

### 1. Push to GitHub

```bash
git remote add origin https://github.com/yourusername/Autonomous-AI-Software-House.git
git branch -M main
git push -u origin main
```

### 2. Configure Secrets (Optional)

For automatic daily runs to use real LLM models:

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Add secrets:
   - `OPENAI_API_KEY=sk-...`
   - `ANTHROPIC_API_KEY=claude-...`
   - `DAILY_TOKEN_LIMIT=100000`

3. Uncomment environment variables in `.github/workflows/daily-workflow.yml`

### 3. Enable GitHub Actions

1. Go to **Actions** tab
2. Click "I understand my workflows, go ahead and enable them"
3. Workflow will run at **8 AM UTC daily**

To run immediately:

1. **Actions** → **AI Company Daily Workflow** → **Run workflow** → **Run**

## File Structure After Setup

After first run, your directory structure will look like:

```
Autonomous-AI-Software-House/
├── .github/
│   └── workflows/
│       └── daily-workflow.yml
├── .memory/                           # Created by system
│   ├── company_memory.json           # Company state
│   ├── project_state.json            # Project state
│   ├── pm_agent_memory.json          # PM agent's memory
│   ├── developer_agent_memory.json   # Developer's memory
│   ├── qa_agent_memory.json          # QA's memory
│   ├── reviewer_agent_memory.json    # Reviewer's memory
│   ├── secretary_agent_memory.json   # Secretary's memory
│   ├── token_usage.json              # Token tracking
│   ├── daily_log.md                  # Activity log
│   └── daily_report_YYYY-MM-DD.md   # Daily report
├── src/                              # Created/modified by agents
│   ├── __init__.py
│   └── ... (agent-generated files)
├── tests/                            # Created/modified by agents
│   ├── __init__.py
│   └── ... (test files)
├── agents/
├── graph/
├── tools/
├── venv/                             # Virtual environment
├── .env                              # Your local configuration
├── .env.example
├── .gitignore
├── backlog.md                        # Project backlog
├── config.py                         # Configuration loader
├── main.py
├── requirements.txt
└── README.md
```

## Troubleshooting

### Issue: Module not found errors

**Solution:**

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# If still having issues, reinstall
pip install -r requirements.txt --force-reinstall
```

### Issue: Git errors

**Solution:**

```bash
# Configure git
git config --global user.email "you@example.com"
git config --global user.name "Your Name"

# Initialize git if needed
git init
git add .
git commit -m "Initial commit"
```

### Issue: Permission denied on macOS/Linux

**Solution:**

```bash
chmod +x main.py
python main.py
```

### Issue: Python version mismatch

**Solution:**

```bash
# Check Python version
python3 --version

# Should be 3.10 or higher
# If not, install correct version and use:
python3 -m venv venv
```

## Configuration Options

See `config.py` and `.env.example` for all available options:

| Variable                  | Default           | Description               |
| ------------------------- | ----------------- | ------------------------- |
| `DAILY_TOKEN_LIMIT`       | 100000            | Tokens available per day  |
| `PM_MODEL`                | claude-3.5-sonnet | Model for PM agent        |
| `DEVELOPER_MODEL`         | deepseek-v3       | Model for developer agent |
| `REPO_PATH`               | .                 | Repository path           |
| `MEMORY_DIR`              | .memory           | Memory storage directory  |
| `AUTO_MERGE_APPROVED_PRS` | true              | Auto-merge approved PRs   |

## Next Steps

1. ✅ Local installation complete
2. **Edit `backlog.md`** to define your project work
3. **Run `python main.py`** to start the workflow
4. **Push to GitHub** for automatic daily runs
5. **Monitor progress** in `.memory/daily_log.md`

## Getting Help

- Check the main [README.md](README.md) for architecture overview
- Review agent documentation in `agents/` directory
- Check daily logs in `.memory/daily_log.md`

---

**Ready to start building? Run: `python main.py`**
