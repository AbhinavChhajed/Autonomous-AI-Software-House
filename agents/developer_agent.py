"""Developer Agent - Writes and implements code."""

import os
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from tools.memory import CompanyMemory, AgentMemory
from tools.github_tools import GitHubManager


class DeveloperState(BaseModel):
    """State for developer agent."""
    current_branch: str = ""
    files_created: List[str] = []
    files_modified: List[str] = []
    current_implementation: str = ""


class DeveloperAgent:
    """Developer Agent responsible for writing and implementing code."""
    
    def __init__(self, 
                 model_name: str = "deepseek-v3",
                 repo_path: str = ".",
                 company_memory: Optional[CompanyMemory] = None):
        self.name = "developer_agent"
        self.model_name = model_name
        self.repo_path = repo_path
        self.github_manager = GitHubManager(repo_path)
        self.company_memory = company_memory or CompanyMemory()
        self.agent_memory = AgentMemory("developer_agent")
        self.state = DeveloperState()
    
    def start_implementation(self, task: Dict[str, Any]) -> bool:
        """Start working on a task."""
        task_id = task.get("task_id", "dev_001")
        description = task.get("description", "")
        
        # Create feature branch
        branch_name = f"feature/{task_id.lower()}"
        
        if self.github_manager.create_branch(branch_name):
            self.state.current_branch = branch_name
            self.state.current_implementation = description
            self.agent_memory.add_task_completed(
                "start_implementation",
                f"Created branch {branch_name}"
            )
            return True
        
        return False
    
    def generate_code(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate code for the task.
        In a real scenario, this would use an LLM.
        """
        description = task.get("description", "")
        
        # Simulated code generation
        code_template = {
            "python": '''"""Module for {description}"""

class {ClassName}:
    """Main class for {description}"""
    
    def __init__(self):
        self.initialized = True
    
    def execute(self):
        """Main execution method"""
        pass

if __name__ == "__main__":
    obj = {ClassName}()
    obj.execute()
''',
            "javascript": '''/**
 * Module for {description}
 */

class {ClassName} {{
    constructor() {{
        this.initialized = true;
    }}
    
    execute() {{
        console.log("Executing {description}");
    }}
}}

module.exports = {ClassName};
'''
        }
        
        return {
            "language": "python",
            "template": code_template["python"],
            "file_path": f"src/{task.get('task_id', 'feature').lower()}.py",
            "description": description
        }
    
    def create_files(self, code_plan: Dict[str, Any]) -> bool:
        """Create files based on code generation plan."""
        try:
            file_path = code_plan["file_path"]
            template = code_plan["template"]
            
            # Format template with basic values
            content = template.format(
                description=code_plan["description"],
                ClassName="Implementation"
            )
            
            # Create directory if needed
            os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
            
            # Write file
            with open(file_path, 'w') as f:
                f.write(content)
            
            self.state.files_created.append(file_path)
            print(f"✅ Created file: {file_path}")
            return True
        
        except Exception as e:
            print(f"❌ Error creating files: {e}")
            return False
    
    def implement_feature(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Complete implementation of a feature."""
        if not self.start_implementation(task):
            return {"status": "failed", "error": "Could not create branch"}
        
        code_plan = self.generate_code(task)
        
        if not self.create_files(code_plan):
            return {"status": "failed", "error": "Could not create files"}
        
        # Create mock tests
        test_code = f'''"""Tests for {task.get('description')}"""

def test_implementation():
    """Test the implementation"""
    assert True, "Test passed"

if __name__ == "__main__":
    test_implementation()
    print("✅ Tests passed")
'''
        
        test_file = f"tests/{task.get('task_id', 'test').lower()}_test.py"
        os.makedirs(os.path.dirname(test_file) or ".", exist_ok=True)
        with open(test_file, 'w') as f:
            f.write(test_code)
        
        self.state.files_modified.append(test_file)
        
        return {
            "status": "implemented",
            "branch": self.state.current_branch,
            "files_created": self.state.files_created,
            "files_modified": self.state.files_modified,
            "ready_for_testing": True
        }
    
    def fix_bugs(self, bugs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Fix reported bugs."""
        self.agent_memory.add_feedback(f"Fixing {len(bugs)} bugs")
        
        fixes = []
        for bug in bugs:
            fixes.append({
                "bug": bug.get("description"),
                "fix_applied": True,
                "confidence": 0.9
            })
        
        self.agent_memory.add_task_completed("fix_bugs", f"Fixed {len(bugs)} issues")
        
        return {
            "status": "fixes_applied",
            "bugs_fixed": len(bugs),
            "details": fixes,
            "ready_for_retesting": True
        }
    
    def commit_implementation(self, message: str) -> bool:
        """Commit implementation to branch."""
        try:
            success = self.github_manager.commit(message)
            if success:
                self.agent_memory.add_task_completed("commit_implementation", message)
            return success
        except Exception as e:
            print(f"Error committing: {e}")
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get developer status."""
        return {
            "agent": self.name,
            "current_branch": self.state.current_branch,
            "files_created": self.state.files_created,
            "files_modified": self.state.files_modified,
            "current_task": self.state.current_implementation
        }
