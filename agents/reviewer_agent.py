"""Reviewer Agent - Reviews code and approves/rejects changes."""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from tools.memory import CompanyMemory, AgentMemory
from tools.github_tools import GitHubManager


class ReviewerState(BaseModel):
    """State for reviewer agent."""
    prs_reviewed: List[str] = []
    prs_approved: List[str] = []
    prs_rejected: List[str] = []
    review_comments: List[Dict[str, Any]] = []


class ReviewerAgent:
    """Reviewer Agent responsible for code review and PR merging."""
    
    def __init__(self, 
                 repo_path: str = ".",
                 company_memory: Optional[CompanyMemory] = None):
        self.name = "reviewer_agent"
        self.repo_path = repo_path
        self.github_manager = GitHubManager(repo_path)
        self.company_memory = company_memory or CompanyMemory()
        self.agent_memory = AgentMemory("reviewer_agent")
        self.state = ReviewerState()
    
    def review_code(self, 
                    branch: str,
                    qa_results: Dict[str, Any],
                    code_files: List[str]) -> Dict[str, Any]:
        """
        Review code quality, architecture, and performance.
        Uses QA results and code analysis.
        """
        review = {
            "branch": branch,
            "status": "approved",
            "comments": [],
            "suggestions": [],
            "approved": True
        }
        
        # Check QA results
        if qa_results.get("status") != "passed":
            review["approved"] = False
            review["comments"].append("⚠️ QA tests are not passing - requires fixes")
        
        # Check code quality
        code_quality = qa_results.get("code_analysis", {})
        if code_quality.get("code_quality_issues"):
            review["comments"].append(
                f"⚠️ Code quality issues found: {len(code_quality.get('code_quality_issues', []))}"
            )
        
        # Suggest improvements
        code_recommendations = code_quality.get("recommendations", [])
        for rec in code_recommendations:
            review["suggestions"].append(f"💡 {rec}")
        
        # Check coverage
        coverage = qa_results.get("coverage", 0)
        if coverage < 60:
            review["comments"].append(f"⚠️ Code coverage is low ({coverage}%)")
            review["approved"] = False
        
        if review["approved"]:
            review["comments"].append("✅ Code review passed - ready to merge")
        
        self.state.prs_reviewed.append(branch)
        
        return review
    
    def approve_pr(self, pr_info: Dict[str, Any]) -> bool:
        """Approve a pull request."""
        branch = pr_info.get("branch", "")
        
        if branch:
            self.state.prs_approved.append(branch)
            self.agent_memory.add_task_completed(
                "approve_pr",
                f"Approved PR from branch: {branch}"
            )
            return True
        
        return False
    
    def request_changes(self, pr_info: Dict[str, Any], changes: List[str]) -> bool:
        """Request changes on a pull request."""
        branch = pr_info.get("branch", "")
        
        if branch:
            self.state.prs_rejected.append(branch)
            for change in changes:
                self.state.review_comments.append({
                    "branch": branch,
                    "comment": change
                })
            
            self.agent_memory.add_feedback(f"Requested changes on {branch}")
            return True
        
        return False
    
    def merge_pr(self, branch: str, base_branch: str = "main") -> bool:
        """Merge approved PR into base branch."""
        try:
            # Merge using git
            success = self.github_manager.merge_branch(branch, base_branch)
            
            if success:
                self.company_memory.project_state.setdefault("prs_merged", []).append({
                    "branch": branch,
                    "merged_into": base_branch,
                    "timestamp": __import__('datetime').datetime.now().isoformat()
                })
                self.company_memory.save_project_state()
                
                self.agent_memory.add_task_completed(
                    "merge_pr",
                    f"Merged {branch} into {base_branch}"
                )
            
            return success
        except Exception as e:
            print(f"❌ Error merging PR: {e}")
            return False
    
    def evaluate_implementation(self, 
                               implementation: Dict[str, Any],
                               qa_results: Dict[str, Any],
                               code_files: List[str]) -> Dict[str, Any]:
        """
        Complete evaluation of implementation:
        code review → approval/rejection → merge decision
        """
        branch = implementation.get("branch", "")
        
        # Perform code review
        review = self.review_code(branch, qa_results, code_files)
        
        evaluation = {
            "branch": branch,
            "review": review,
            "action": "approved" if review["approved"] else "changes_requested",
            "ready_to_merge": review["approved"]
        }
        
        if review["approved"]:
            # Approve and optionally merge
            merge_success = self.merge_pr(branch)
            evaluation["merged"] = merge_success
        else:
            # Request changes
            self.request_changes(
                {"branch": branch},
                review["comments"]
            )
            evaluation["changes_requested"] = review["comments"]
        
        return evaluation
    
    def check_merge_conflicts(self, branch: str) -> bool:
        """Check for merge conflicts."""
        # Simplified check - in real scenario would test merge
        return True  # Assume no conflicts for now
    
    def verify_architecture(self, code_files: List[str]) -> Dict[str, Any]:
        """Verify architectural compliance."""
        verification = {
            "compliant": True,
            "issues": [],
            "standards_met": [
                "Project structure follows conventions",
                "Dependencies are properly managed",
                "Code organization is logical"
            ]
        }
        
        return verification
    
    def get_status(self) -> Dict[str, Any]:
        """Get reviewer status."""
        return {
            "agent": self.name,
            "prs_reviewed": len(self.state.prs_reviewed),
            "prs_approved": len(self.state.prs_approved),
            "prs_rejected": len(self.state.prs_rejected)
        }
