"""Download manuscript XML from OpenAlex without saving it to disk."""

import re

import httpx


MAX_XML_BYTES = 10 * 1024 * 1024


class ManuscriptError(Exception):
    """The manuscript could not be retrieved safely."""


async def fetch_xml(
    metadata: dict,
    client: httpx.AsyncClient,
    api_key: str,
    max_bytes: int = MAX_XML_BYTES,
) -> bytes | None:
    """Return XML bytes, or None when OpenAlex lists no XML."""

    # Check manuscript availability before requesting content.
    content = metadata.get("has_content") or {}

    if content.get("grobid_xml") is not True:
        return None

    # Extract and validate the OpenAlex work identifier.
    work_id = str(metadata.get("id")).rstrip("/").split("/")[-1]

    if not re.fullmatch(r"W[0-9]+", work_id):
        raise ManuscriptError("Invalid OpenAlex work ID.")

    if not api_key:
        raise ManuscriptError("OpenAlex API key missing.")

    url = f"https://content.openalex.org/works/{work_id}.grobid-xml"

    try:
        # Request uncompressed XML for predictable size limits.
        async with client.stream(
            "GET",
            url,
            params={"api_key": api_key},
            headers={"Accept-Encoding": "identity"},
            follow_redirects=False,
            timeout=10,
        ) as response:

            # Validate the HTTP response.
            if response.status_code != 200:
                raise ManuscriptError(
                    f"OpenAlex returned HTTP {response.status_code}."
                )

            # Validate the returned document format.
            media_type = response.headers.get(
                "content-type", ""
            ).split(";")[0]

            if media_type.strip().lower() not in {
                "application/xml",
                "text/xml",
            }:
                raise ManuscriptError("Expected an XML document.")

            if response.headers.get(
                "content-encoding", "identity"
            ) != "identity":
                raise ManuscriptError("Unexpected compression.")

            # Download incrementally and enforce the size limit.
            data = bytearray()

            async for chunk in response.aiter_bytes():
                if len(data) + len(chunk) > max_bytes:
                    raise ManuscriptError(
                        "XML exceeds the size limit."
                    )

                data.extend(chunk)

            if not data.strip():
                raise ManuscriptError("Empty XML document.")

            return bytes(data)

    except httpx.HTTPError:
        # Prevent exposure of credentials through error messages.
        raise ManuscriptError(
            "OpenAlex download failed."
        ) from None