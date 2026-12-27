"""Provide shared HTTP request handling for external integrations."""

import asyncio

import httpx


# Configure retry behavior.
MAX_ATTEMPTS = 3
REQUEST_TIMEOUT = 10
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}


async def request_with_retries(
    client: httpx.AsyncClient,
    url: str,
    headers: dict[str, str] | None = None
) -> httpx.Response:
    """Retry temporary HTTP failures using exponential backoff."""

    for attempt in range(MAX_ATTEMPTS):

        try:
            response = await client.get(
                url,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
                follow_redirects=False
            )

            # Return successful and non-retryable responses.
            if response.status_code not in RETRYABLE_STATUS_CODES:
                return response

            # Respect provider instructions to delay requests.
            if "Retry-After" in response.headers:
                return response

            # Return the final response after exhausting retries.
            if attempt == MAX_ATTEMPTS - 1:
                return response

        except (httpx.TimeoutException, httpx.ConnectError):

            # Propagate the original exception after the final attempt.
            if attempt == MAX_ATTEMPTS - 1:
                raise

        # Increase waiting time between attempts.
        await asyncio.sleep(2 ** attempt)

    raise RuntimeError("Maximum retrieval attempts exceeded.")