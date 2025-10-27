"""
Retry Handler for Gemini API calls
Implements exponential backoff
"""

import logging
import asyncio
from typing import Callable, Any
from functools import wraps

logger = logging.getLogger(__name__)


class RetryHandler:
    """
    Handle retries with exponential backoff
    Requirements: 7.8
    """
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
    
    async def retry_with_backoff(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """
        Retry function with exponential backoff
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    delay = self.base_delay * (2 ** attempt)
                    logger.warning(
                        f"Attempt {attempt + 1} failed: {str(e)}. "
                        f"Retrying in {delay}s..."
                    )
                    await asyncio.sleep(delay)
                else:
                    logger.error(
                        f"All {self.max_retries} attempts failed. "
                        f"Last error: {str(e)}"
                    )
        
        raise last_exception


def with_retry(max_retries: int = 3, base_delay: float = 1.0):
    """
    Decorator for automatic retry with exponential backoff
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            handler = RetryHandler(max_retries, base_delay)
            return await handler.retry_with_backoff(func, *args, **kwargs)
        return wrapper
    return decorator
