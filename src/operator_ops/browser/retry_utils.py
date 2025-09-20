"""
Retry utilities for browser automation with exponential backoff and jitter.
"""

import logging
import random
import time
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class RetryConfig:
    """Configuration for retry behavior."""

    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 30.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
        retry_on: tuple | None = None,
    ):
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
        self.retry_on = retry_on or (Exception,)


def calculate_delay(attempt: int, config: RetryConfig) -> float:
    """Calculate delay with exponential backoff and optional jitter."""
    delay = min(config.initial_delay * (config.exponential_base**attempt), config.max_delay)

    if config.jitter:
        # Add random jitter up to 25% of delay
        jitter_amount = delay * 0.25 * random.random()
        delay += jitter_amount

    return delay


def retry_with_backoff(
    func: Callable | None = None, *, config: RetryConfig | None = None
) -> Callable:
    """
    Decorator for retrying functions with exponential backoff.

    Example:
        @retry_with_backoff(config=RetryConfig(max_attempts=5))
        def flaky_browser_action():
            # Browser action that might fail
            pass
    """
    if config is None:
        config = RetryConfig()

    def decorator(f: Callable[..., T]) -> Callable[..., T]:
        @wraps(f)
        def wrapper(*args, **kwargs) -> T:
            last_exception = None

            for attempt in range(config.max_attempts):
                try:
                    return f(*args, **kwargs)
                except config.retry_on as e:
                    last_exception = e

                    if attempt < config.max_attempts - 1:
                        delay = calculate_delay(attempt, config)
                        logger.warning(
                            f"Attempt {attempt + 1}/{config.max_attempts} failed for {f.__name__}: {e}. "
                            f"Retrying in {delay:.2f}s..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"All {config.max_attempts} attempts failed for {f.__name__}: {e}"
                        )

            if last_exception:
                raise last_exception
            raise RuntimeError(f"Unexpected retry failure in {f.__name__}")

        return wrapper

    if func is None:
        return decorator
    return decorator(func)


class RetryableAction:
    """
    Context manager for retryable browser actions with state preservation.

    Example:
        with RetryableAction("click_button", page) as action:
            button = action.page.locator("button#submit")
            button.click()
    """

    def __init__(
        self,
        action_name: str,
        page: Any,
        config: RetryConfig | None = None,
        state_snapshot: Callable | None = None,
        state_restore: Callable | None = None,
    ):
        self.action_name = action_name
        self.page = page
        self.config = config or RetryConfig()
        self.state_snapshot = state_snapshot
        self.state_restore = state_restore
        self.state = None

    def __enter__(self):
        if self.state_snapshot:
            self.state = self.state_snapshot(self.page)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type and isinstance(exc_val, self.config.retry_on):
            logger.warning(f"Action {self.action_name} failed, state will be restored for retry")
            if self.state_restore and self.state:
                self.state_restore(self.page, self.state)
        return False


def retry_browser_action(
    page: Any,
    action: Callable,
    selector: str | None = None,
    config: RetryConfig | None = None,
    **action_kwargs,
) -> Any:
    """
    Retry a browser action with smart error handling.

    Args:
        page: Playwright page object
        action: Action to perform (e.g., page.click, page.fill)
        selector: Optional selector for the action
        config: Retry configuration
        **action_kwargs: Additional arguments for the action

    Returns:
        Result of the action
    """
    config = config or RetryConfig()

    @retry_with_backoff(config=config)
    def _perform_action():
        try:
            if selector:
                return action(selector, **action_kwargs)
            return action(**action_kwargs)
        except Exception as e:
            # Log additional context for debugging
            logger.error(f"Browser action failed: {e}")
            if selector:
                logger.debug(f"Selector: {selector}")
            logger.debug(f"Action kwargs: {action_kwargs}")
            raise

    return _perform_action()
