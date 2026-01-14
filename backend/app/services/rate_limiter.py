"""Rate limiting service using Redis."""
import redis
from datetime import datetime, timedelta
from typing import Optional, Tuple
from fastapi import HTTPException, status

from app.config import settings


class RateLimiter:
    """Rate limiter using Redis for tracking request limits."""

    def __init__(self):
        """Initialize Redis connection for rate limiting."""
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            decode_responses=True
        )
        self.enabled = settings.RATE_LIMIT_ENABLED
        self.limit_per_minute = settings.RATE_LIMIT_PER_MINUTE
        self.limit_per_hour = settings.RATE_LIMIT_PER_HOUR
        self.limit_per_day = settings.RATE_LIMIT_PER_DAY

    def _get_key(self, identifier: str, window: str) -> str:
        """
        Generate Redis key for rate limiting.

        Args:
            identifier: User ID or IP address
            window: Time window (minute, hour, day)

        Returns:
            Redis key string
        """
        now = datetime.utcnow()

        if window == "minute":
            timestamp = now.strftime("%Y-%m-%d-%H-%M")
        elif window == "hour":
            timestamp = now.strftime("%Y-%m-%d-%H")
        elif window == "day":
            timestamp = now.strftime("%Y-%m-%d")
        else:
            raise ValueError(f"Invalid window: {window}")

        return f"rate_limit:{identifier}:{window}:{timestamp}"

    def _get_ttl(self, window: str) -> int:
        """
        Get TTL (in seconds) for a time window.

        Args:
            window: Time window (minute, hour, day)

        Returns:
            TTL in seconds
        """
        if window == "minute":
            return 60
        elif window == "hour":
            return 3600
        elif window == "day":
            return 86400
        else:
            raise ValueError(f"Invalid window: {window}")

    def increment(self, identifier: str, window: str) -> int:
        """
        Increment the counter for a given identifier and window.

        Args:
            identifier: User ID or IP address
            window: Time window (minute, hour, day)

        Returns:
            Current count after increment
        """
        key = self._get_key(identifier, window)
        ttl = self._get_ttl(window)

        # Increment the counter
        count = self.redis_client.incr(key)

        # Set expiry on first increment
        if count == 1:
            self.redis_client.expire(key, ttl)

        return count

    def get_count(self, identifier: str, window: str) -> int:
        """
        Get current count for a given identifier and window.

        Args:
            identifier: User ID or IP address
            window: Time window (minute, hour, day)

        Returns:
            Current count
        """
        key = self._get_key(identifier, window)
        count = self.redis_client.get(key)
        return int(count) if count else 0

    def check_rate_limit(
        self,
        identifier: str,
        increment: bool = True
    ) -> Tuple[bool, dict]:
        """
        Check if the identifier has exceeded rate limits.

        Args:
            identifier: User ID or IP address
            increment: Whether to increment counters

        Returns:
            Tuple of (is_allowed, rate_limit_info)
                is_allowed: True if within limits, False otherwise
                rate_limit_info: Dict with current counts and limits
        """
        if not self.enabled:
            return True, {}

        # Get current counts
        minute_count = self.get_count(identifier, "minute")
        hour_count = self.get_count(identifier, "hour")
        day_count = self.get_count(identifier, "day")

        # Check limits
        is_allowed = (
            minute_count < self.limit_per_minute and
            hour_count < self.limit_per_hour and
            day_count < self.limit_per_day
        )

        # Increment if allowed and requested
        if is_allowed and increment:
            minute_count = self.increment(identifier, "minute")
            hour_count = self.increment(identifier, "hour")
            day_count = self.increment(identifier, "day")

        # Calculate remaining
        rate_limit_info = {
            "limit_per_minute": self.limit_per_minute,
            "limit_per_hour": self.limit_per_hour,
            "limit_per_day": self.limit_per_day,
            "used_minute": minute_count,
            "used_hour": hour_count,
            "used_day": day_count,
            "remaining_minute": max(0, self.limit_per_minute - minute_count),
            "remaining_hour": max(0, self.limit_per_hour - hour_count),
            "remaining_day": max(0, self.limit_per_day - day_count),
        }

        return is_allowed, rate_limit_info

    def check_and_enforce(self, identifier: str) -> dict:
        """
        Check rate limit and raise HTTPException if exceeded.

        Args:
            identifier: User ID or IP address

        Returns:
            Rate limit info dict

        Raises:
            HTTPException: If rate limit exceeded (429)
        """
        is_allowed, rate_limit_info = self.check_rate_limit(identifier, increment=True)

        if not is_allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later.",
                headers={
                    "X-RateLimit-Limit-Minute": str(self.limit_per_minute),
                    "X-RateLimit-Limit-Hour": str(self.limit_per_hour),
                    "X-RateLimit-Limit-Day": str(self.limit_per_day),
                    "X-RateLimit-Remaining-Minute": str(rate_limit_info["remaining_minute"]),
                    "X-RateLimit-Remaining-Hour": str(rate_limit_info["remaining_hour"]),
                    "X-RateLimit-Remaining-Day": str(rate_limit_info["remaining_day"]),
                    "Retry-After": "60"  # Retry after 1 minute
                }
            )

        return rate_limit_info

    def reset_limits(self, identifier: str) -> None:
        """
        Reset all rate limits for an identifier.
        Useful for testing or admin operations.

        Args:
            identifier: User ID or IP address
        """
        now = datetime.utcnow()

        # Delete minute key
        minute_key = self._get_key(identifier, "minute")
        self.redis_client.delete(minute_key)

        # Delete hour key
        hour_key = self._get_key(identifier, "hour")
        self.redis_client.delete(hour_key)

        # Delete day key
        day_key = self._get_key(identifier, "day")
        self.redis_client.delete(day_key)


# Global instance
rate_limiter = RateLimiter()
