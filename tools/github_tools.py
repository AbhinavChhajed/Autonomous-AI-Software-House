"""GitHub integration tools for the AI company."""

import os
from typing import List, Dict, Any, Optional
from git import Repo
import subprocess
import json


class GitHubManager:
    """Manages GitHub operations: commits, branches, PRs."""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = repo_path
        try:
            self.repo = Repo(repo_path)
        except Exception as e:
            print(f"Error initializing repo: {e}")
            self.repo = None
    
    def create_branch(self, branch_name: str, base_branch: str = "main") -> bool:
        """Create a new branch."""
        try:
            if self.repo is None:
                return False
            
            # Checkout base branch
            self.repo.heads[base_branch].checkout()
            
            # Create new branch
            self.repo.create_head(branch_name)
            self.repo.heads[branch_name].checkout()
            
            print(f"✅ Created branch: {branch_name}")
            return True
        except Exception as e:
            print(f"❌ Error creating branch: {e}")
            return False
    
    def checkout_branch(self, branch_name: str) -> bool:
        """Checkout an existing branch."""
        try:
            if self.repo is None:
                return False
            self.repo.heads[branch_name].checkout()
            print(f"✅ Checked out branch: {branch_name}")
            return True
        except Exception as e:
            print(f"❌ Error checking out branch: {e}")
            return False
    
    def commit(self, message: str, files: Optional[List[str]] = None) -> bool:
        """Commit changes to current branch."""
        try:
            if self.repo is None:
                return False
            
            if files:
                # Add specific files
                self.repo.index.add(files)
            else:
                # Add all changes
                self.repo.index.add(A=True)
            
            self.repo.index.commit(message)
            print(f"✅ Committed: {message}")
            return True
        except Exception as e:
            print(f"❌ Error committing: {e}")
            return False
    
    def push(self, branch_name: str = "main", remote: str = "origin") -> bool:
        """Push changes to remote."""
        try:
            if self.repo is None:
                return False
            
            origin = self.repo.remote(remote)
            origin.push(branch_name)
            print(f"✅ Pushed to {remote}/{branch_name}")
            return True
        except Exception as e:
            print(f"❌ Error pushing: {e}")
            return False
    
    def get_changed_files(self) -> List[str]:
        """Get list of changed files in working directory."""
        try:
            if self.repo is None:
                return []
            
            changed = self.repo.index.diff(None)
            committed = self.repo.index.diff(self.repo.head.commit)
            
            files = set()
            for item in list(changed) + list(committed):
                files.add(item.a_path or item.b_path)
            
            return list(files)
        except Exception as e:
            print(f"Error getting changed files: {e}")
            return []
    
    def get_commit_history(self, branch: str = "main", max_count: int = 10) -> List[Dict]:
        """Get recent commit history."""
        try:
            if self.repo is None:
                return []
            
            commits = []
            for commit in self.repo.iter_commits(branch, max_count=max_count):
                commits.append({
                    "hash": commit.hexsha[:7],
                    "message": commit.message.strip(),
                    "author": commit.author.name,
                    "timestamp": commit.committed_datetime.isoformat()
                })
            
            return commits
        except Exception as e:
            print(f"Error getting commit history: {e}")
            return []
    
    def create_pull_request_locally(self, 
                                   branch_name: str,
                                   title: str,
                                   description: str,
                                   base_branch: str = "main") -> bool:
        """
        Create a pull request locally (to be merged after review).
        Note: Full PR creation requires GitHub API or PyGithub.
        """
        try:
            if self.repo is None:
                return False
            
            # For now, just ensure branch is pushed
            self.push(branch_name)
            
            # Store PR metadata
            pr_metadata = {
                "branch": branch_name,
                "title": title,
                "description": description,
                "base": base_branch,
                "created_at": str(__import__('datetime').datetime.now())
            }
            
            os.makedirs(".memory", exist_ok=True)
            with open(f".memory/pr_{branch_name}.json", 'w') as f:
                json.dump(pr_metadata, f, indent=2)
            
            print(f"✅ Created PR metadata for: {title}")
            return True
        except Exception as e:
            print(f"❌ Error creating PR: {e}")
            return False
    
    def merge_branch(self, branch_name: str, base_branch: str = "main") -> bool:
        """Merge a branch into base branch."""
        try:
            if self.repo is None:
                return False
            
            # Checkout base branch
            self.repo.heads[base_branch].checkout()
            
            # Merge branch
            base = self.repo.heads[base_branch]
            base.commit = self.repo.merge_base(base, self.repo.heads[branch_name])
            self.repo.index.merge_tree(self.repo.heads[branch_name].commit)
            self.repo.index.commit(f"Merge {branch_name} into {base_branch}")
            
            # Delete merged branch
            self.repo.delete_head(branch_name)
            
            print(f"✅ Merged {branch_name} into {base_branch}")
            return True
        except Exception as e:
            print(f"❌ Error merging: {e}")
            return False
    
    def get_branch_status(self) -> Dict[str, Any]:
        """Get status of current branch."""
        try:
            if self.repo is None:
                return {"status": "error"}
            
            return {
                "current_branch": self.repo.active_branch.name,
                "commit_count": len(list(self.repo.iter_commits())),
                "untracked_files": len(self.repo.untracked_files),
                "changes": len(self.repo.index.diff(None))
            }
        except Exception as e:
            print(f"Error getting branch status: {e}")
            return {"status": "error", "error": str(e)}


class GitOperations:
    """Low-level git operations using subprocess."""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = repo_path
    
    def run_command(self, command: str) -> tuple[bool, str]:
        """Run a git command and return success status and output."""
        try:
            result = subprocess.run(
                command,
                shell=True,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)
    
    def add_all(self) -> bool:
        """Stage all changes."""
        success, output = self.run_command("git add .")
        if success:
            print(f"✅ Staged all changes")
        else:
            print(f"❌ Error staging changes: {output}")
        return success
    
    def create_file(self, path: str, content: str) -> bool:
        """Create a file with content."""
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with open(path, 'w') as f:
                f.write(content)
            return True
        except Exception as e:
            print(f"Error creating file: {e}")
            return False
