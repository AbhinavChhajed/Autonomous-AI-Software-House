"""LangGraph workflow for AI company orchestration."""

from typing import Dict, Any, Optional, TypedDict, Literal
from agents.pm_agent import PMAgent
from agents.developer_agent import DeveloperAgent
from agents.qa_agent import QAAgent
from agents.reviewer_agent import ReviewerAgent
from agents.secretary_agent import SecretaryAgent
from tools.memory import CompanyMemory
from tools.token_tracker import TokenTracker


class CompanyState(TypedDict):
    """State machine state for the entire company workflow."""
    phase: Literal["standup", "planning", "development", "testing", "review", "reporting", "shutdown"]
    pm_status: Dict[str, Any]
    dev_status: Dict[str, Any]
    qa_status: Dict[str, Any]
    reviewer_status: Dict[str, Any]
    daily_plan: Dict[str, Any]
    implementation: Dict[str, Any]
    qa_results: Dict[str, Any]
    review_evaluation: Dict[str, Any]
    token_usage: Dict[str, Any]
    should_continue: bool


class AICompanyWorkflow:
    """Orchestrates the AI company workflow using state machine pattern."""
    
    def __init__(self, repo_path: str = ".", token_limit: int = 100000):
        self.repo_path = repo_path
        self.token_limit = token_limit
        self.token_tracker = TokenTracker(daily_limit=token_limit)
        self.company_memory = CompanyMemory()
        
        # Initialize agents
        self.pm_agent = PMAgent(company_memory=self.company_memory)
        self.developer_agent = DeveloperAgent(
            repo_path=repo_path,
            company_memory=self.company_memory
        )
        self.qa_agent = QAAgent(
            repo_path=repo_path,
            company_memory=self.company_memory
        )
        self.reviewer_agent = ReviewerAgent(
            repo_path=repo_path,
            company_memory=self.company_memory
        )
        self.secretary_agent = SecretaryAgent(
            repo_path=repo_path,
            company_memory=self.company_memory
        )
        
        self.state: CompanyState = self._initialize_state()
    
    def _initialize_state(self) -> CompanyState:
        """Initialize workflow state."""
        return {
            "phase": "standup",
            "pm_status": {},
            "dev_status": {},
            "qa_status": {},
            "reviewer_status": {},
            "daily_plan": {},
            "implementation": {},
            "qa_results": {},
            "review_evaluation": {},
            "token_usage": {},
            "should_continue": True
        }
    
    def standup(self) -> bool:
        """Phase 1: Standup - PM reviews state and backlog."""
        print("\\n🌅 STANDUP PHASE\\n")
        
        if self.token_tracker.is_quota_exceeded():
            print("⚠️ Token quota exceeded - stopping workflow")
            return False
        
        try:
            # PM reviews backlog
            backlog = self.pm_agent.load_backlog()
            print(f"📋 Loaded backlog with {len(backlog)} items")
            
            self.state["pm_status"] = {
                "backlog_items": len(backlog),
                "ready_for_planning": True
            }
            
            self.token_tracker.add_tokens(500, model="pm_agent", agent="pm")
            return True
        except Exception as e:
            print(f"❌ Standup phase error: {e}")
            return False
    
    def planning(self) -> bool:
        """Phase 2: Planning - PM creates daily plan and assigns tasks."""
        print("\\n📋 PLANNING PHASE\\n")
        
        if self.token_tracker.is_quota_exceeded():
            return False
        
        try:
            # PM creates daily plan
            daily_plan = self.pm_agent.plan_daily_goals()
            print(f"🎯 Daily goal: {daily_plan['goal']}")
            
            # PM assigns tasks
            tasks = self.pm_agent.assign_tasks()
            print(f"📌 Assigned {len(tasks)} tasks to agents")
            
            self.state["daily_plan"] = daily_plan
            self.state["pm_status"] = self.pm_agent.get_status()
            
            # Estimate tokens needed
            estimated_tokens = daily_plan.get("estimated_tokens", 20000)
            self.token_tracker.add_tokens(estimated_tokens, model="pm_agent", agent="pm")
            
            return True
        except Exception as e:
            print(f"❌ Planning phase error: {e}")
            return False
    
    def development(self, tasks: Optional[list] = None) -> bool:
        """Phase 3: Development - Developer implements features."""
        print("\\n💻 DEVELOPMENT PHASE\\n")
        
        if self.token_tracker.is_quota_exceeded():
            return False
        
        try:
            # Get development task
            if tasks is None:
                tasks = self.pm_agent.state.assigned_tasks
            
            dev_task = next((t for t in tasks if t["agent"] == "developer"), None)
            
            if not dev_task:
                print("⚠️ No development task found")
                return False
            
            print(f"🔨 Implementing: {dev_task['description']}")
            
            # Developer implements feature
            implementation = self.developer_agent.implement_feature(dev_task)
            
            if implementation["status"] == "implemented":
                print(f"✅ Implementation complete")
                print(f"   Files created: {len(implementation['files_created'])}")
                
                # Commit implementation
                self.developer_agent.commit_implementation(
                    f"Implement {dev_task['task_id']}: {dev_task['description']}"
                )
                
                self.state["implementation"] = implementation
                self.state["dev_status"] = self.developer_agent.get_status()
                
                # Add token cost
                self.token_tracker.add_tokens(25000, model="developer_agent", agent="dev")
                
                return True
            else:
                print(f"❌ Implementation failed: {implementation.get('error')}")
                return False
        
        except Exception as e:
            print(f"❌ Development phase error: {e}")
            return False
    
    def testing(self, implementation: Optional[Dict] = None) -> bool:
        """Phase 4: QA - Test implementation."""
        print("\\n🧪 TESTING PHASE\\n")
        
        if self.token_tracker.is_quota_exceeded():
            return False
        
        try:
            if implementation is None:
                implementation = self.state.get("implementation", {})
            
            # QA tests implementation
            qa_results = self.qa_agent.test_implementation(implementation)
            
            print(f"📊 Test Results:")
            print(f"   Status: {qa_results['status'].upper()}")
            print(f"   Coverage: {qa_results['coverage']}%")
            
            self.state["qa_results"] = qa_results
            self.state["qa_status"] = self.qa_agent.get_status()
            
            # Add token cost
            self.token_tracker.add_tokens(10000, model="qa_agent", agent="qa")
            
            return qa_results["status"] == "passed"
        
        except Exception as e:
            print(f"❌ Testing phase error: {e}")
            return False
    
    def review(self, implementation: Optional[Dict] = None, qa_results: Optional[Dict] = None) -> bool:
        """Phase 5: Review - Code review and approval."""
        print("\\n👀 REVIEW PHASE\\n")
        
        if self.token_tracker.is_quota_exceeded():
            return False
        
        try:
            if implementation is None:
                implementation = self.state.get("implementation", {})
            if qa_results is None:
                qa_results = self.state.get("qa_results", {})
            
            code_files = implementation.get("files_created", [])
            
            # Reviewer evaluates implementation
            evaluation = self.reviewer_agent.evaluate_implementation(
                implementation,
                qa_results,
                code_files
            )
            
            print(f"📝 Review Status: {evaluation['action'].upper()}")
            if evaluation.get('merged'):
                print("✅ PR approved and merged to main")
            
            self.state["review_evaluation"] = evaluation
            self.state["reviewer_status"] = self.reviewer_agent.get_status()
            
            # Add token cost
            self.token_tracker.add_tokens(8000, model="reviewer_agent", agent="reviewer")
            
            return evaluation.get("ready_to_merge", False)
        
        except Exception as e:
            print(f"❌ Review phase error: {e}")
            return False
    
    def reporting(self) -> bool:
        """Phase 6: Reporting - Secretary generates reports and saves state."""
        print("\\n📊 REPORTING PHASE\\n")
        
        try:
            # Generate status report
            all_agents_status = {
                "pm": self.state["pm_status"],
                "developer": self.state["dev_status"],
                "qa": self.state["qa_status"],
                "reviewer": self.state["reviewer_status"]
            }
            
            project_summary = self.secretary_agent.summarize_project_state(all_agents_status)
            print("📈 Project Summary Generated")
            
            # Create daily report
            token_status = self.token_tracker.get_status()
            self.state["token_usage"] = token_status
            
            daily_report = self.secretary_agent.create_daily_report(
                self.state["pm_status"],
                self.state["dev_status"],
                self.state["qa_status"],
                self.state["reviewer_status"],
                token_status
            )
            
            print("📋 Daily Report Created")
            self.token_tracker.print_status()
            
            # Add token cost
            self.token_tracker.add_tokens(2000, model="secretary_agent", agent="secretary")
            
            return True
        
        except Exception as e:
            print(f"❌ Reporting phase error: {e}")
            return False
    
    def shutdown(self) -> bool:
        """Phase 7: Shutdown - Prepare for resumption next day."""
        print("\\n🛑 SHUTDOWN PHASE\\n")
        
        try:
            # Secretary prepares for shutdown
            shutdown_info = self.secretary_agent.prepare_for_shutdown()
            print(f"✅ {shutdown_info['message']}")
            
            # Save all state
            self.company_memory.save_company_memory()
            self.company_memory.save_project_state()
            self.token_tracker.save_to_disk()
            
            print("✅ State saved to disk")
            print("✅ Ready for next day's run")
            
            return True
        
        except Exception as e:
            print(f"❌ Shutdown phase error: {e}")
            return False
    
    def run(self) -> Dict[str, Any]:
        """Execute the complete workflow for one day."""
        print("\\n" + "="*60)
        print("🤖 AI COMPANY DAILY WORKFLOW")
        print("="*60)
        
        workflow_result = {
            "completed_phases": [],
            "failed_at": None,
            "final_state": {}
        }
        
        # Execute workflow phases
        phases = [
            ("standup", self.standup),
            ("planning", self.planning),
            ("development", self.development),
            ("testing", self.testing),
            ("review", self.review),
            ("reporting", self.reporting),
            ("shutdown", self.shutdown)
        ]
        
        for phase_name, phase_method in phases:
            self.state["phase"] = phase_name
            
            try:
                if self.token_tracker.is_quota_exceeded():
                    print(f"\\n⚠️ Token quota exceeded - stopping at {phase_name} phase")
                    workflow_result["failed_at"] = phase_name
                    break
                
                success = phase_method()
                
                if success:
                    workflow_result["completed_phases"].append(phase_name)
                else:
                    print(f"❌ {phase_name.upper()} phase failed")
                    workflow_result["failed_at"] = phase_name
                    break
            
            except Exception as e:
                print(f"❌ Exception in {phase_name}: {e}")
                workflow_result["failed_at"] = phase_name
                break
        
        workflow_result["final_state"] = self.state
        
        print("\\n" + "="*60)
        print(f"✅ Workflow Complete - Completed {len(workflow_result['completed_phases'])} phases")
        print("="*60 + "\\n")
        
        return workflow_result
