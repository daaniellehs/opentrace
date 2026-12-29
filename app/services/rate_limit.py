"""Limit publication requests per client IP address."""

import os
from collections import deque
from ipaddress import ip_address
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request


# Configure request limits per minute.
WINDOW = 60
MAX_SEARCHES = 10
MAX_REFRESHES = 3


# Store recent request timestamps temporarily.
requests: dict[tuple[str, str], deque[float]] = {}
lock = Lock()


def get_client_ip(request: Request) -> str:
    """Identify the client address behind Railway's proxy."""

    if os.getenv("RAILWAY_ENVIRONMENT_ID"):
        address = request.headers.get("X-Real-IP")

        if address:
            try:
                return str(ip_address(address))
            except ValueError:
                pass

    if request.client:
        return request.client.host

    return "unknown"


def check_rate_limit(request: Request, refresh: bool) -> None:
    """Enforce search and refresh limits over a rolling minute."""

    client = get_client_ip(request)

    # Count refreshes toward both request limits.
    limits = [("search", MAX_SEARCHES)]

    if refresh:
        limits.append(("refresh", MAX_REFRESHES))

    with lock:
        now = monotonic()

        # Remove expired client records.
        expired = [
            key for key, timestamps in requests.items()
            if now - timestamps[-1] >= WINDOW
        ]

        for key in expired:
            del requests[key]

        # Check each applicable request limit.
        for category, maximum in limits:
            key = (client, category)
            timestamps = requests.get(key)

            if not timestamps:
                continue

            # Remove individual requests outside the time window.
            while timestamps and now - timestamps[0] >= WINDOW:
                timestamps.popleft()

            if len(timestamps) >= maximum:
                retry_after = ceil(WINDOW - (now - timestamps[0]))

                raise HTTPException(
                    status_code=429,
                    detail=(
                        "Too many requests. "
                        f"Please try again in {retry_after} seconds."
                    ),
                    headers={"Retry-After": str(retry_after)}
                )

        # Record accepted requests.
        for category, _ in limits:
            key = (client, category)
            requests.setdefault(key, deque()).append(now)