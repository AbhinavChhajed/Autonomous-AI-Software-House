"""Token tracking and quota management for the AI company."""

import json
import os
from datetime import datetime
from typing import Optional, Dict, Any
from functools import wraps


class TokenTracker:
    """Tracks token usage across all LLM calls and enforces daily quota limits."""
    
    def __init__(self, daily_limit: int = 100000, memory_path: str = ".memory/token_usage.json"):
        self.daily_limit = daily_limit
        self.memory_path = memory_path
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.tokens_used_today = 0
        self.model_usage = {}
        self.load_from_disk()
    
    def load_from_disk(self):
        """Load token usage from disk if it's the same day."""
        if os.path.exists(self.memory_path):
            try:
                with open(self.memory_path, 'r') as f:
                    data = json.load(f)
                    if data.get("date") == self.current_date:
                        self.tokens_used_today = data.get("tokens_used", 0)
                        self.model_usage = data.get("model_usage", {})
                    else:
                        # New day - reset
                        self.tokens_used_today = 0
                        self.model_usage = {}
            except Exception as e:
                print(f"Error loading token usage: {e}")
    
    def save_to_disk(self):
        """Save token usage to disk."""
        os.makedirs(os.path.dirname(self.memory_path) or ".", exist_ok=True)
        data = {
            "date": self.current_date,
            "tokens_used": self.tokens_used_today,
            "model_usage": self.model_usage,
            "quota_remaining": self.remaining_quota()
        }
        with open(self.memory_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def add_tokens(self, tokens: int, model: str = "unknown", agent: str = "unknown"):
        """Add tokens to the daily count."""
        if self.is_quota_exceeded():
            print(f"❌ Daily token quota ({self.daily_limit}) reached! Cannot add {tokens} tokens.")
            return False
        
        self.tokens_used_today += tokens
        
        # Track by model
        if model not in self.model_usage:
            self.model_usage[model] = {"tokens": 0, "calls": 0}
        self.model_usage[model]["tokens"] += tokens
        self.model_usage[model]["calls"] += 1
        
        self.save_to_disk()
        
        print(f"📊 [{agent}] {model}: +{tokens} tokens | Total: {self.tokens_used_today}/{self.daily_limit}")
        
        return True
    
    def is_quota_exceeded(self) -> bool:
        """Check if daily quota is exceeded."""
        return self.tokens_used_today >= self.daily_limit
    
    def remaining_quota(self) -> int:
        """Get remaining token quota for today."""
        remaining = max(0, self.daily_limit - self.tokens_used_today)
        return remaining
    
    def get_status(self) -> Dict[str, Any]:
        """Get current token usage status."""
        return {
            "date": self.current_date,
            "used": self.tokens_used_today,
            "limit": self.daily_limit,
            "remaining": self.remaining_quota(),
            "percentage_used": (self.tokens_used_today / self.daily_limit * 100) if self.daily_limit > 0 else 0,
            "models": self.model_usage
        }
    
    def print_status(self):
        """Print token usage status."""
        status = self.get_status()
        print(f"\n📈 Token Usage Report ({status['date']}):")
        print(f"   Used: {status['used']}/{status['limit']} ({status['percentage_used']:.1f}%)")
        print(f"   Remaining: {status['remaining']}")
        if status['models']:
            print("   By Model:")
            for model, data in status['models'].items():
                print(f"     - {model}: {data['tokens']} tokens ({data['calls']} calls)")
        print()


def token_counted(model: str = "unknown", agent: str = "unknown"):
    """Decorator to automatically track tokens from LLM responses."""
    def decorator(func):
        @wraps(func)
        def wrapper(tracker: TokenTracker, *args, **kwargs):
            result = func(tracker, *args, **kwargs)
            
            # Extract token count from result based on model type
            tokens = 0
            if isinstance(result, dict):
                if "usage" in result:
                    # OpenAI format
                    tokens = result["usage"].get("total_tokens", 0)
                elif "token_usage" in result:
                    tokens = result["token_usage"]
            
            if tokens > 0:
                tracker.add_tokens(tokens, model=model, agent=agent)
            
            return result
        return wrapper
    return decorator
