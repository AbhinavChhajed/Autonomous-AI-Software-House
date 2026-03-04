"""PM/Product Manager Agent - Plans tasks and manages priorities."""

import json
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from tools.memory import CompanyMemory, AgentMemory


class PMAgentState(BaseModel):
    """State for PM agent decisions."""
    backlog: List[str] = []
    daily_goal: str = ""
    assigned_tasks: List[Dict[str, Any]] = []
    priorities: Dict[str, int] = {}


class PMAgent:
    """Product Manager Agent responsible for planning and task assignment."""
    
    def __init__(self, model_name: str = "claude-3.5-sonnet", company_memory: Optional[CompanyMemory] = None):
        self.name = "pm_agent"
        self.model_name = model_name
        self.company_memory = company_memory or CompanyMemory()
        self.agent_memory = AgentMemory("pm_agent")
        self.state = PMAgentState()
    
    def load_backlog(self, backlog_path: str = "backlog.md") -> List[str]:
        """Load project backlog from markdown file."""
        try:
            with open(backlog_path, 'r') as f:
                content = f.read()
            
            # Parse markdown backlog
            items = []
            for line in content.split('\n'):
                if line.strip().startswith('- ') or line.strip().startswith('* '):
                    items.append(line.strip()[2:])
            
            self.state.backlog = items
            return items
        except FileNotFoundError:
            print(f"❌ Backlog file not found: {backlog_path}")
            return []
    
    def review_backlog(self) -> str:
        """Review backlog and create summary."""
        if not self.state.backlog:
            self.load_backlog()
        
        backlog_summary = f"""
        📋 **Backlog Review**
        
        Total items: {len(self.state.backlog)}
        
        Top priorities:
        """
        
        # Simulate priority sorting (in real scenario, use AI)
        for i, item in enumerate(self.state.backlog[:5]):
            backlog_summary += f"\n        {i+1}. {item}"
        
        return backlog_summary
    
    def plan_daily_goals(self) -> Dict[str, Any]:
        """
        Analyze backlog and select top priority for the day.
        In a real implementation, this would use an LLM for reasoning.
        """
        backlog_review = self.review_backlog()
        
        # Simulate PM reasoning for goal selection
        if self.state.backlog:
            daily_goal = self.state.backlog[0]  # Simplified: pick first item
        else:
            daily_goal = "Code review and documentation update"
        
        daily_plan = {
            "goal": daily_goal,
            "description": f"Completing: {daily_goal}",
            "estimated_tokens": 15000,
            "success_criteria": [
                "Code is implemented",
                "Tests pass",
                "Code is reviewed",
                "Changes are merged"
            ]
        }
        
        self.state.daily_goal = daily_goal
        self.agent_memory.add_task_completed("Plan daily goals", daily_goal)
        
        return daily_plan
    
    def assign_tasks(self) -> List[Dict[str, Any]]:
        """
        Assign tasks to different agents based on daily goal.
        Returns list of task assignments.
        """
        tasks = []
        
        # Task for developer
        tasks.append({
            "agent": "developer",
            "task_id": "dev_001",
            "description": f"Implement: {self.state.daily_goal}",
            "priority": "high",
            "estimated_work": "medium",
            "acceptance_criteria": [
                "Feature is fully implemented",
                "Code follows project conventions",
                "No console errors"
            ]
        })
        
        # Task for QA
        tasks.append({
            "agent": "qa",
            "task_id": "qa_001",
            "description": f"Test: {self.state.daily_goal}",
            "priority": "high",
            "test_cases": [
                "Happy path functionality",
                "Edge cases",
                "Error handling"
            ]
        })
        
        # Task for reviewer
        tasks.append({
            "agent": "reviewer",
            "task_id": "review_001",
            "description": f"Review code for: {self.state.daily_goal}",
            "priority": "high",
            "review_focus": [
                "Code quality",
                "Architecture compliance",
                "Performance implications"
            ]
        })
        
        self.state.assigned_tasks = tasks
        self.company_memory.add_agent_decision(
            "pm_agent",
            "assign_tasks",
            f"Assigned {len(tasks)} tasks",
            f"Daily goal: {self.state.daily_goal}"
        )
        
        return tasks
    
    def handle_qa_feedback(self, qa_results: Dict[str, Any]) -> Dict[str, Any]:
        """Handle QA results and decide next action."""
        if qa_results.get("status") == "failed":
            action = {
                "action": "send_back_to_developer",
                "bugs_found": qa_results.get("bugs", []),
                "priority": "high"
            }
            self.agent_memory.add_feedback(f"QA test failures: {qa_results.get('bugs')}")
        else:
            action = {
                "action": "send_to_reviewer",
                "qa_passed": True,
                "test_coverage": qa_results.get("coverage", 0)
            }
        
        return action
    
    def get_status_report(self) -> str:
        """Generate PM status report."""
        report = f"""
        ## PM Agent Status Report
        
        **Current Daily Goal:** {self.state.daily_goal}
        **Assigned Tasks:** {len(self.state.assigned_tasks)}
        **Backlog Items:** {len(self.state.backlog)}
        
        **Task Assignments:**
        """
        
        for task in self.state.assigned_tasks:
            report += f"\n        - [{task['agent'].upper()}] {task['description']}"
        
        return report
