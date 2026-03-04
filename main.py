#!/usr/bin/env python3
"""
Main entry point for the AI Company autonomous development system.
Orchestrates the complete daily workflow.
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from graph.workflow_graph import AICompanyWorkflow
from tools.token_tracker import TokenTracker
from tools.memory import CompanyMemory
from tools.github_tools import GitHubManager


def check_environment() -> dict:
    """Check and validate the environment."""
    checks = {
        "git_repo": os.path.exists(".git"),
        "memory_dir": os.path.exists(".memory"),
        "src_dir": os.path.exists("src"),
        "tests_dir": os.path.exists("tests"),
        "github_repo": True  # Would check actual GitHub config
    }
    
    # Create missing directories
    if not checks["memory_dir"]:
        os.makedirs(".memory", exist_ok=True)
        checks["memory_dir"] = True
    
    if not checks["src_dir"]:
        os.makedirs("src", exist_ok=True)
        checks["src_dir"] = True
    
    if not checks["tests_dir"]:
        os.makedirs("tests", exist_ok=True)
        checks["tests_dir"] = True
    
    return checks


def ensure_backlog():
    """Ensure backlog.md exists with sample tasks."""
    backlog_file = "backlog.md"
    
    if not os.path.exists(backlog_file):
        backlog_content = """# Project Backlog

## Features to Implement
- Implement user authentication system
- Create REST API endpoints
- Build React frontend components
- Setup database schema
- Implement error handling
- Create logging system
- Build deployment pipeline
- Add performance monitoring
- Implement caching layer
- Write API documentation

## Bug Fixes
- Fix memory leak in background task
- Optimize database queries
- Improve error messages

## Documentation
- Update README
- Create API documentation
- Add deployment guide
"""
        with open(backlog_file, 'w') as f:
            f.write(backlog_content)
        print("✅ Created sample backlog.md")


def ensure_initial_structure():
    """Ensure basic project structure exists."""
    # Create src/__init__.py if missing
    src_init = "src/__init__.py"
    if not os.path.exists(src_init):
        with open(src_init, 'w') as f:
            f.write('"""Project source code module."""\\n')
    
    # Create tests/__init__.py if missing
    tests_init = "tests/__init__.py"
    if not os.path.exists(tests_init):
        with open(tests_init, 'w') as f:
            f.write('"""Project tests module."""\\n')


def initialize_memory():
    """Initialize company memory if needed."""
    memory = CompanyMemory()
    memory.save_company_memory()
    memory.save_project_state()
    return memory


def main():
    """Main orchestration function."""
    print("\\n" + "="*70)
    print("🤖 AUTONOMOUS AI SOFTWARE HOUSE - DAILY ORCHESTRATOR")
    print("="*70)
    
    # Check environment
    print("\\n🔍 Checking environment...")
    env_checks = check_environment()
    for check, status in env_checks.items():
        symbol = "✅" if status else "❌"
        print(f"   {symbol} {check}")
    
    # Ensure backlog exists
    ensure_backlog()
    ensure_initial_structure()
    
    # Initialize memory
    print("\\n📚 Initializing memory system...")
    company_memory = initialize_memory()
    
    # Configure token limits
    daily_token_limit = int(os.getenv("DAILY_TOKEN_LIMIT", "100000"))
    print(f"\\n💰 Token limit: {daily_token_limit:,} tokens/day")
    
    # Create and run workflow
    print("\\n🚀 Initializing workflow...")
    workflow = AICompanyWorkflow(repo_path=".", token_limit=daily_token_limit)
    
    # Run daily workflow
    print("\\n📅 Starting daily workflow...")
    result = workflow.run()
    
    # Print final summary
    print("\\n📊 DAILY WORKFLOW SUMMARY")
    print("-" * 70)
    print(f"Phases Completed: {len(result['completed_phases'])}")
    for phase in result['completed_phases']:
        print(f"  ✅ {phase}")
    
    if result['failed_at']:
        print(f"\\n⚠️ Stopped at phase: {result['failed_at']}")
    
    # Final status
    token_tracker = workflow.token_tracker
    token_status = token_tracker.get_status()
    print(f"\\n💾 State saved to .memory/")
    print(f"📈 Daily tokens: {token_status['used']}/{token_status['limit']}")
    
    print("\\n✅ Workflow execution complete!")
    print("="*70 + "\\n")
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\\n\\n🛑 Workflow interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\\n\\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
