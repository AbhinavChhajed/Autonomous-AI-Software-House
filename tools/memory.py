"""Memory persistence for the AI company."""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional


class CompanyMemory:
    """Persistent memory for the AI company - stores state across days."""
    
    def __init__(self, memory_dir: str = ".memory"):
        self.memory_dir = memory_dir
        os.makedirs(memory_dir, exist_ok=True)
        
        self.company_memory_file = os.path.join(memory_dir, "company_memory.json")
        self.project_state_file = os.path.join(memory_dir, "project_state.json")
        self.daily_log_file = os.path.join(memory_dir, "daily_log.md")
        
        self.company_memory = self._load_json(self.company_memory_file) or {
            "created_at": datetime.now().isoformat(),
            "projects": [],
            "agents": {},
            "decisions": [],
            "metrics": {}
        }
        
        self.project_state = self._load_json(self.project_state_file) or {
            "current_branch": "main",
            "features_completed": [],
            "bugs_fixed": [],
            "prs_merged": [],
            "documentation_updated": []
        }
    
    def _load_json(self, filepath: str) -> Optional[Dict]:
        """Load JSON file if it exists."""
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading {filepath}: {e}")
        return None
    
    def _save_json(self, filepath: str, data: Dict):
        """Save data to JSON file."""
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def save_company_memory(self):
        """Save company memory to disk."""
        self._save_json(self.company_memory_file, self.company_memory)
    
    def save_project_state(self):
        """Save project state to disk."""
        self._save_json(self.project_state_file, self.project_state)
    
    def add_agent_decision(self, agent: str, task: str, decision: str, reasoning: str):
        """Record an agent decision."""
        decision_record = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "task": task,
            "decision": decision,
            "reasoning": reasoning
        }
        if "decisions" not in self.company_memory:
            self.company_memory["decisions"] = []
        self.company_memory["decisions"].append(decision_record)
        self.save_company_memory()
    
    def add_project_feature(self, feature_name: str, description: str, status: str = "in_progress"):
        """Add a feature to project state."""
        feature = {
            "name": feature_name,
            "description": description,
            "status": status,
            "started_at": datetime.now().isoformat()
        }
        if "features_completed" not in self.project_state:
            self.project_state["features_completed"] = []
        self.project_state["features_completed"].append(feature)
        self.save_project_state()
    
    def update_metric(self, metric_name: str, value: Any):
        """Update a project metric."""
        if "metrics" not in self.company_memory:
            self.company_memory["metrics"] = {}
        self.company_memory["metrics"][metric_name] = {
            "value": value,
            "updated_at": datetime.now().isoformat()
        }
        self.save_company_memory()
    
    def get_project_summary(self) -> str:
        """Generate a summary of project progress."""
        features = self.project_state.get("features_completed", [])
        bugs = self.project_state.get("bugs_fixed", [])
        prs = self.project_state.get("prs_merged", [])
        
        summary = f"""# Project Summary

## Progress
- Features Completed: {len(features)}
- Bugs Fixed: {len(bugs)}
- PRs Merged: {len(prs)}

## Recent Features
"""
        for feature in features[-5:]:  # Last 5 features
            summary += f"- {feature.get('name', 'Unknown')}: {feature.get('status', 'unknown')}\n"
        
        return summary
    
    def append_daily_log(self, content: str):
        """Append to daily log."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"\n## {timestamp}\n{content}\n"
        
        if os.path.exists(self.daily_log_file):
            with open(self.daily_log_file, 'a') as f:
                f.write(log_entry)
        else:
            with open(self.daily_log_file, 'w') as f:
                f.write(f"# Daily Logs\n{log_entry}")
    
    def get_summary(self) -> Dict:
        """Get complete memory summary."""
        return {
            "company_memory": self.company_memory,
            "project_state": self.project_state,
            "summary": self.get_project_summary()
        }


class AgentMemory:
    """Individual memory for each agent to track their work."""
    
    def __init__(self, agent_name: str, memory_dir: str = ".memory"):
        self.agent_name = agent_name
        self.memory_file = os.path.join(memory_dir, f"{agent_name}_memory.json")
        self.memory = self._load() or {
            "agent": agent_name,
            "created_at": datetime.now().isoformat(),
            "tasks_completed": [],
            "current_tasks": [],
            "feedback_history": []
        }
    
    def _load(self) -> Optional[Dict]:
        """Load agent memory from disk."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return None
    
    def save(self):
        """Save agent memory to disk."""
        os.makedirs(os.path.dirname(self.memory_file) or ".", exist_ok=True)
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=2, default=str)
    
    def add_task_completed(self, task: str, result: str):
        """Record a completed task."""
        self.memory["tasks_completed"].append({
            "task": task,
            "result": result,
            "completed_at": datetime.now().isoformat()
        })
        self.save()
    
    def add_feedback(self, feedback: str):
        """Record feedback received."""
        self.memory["feedback_history"].append({
            "feedback": feedback,
            "received_at": datetime.now().isoformat()
        })
        self.save()
    
    def get_context(self) -> str:
        """Get agent context for prompt injection."""
        recent_tasks = self.memory["tasks_completed"][-3:] if self.memory["tasks_completed"] else []
        recent_feedback = self.memory["feedback_history"][-2:] if self.memory["feedback_history"] else []
        
        context = f"Agent {self.agent_name} context:\n"
        if recent_tasks:
            context += "Recent work:\n"
            for task in recent_tasks:
                context += f"- {task['task']}: {task['result']}\n"
        
        if recent_feedback:
            context += "Recent feedback:\n"
            for fb in recent_feedback:
                context += f"- {fb['feedback']}\n"
        
        return context
