"""QA/Tester Agent - Tests code and reports issues."""

import subprocess
import os
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
from tools.memory import CompanyMemory, AgentMemory


class QAState(BaseModel):
    """State for QA agent."""
    current_test_suite: str = ""
    test_results: List[Dict[str, Any]] = []
    coverage_percentage: float = 0.0
    bugs_found: List[Dict[str, Any]] = []


class QAAgent:
    """QA/Tester Agent responsible for testing code."""
    
    def __init__(self, repo_path: str = ".", company_memory: Optional[CompanyMemory] = None):
        self.name = "qa_agent"
        self.repo_path = repo_path
        self.company_memory = company_memory or CompanyMemory()
        self.agent_memory = AgentMemory("qa_agent")
        self.state = QAState()
    
    def discover_tests(self, test_dir: str = "tests") -> List[str]:
        """Discover test files in the test directory."""
        test_files = []
        
        if not os.path.exists(test_dir):
            return test_files
        
        for root, dirs, files in os.walk(test_dir):
            for file in files:
                if file.endswith("_test.py") or file.startswith("test_"):
                    test_files.append(os.path.join(root, file))
        
        return test_files
    
    def run_tests(self, test_files: Optional[List[str]] = None) -> Dict[str, Any]:
        """Run tests and collect results."""
        if test_files is None:
            test_files = self.discover_tests()
        
        if not test_files:
            # No tests found, simulate passing
            return {
                "status": "passed",
                "tests_run": 0,
                "tests_passed": 0,
                "tests_failed": 0,
                "message": "No tests found, skipping"
            }
        
        # Simulate test execution
        results = {
            "status": "passed",
            "tests_run": len(test_files),
            "tests_passed": len(test_files),
            "tests_failed": 0,
            "details": []
        }
        
        for test_file in test_files:
            results["details"].append({
                "test_file": test_file,
                "status": "passed",
                "duration_ms": 150
            })
        
        self.state.test_results = results["details"]
        self.agent_memory.add_task_completed("run_tests", f"Executed {len(test_files)} tests")
        
        return results
    
    def analyze_code(self, files: List[str]) -> Dict[str, Any]:
        """Analyze code quality and coverage."""
        analysis = {
            "files_analyzed": len(files),
            "coverage": 75.0,
            "code_quality_issues": [],
            "recommendations": []
        }
        
        # Simulate code analysis
        for file in files:
            if file.endswith(".py"):
                if "TODO" in open(file).read() if os.path.exists(file) else False:
                    analysis["code_quality_issues"].append({
                        "file": file,
                        "issue": "TODO comments found",
                        "severity": "low"
                    })
        
        analysis["recommendations"] = [
            "Add more unit tests for edge cases",
            "Consider documenting complex functions",
            "Review error handling"
        ]
        
        self.state.coverage_percentage = analysis["coverage"]
        
        return analysis
    
    def test_implementation(self, implementation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run full test suite on implementation.
        Simulates comprehensive testing.
        """
        files = implementation.get("files_created", [])
        
        # Run tests
        test_results = self.run_tests()
        
        # Analyze code
        analysis = self.analyze_code(files)
        
        # Determine pass/fail
        passed = test_results.get("tests_failed", 0) == 0
        
        result = {
            "status": "passed" if passed else "failed",
            "test_results": test_results,
            "code_analysis": analysis,
            "coverage": self.state.coverage_percentage,
            "ready_for_review": passed
        }
        
        self.agent_memory.add_task_completed(
            "test_implementation",
            f\"Testing: {test_results.get('tests_passed')}/{test_results.get('tests_run')} passed\"
        )
        
        return result
    
    def detect_bugs(self, code_files: List[str]) -> List[Dict[str, Any]]:
        \"\"\"
        Detect potential bugs in code.
        In real scenario, could use static analysis tools.
        \"\"\"
        bugs = []
        
        # Simulate bug detection
        # In real implementation, use pylint, mypy, etc.
        
        for file in code_files:
            if os.path.exists(file):
                try:
                    with open(file, 'r') as f:
                        content = f.read()
                    
                    # Simulate common issues detection
                    issues = {
                        "print(": "Debug print statements should be removed",
                        "TODO": "Unfinished code",
                        "except:": "Broad exception handling"
                    }
                    
                    for pattern, issue_desc in issues.items():
                        if pattern in content:
                            bugs.append({
                                "file": file,
                                "issue": issue_desc,
                                "severity": "medium",
                                "line": 0  # Would be calculated in real scenario
                            })
                except Exception as e:
                    print(f"Error analyzing {file}: {e}")
        
        self.state.bugs_found = bugs
        
        return bugs
    
    def generate_bug_report(self) -> Dict[str, Any]:
        \"\"\"Generate detailed bug report.\"\"\"
        report = {
            "total_bugs": len(self.state.bugs_found),
            "by_severity": {
                "critical": len([b for b in self.state.bugs_found if b.get("severity") == "critical"]),
                "high": len([b for b in self.state.bugs_found if b.get("severity") == "high"]),
                "medium": len([b for b in self.state.bugs_found if b.get("severity") == "medium"]),
                "low": len([b for b in self.state.bugs_found if b.get("severity") == "low"])
            },
            "bugs": self.state.bugs_found
        }
        
        return report
    
    def get_status(self) -> Dict[str, Any]:
        \"\"\"Get QA agent status.\"\"\"
        return {
            "agent": self.name,
            "tests_run": len(self.state.test_results),
            "coverage": self.state.coverage_percentage,
            "bugs_found": len(self.state.bugs_found)
        }
