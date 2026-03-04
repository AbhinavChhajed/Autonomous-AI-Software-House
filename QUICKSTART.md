# Quick Start Guide ⚡

Get your autonomous AI software company up and running in **5 minutes**!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Run Your First Daily Cycle

```bash
python main.py
```

That's it! The system will:

1. 🌅 **Standup** - Load backlog and project state
2. 📋 **Planning** - Select daily goal
3. 💻 **Development** - Implement the feature
4. 🧪 **Testing** - Run tests and check quality
5. 👀 **Review** - Code review and merge
6. 📊 **Reporting** - Generate reports
7. 🛑 **Shutdown** - Save state for next day

## Step 3 (Optional): Set Up Automatic Daily Runs

Push to GitHub and the system runs automatically at 8 AM UTC every day!

```bash
git push origin main
```

## What Gets Created?

After the first run, you'll see:

```
.memory/                    # Memory and state files
├── company_memory.json    # Company decisions
├── daily_log.md           # Activity log
└── daily_report_*.md      # Progress reports

src/                       # Generated source code
tests/                     # Generated tests
```

## Check Your Progress

```bash
# View daily report
cat .memory/daily_report_*.md

# View activity log
cat .memory/daily_log.md

# Check token usage
cat .memory/token_usage.json

# View git history
git log
```

## Customize Your Project

Edit `backlog.md` with features you want to build:

```markdown
## Features to Implement

- My awesome feature
- Another great feature

## Bug Fixes

- Fix this bug
- Improve that thing
```

## Next Steps

1. ✅ Run `python main.py` for first time
2. 📝 Edit `backlog.md` with your tasks
3. 🔄 Run again daily (or push to GitHub for automatic runs)
4. 📊 Check `.memory/` for reports and progress

## Troubleshooting

**Error: Module not found**

```bash
source venv/bin/activate  # or: venv\Scripts\activate on Windows
```

**Want to customize models?**
Edit `config.py` or create `.env` file

**Ready to integrate with real LLMs?**
See `INSTALL.md` and `README_MAIN.md` for advanced setup

---

**That's it! You now have a working autonomous AI development team! 🤖**

For more details, see:

- [INSTALL.md](INSTALL.md) - Detailed installation
- [README_MAIN.md](README_MAIN.md) - Architecture & features
- [CONTRIBUTING.md](CONTRIBUTING.md) - How to contribute
