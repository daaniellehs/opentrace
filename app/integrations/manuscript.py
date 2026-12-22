"""Retrieve publicly accessible PDF manuscripts securely."""

import asyncio
import ipaddress
import socket

import httpx

from app.services.pdf import MAX_PDF_SIZE


# Configure manuscript retrieval limits.
DOWNLOAD_TIMEOUT = 15
MAX_REDIRECTS = 3


class ManuscriptRetrievalError(Exception):
    """The manuscript could not be retrieved."""


class RestrictedURLError(ManuscriptRetrievalError):
    """The requested URL is not eligible for retrieval."""


async def validate_url(url: httpx.URL) -> str:
    """Validate the destination and return a public IP address."""

    # Restrict retrieval to standard HTTPS connections.
    if (
        url.scheme != "https"
        or not url.host
        or url.port not in (None, 443)
        or url.userinfo
    ):
        raise RestrictedURLError("Unsupported manuscript URL.")

    # Resolve the hostname without blocking other requests.
    loop = asyncio.get_running_loop()

    addresses = await loop.getaddrinfo(
        url.host,
        443,
        type=socket.SOCK_STREAM
    )

    if not addresses:
        raise RestrictedURLError("Unable to resolve hostname.")

    # Reject private and otherwise restricted network destinations.
    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global or ip.is_multicast:
            raise RestrictedURLError("Restricted network address.")

    return addresses[0][4][0]


async def download_pdf(url: str) -> bytes:
    """Download a PDF into memory while enforcing access and size limits."""

    try:
        current_url = httpx.URL(url)

        # Limit the total duration of the download.
        async with asyncio.timeout(DOWNLOAD_TIMEOUT):

            for _ in range(MAX_REDIRECTS + 1):
                ip = await validate_url(current_url)

                # Connect to the validated address using the original hostname.
                hostname = current_url.raw_host.decode("ascii")
                destination = current_url.copy_with(host=ip)

                headers = {
                    "Host": hostname,
                    "Accept": "application/pdf",
                    "Accept-Encoding": "identity"
                }

                async with httpx.AsyncClient(
                    follow_redirects=False,
                    trust_env=False
                ) as client:

                    async with client.stream(
                        "GET",
                        destination,
                        headers=headers,
                        extensions={"sni_hostname": hostname}
                    ) as response:

                        # Validate redirect destinations before following them.
                        if response.status_code in {301, 302, 303, 307, 308}:
                            location = response.headers.get("location")

                            if not location:
                                raise ManuscriptRetrievalError(
                                    "Missing redirect destination."
                                )

                            current_url = current_url.join(location)
                            continue

                        response.raise_for_status()

                        # Reject unexpected document formats.
                        content_type = response.headers.get(
                            "content-type", ""
                        ).split(";")[0].strip().lower()

                        if content_type != "application/pdf":
                            raise ManuscriptRetrievalError(
                                "The response is not a PDF."
                            )

                        # Download incrementally and enforce the size limit.
                        content = bytearray()

                        async for chunk in response.aiter_raw():
                            if len(content) + len(chunk) > MAX_PDF_SIZE:
                                raise ManuscriptRetrievalError(
                                    "PDF exceeds the permitted size."
                                )

                            content.extend(chunk)

                        return bytes(content)

        raise ManuscriptRetrievalError("Too many redirects.")

    except (
        httpx.HTTPError,
        httpx.InvalidURL,
        TimeoutError,
        OSError,
        ValueError
    ) as error:
        raise ManuscriptRetrievalError(
            "Unable to download manuscript."
        ) from error