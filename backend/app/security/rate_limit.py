"""Thread-safe sliding-window rate limiter with per-account and IP isolation."""
import threading
import time
from collections import defaultdict, deque
from typing import Dict, Optional
from fastapi import HTTPException, Request, status


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, bucket_key: str, limit: int, window_seconds: int = 60) -> Dict[str, int]:
        now = time.time()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[bucket_key]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= limit:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded ({limit} requests per {window_seconds}s). Please wait briefly.",
                    headers={"Retry-After": str(window_seconds), "X-RateLimit-Limit": str(limit)},
                )
            q.append(now)
            return {"remaining": max(0, limit - len(q)), "limit": limit, "used": len(q)}

    def reset(self, prefix: Optional[str] = None) -> int:
        with self._lock:
            if not prefix:
                count = len(self._hits)
                self._hits.clear()
                return count
            keys = [k for k in self._hits if k.startswith(prefix)]
            for k in keys:
                del self._hits[k]
            return len(keys)


rate_limiter = SlidingWindowRateLimiter()


def enforce_rate_limit(
    request: Optional[Request],
    scope: str,
    limit: int,
    account_key: Optional[str | int] = None,
    window_seconds: int = 60,
) -> Dict[str, int]:
    client_ip = request.client.host if (request and request.client) else "local"
    acct_part = f":u:{account_key}" if account_key is not None and str(account_key) != "" else ""
    return rate_limiter.check(f"{scope}:{client_ip}{acct_part}", limit=limit, window_seconds=window_seconds)
