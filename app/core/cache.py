"""
Caching System for Quiz Engine
Provides in-memory caching for frequently accessed data
"""

from functools import wraps, lru_cache
from typing import Any, Callable, Optional
import time
import hashlib
import json
from datetime import datetime, timedelta

class CacheManager:
    """Simple in-memory cache manager"""
    
    def __init__(self, default_ttl: int = 3600):
        """
        Initialize cache manager
        default_ttl: Time to live in seconds (default 1 hour)
        """
        self.cache = {}
        self.timestamps = {}
        self.default_ttl = default_ttl
    
    def _generate_key(self, *args, **kwargs) -> str:
        """Generate a cache key from arguments"""
        key_data = str(args) + str(sorted(kwargs.items()))
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache if it exists and is not expired"""
        if key not in self.cache:
            return None
        
        # Check if expired
        if self._is_expired(key):
            self.delete(key)
            return None
        
        return self.cache[key]
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set item in cache with optional TTL"""
        self.cache[key] = value
        self.timestamps[key] = time.time()
        self.cache_ttl = ttl or self.default_ttl
    
    def delete(self, key: str) -> None:
        """Delete item from cache"""
        if key in self.cache:
            del self.cache[key]
        if key in self.timestamps:
            del self.timestamps[key]
    
    def clear(self) -> None:
        """Clear all cache"""
        self.cache.clear()
        self.timestamps.clear()
    
    def _is_expired(self, key: str) -> bool:
        """Check if cached item is expired"""
        if key not in self.timestamps:
            return True
        
        age = time.time() - self.timestamps[key]
        return age > self.cache_ttl
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        return {
            'total_items': len(self.cache),
            'expired_items': sum(1 for k in self.cache.keys() if self._is_expired(k)),
            'cache_size': sum(
                len(str(v).encode('utf-8')) 
                for v in self.cache.values()
            ),
            'ttl_seconds': self.default_ttl
        }


class QuizCache:
    """Specialized cache for quiz data"""
    
    def __init__(self):
        self.manager = CacheManager(default_ttl=3600)  # 1 hour TTL
        
        # Specific TTLs for different types
        self.ttl_questions = 1800  # 30 mins for questions
        self.ttl_student = 300    # 5 mins for student data
        self.ttl_chunk = 3600     # 1 hour for chunks
    
    # ===== Questions Cache =====
    def get_quiz_by_difficulty(self, difficulty: str):
        """Get cached questions by difficulty"""
        key = f"quiz_difficulty_{difficulty}"
        return self.manager.get(key)
    
    def set_quiz_by_difficulty(self, difficulty: str, questions: list):
        """Cache questions by difficulty"""
        key = f"quiz_difficulty_{difficulty}"
        self.manager.set(key, questions, self.ttl_questions)
    
    def get_quiz_by_topic(self, topic: str):
        """Get cached questions by topic"""
        key = f"quiz_topic_{topic}"
        return self.manager.get(key)
    
    def set_quiz_by_topic(self, topic: str, questions: list):
        """Cache questions by topic"""
        key = f"quiz_topic_{topic}"
        self.manager.set(key, questions, self.ttl_questions)
    
    # ===== Student Cache =====
    def get_student_info(self, student_id: str):
        """Get cached student info"""
        key = f"student_{student_id}"
        return self.manager.get(key)
    
    def set_student_info(self, student_id: str, student_data: dict):
        """Cache student info"""
        key = f"student_{student_id}"
        self.manager.set(key, student_data, self.ttl_student)
    
    def invalidate_student(self, student_id: str):
        """Invalidate student cache (when updated)"""
        key = f"student_{student_id}"
        self.manager.delete(key)
    
    # ===== Analytics Cache =====
    def get_analytics(self, cache_type: str):
        """Get cached analytics"""
        key = f"analytics_{cache_type}"
        return self.manager.get(key)
    
    def set_analytics(self, cache_type: str, data: dict, ttl: int = 600):
        """Cache analytics (10 min default)"""
        key = f"analytics_{cache_type}"
        self.manager.set(key, data, ttl)
    
    def invalidate_analytics(self, cache_type: Optional[str] = None):
        """Invalidate analytics cache"""
        if cache_type:
            key = f"analytics_{cache_type}"
            self.manager.delete(key)
        else:
            # Clear all analytics caches
            keys_to_delete = [k for k in self.manager.cache.keys() if k.startswith("analytics_")]
            for key in keys_to_delete:
                self.manager.delete(key)
    
    # ===== Question Cache =====
    def get_question_quality(self, question_id: str):
        """Get cached question quality"""
        key = f"question_quality_{question_id}"
        return self.manager.get(key)
    
    def set_question_quality(self, question_id: str, quality_score: int):
        """Cache question quality"""
        key = f"question_quality_{question_id}"
        self.manager.set(key, quality_score, self.ttl_questions)
    
    # ===== Utility =====
    def clear_all(self):
        """Clear entire cache"""
        self.manager.clear()
    
    def get_stats(self) -> dict:
        """Get cache statistics"""
        stats = self.manager.get_stats()
        stats['cache_type'] = 'QuizCache'
        return stats


# Global cache instance
quiz_cache = QuizCache()


# ===== Decorator for caching functions =====
def cache_result(ttl: int = 3600, cache_key: Optional[str] = None):
    """
    Decorator to cache function results
    
    Usage:
        @cache_result(ttl=1800)
        def get_expensive_data(param1, param2):
            return data
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            if cache_key:
                key = cache_key
            else:
                key = f"{func.__name__}_{str(args)}_{str(kwargs)}"
            
            # Check cache
            cached = quiz_cache.manager.get(key)
            if cached is not None:
                return cached
            
            # Call function and cache result
            result = func(*args, **kwargs)
            quiz_cache.manager.set(key, result, ttl)
            return result
        
        return wrapper
    return decorator


def invalidate_cache_on_write(cache_patterns: list):
    """
    Decorator to invalidate cache patterns after write operation
    
    Usage:
        @invalidate_cache_on_write(['quiz_*', 'analytics_*'])
        def create_question(...):
            # code here
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            
            # Invalidate matching cache patterns
            for pattern in cache_patterns:
                if '*' in pattern:
                    prefix = pattern.replace('*', '')
                    keys_to_delete = [
                        k for k in quiz_cache.manager.cache.keys() 
                        if k.startswith(prefix)
                    ]
                    for key in keys_to_delete:
                        quiz_cache.manager.delete(key)
                else:
                    quiz_cache.manager.delete(pattern)
            
            return result
        
        return wrapper
    return decorator
