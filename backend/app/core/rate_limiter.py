import time
import threading
from collections import defaultdict, deque
from typing import Optional
from fastapi import Request, HTTPException, status
from app.core.config import settings


class InProcessRateLimiter:
    """
    Lightweight, thread-safe, in-process sliding window rate limiter.
    Enforces request limits per client IP or authenticated entity.
    Suitable for single-instance deployments; for multi-instance distributed
    environments, this component should be backed by Redis or an API gateway.
    """

    def __init__(self, limit: int, window_seconds: int = 60, name: str = "default"):
        self.limit = limit
        self.window_seconds = window_seconds
        self.name = name
        self._history = defaultdict(deque)
        self._lock = threading.Lock()
        self._last_cleanup = time.time()

    def _get_client_key(self, request: Request) -> str:
        """
        Extract client identifier from request.
        Uses X-Forwarded-For if available, otherwise client host IP.
        """
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            # First IP in comma-separated chain is the client IP
            client_ip = forwarded.split(",")[0].strip()
        elif request.client and request.client.host:
            client_ip = request.client.host
        else:
            client_ip = "127.0.0.1"

        return f"{self.name}:{client_ip}"

    def _cleanup_stale_entries(self, current_time: float):
        """
        Periodically prune keys that haven't been active in the past window.
        Prevents unbounded in-memory growth.
        """
        if current_time - self._last_cleanup < 30.0:
            return

        self._last_cleanup = current_time
        stale_keys = []
        for key, timestamps in self._history.items():
            while timestamps and (current_time - timestamps[0]) > self.window_seconds:
                timestamps.popleft()
            if not timestamps:
                stale_keys.append(key)

        for key in stale_keys:
            del self._history[key]

    def check_rate_limit(self, request: Request, custom_limit: Optional[int] = None):
        """
        Evaluate rate limit for the incoming request.
        Raises HTTP 429 if request exceeds allowed threshold.
        """
        if not getattr(settings, "RATE_LIMIT_ENABLED", True):
            return

        effective_limit = custom_limit if custom_limit is not None else self.limit
        client_key = self._get_client_key(request)
        now = time.time()
        window_start = now - self.window_seconds

        with self._lock:
            self._cleanup_stale_entries(now)
            timestamps = self._history[client_key]

            # Remove timestamps outside the current sliding window
            while timestamps and timestamps[0] <= window_start:
                timestamps.popleft()

            if len(timestamps) >= effective_limit:
                oldest_in_window = timestamps[0]
                retry_after = max(1, int(oldest_in_window + self.window_seconds - now))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded for {self.name}. Maximum {effective_limit} requests per {self.window_seconds}s. Please retry in {retry_after} seconds.",
                    headers={
                        "Retry-After": str(retry_after),
                        "X-RateLimit-Limit": str(effective_limit),
                        "X-RateLimit-Remaining": "0",
                        "X-RateLimit-Reset": str(int(now + retry_after)),
                    },
                )

            # Record current request
            timestamps.append(now)

    def reset(self):
        """Clear all stored rate limit history (primarily for tests)."""
        with self._lock:
            self._history.clear()


# Pre-configured rate limiter instances for critical routes
login_limiter = InProcessRateLimiter(
    limit=settings.RATE_LIMIT_LOGIN_PER_MINUTE,
    window_seconds=60,
    name="auth_login",
)

register_limiter = InProcessRateLimiter(
    limit=settings.RATE_LIMIT_REGISTER_PER_MINUTE,
    window_seconds=60,
    name="auth_register",
)

upload_limiter = InProcessRateLimiter(
    limit=settings.RATE_LIMIT_UPLOAD_PER_MINUTE,
    window_seconds=60,
    name="file_upload",
)

ai_limiter = InProcessRateLimiter(
    limit=settings.RATE_LIMIT_AI_PER_MINUTE,
    window_seconds=60,
    name="ai_analysis",
)


# FastAPI dependencies
async def rate_limit_login(request: Request):
    login_limiter.check_rate_limit(request)


async def rate_limit_register(request: Request):
    register_limiter.check_rate_limit(request)


async def rate_limit_upload(request: Request):
    upload_limiter.check_rate_limit(request)


async def rate_limit_ai(request: Request):
    ai_limiter.check_rate_limit(request)


def reset_all_rate_limits():
    """Helper to reset all rate limiters in test fixtures."""
    login_limiter.reset()
    register_limiter.reset()
    upload_limiter.reset()
    ai_limiter.reset()
