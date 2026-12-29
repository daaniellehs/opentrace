"""Retrieve public OSF registrations, projects, and file listings."""

import logging
import re

import httpx

from app.integrations.http_client import request_with_retries


BASE_URL = "https://api.osf.io/v2"
MAX_PAGES = 5
logger = logging.getLogger(__name__)

# Only deliberate inspection limits permit caching partial OSF results.
PAGE_LIMITS = {
    "children": (
        f"OpenTrace checked the first {MAX_PAGES} pages of an OSF component list. "
        "Additional components may be available."
    ),
    "files": (
        f"OpenTrace checked the first {MAX_PAGES} pages of an OSF file list. "
        "Additional files may be available."
    ),
}
LISTING_FAILURES = {
    "children": "OpenTrace could not retrieve all OSF project components.",
    "files": "OpenTrace could not retrieve all OSF file listings.",
}
RATE_LIMIT = "OSF temporarily limited requests. Some results may be missing."


def warn_once(warnings: list[str], message: str) -> None:
    """Show each limitation once, even across multiple projects."""

    if message not in warnings:
        warnings.append(message)


class OSFError(Exception):
    """OSF could not provide a usable public record."""


async def fetch_osf_resource(
    url: str,
    client: httpx.AsyncClient
) -> dict | None:
    """Retrieve an OSF registration, project or individual file."""

    # Validate the extracted OSF identifier.
    match = re.fullmatch(r"https://osf\.io/([a-z0-9]{5})/?", url)

    if not match:
        raise OSFError("OpenTrace could not recognize an OSF link.")

    identifier = match.group(1)

    # Investigate supported OSF resource types.
    for resource_type in ("registrations", "nodes", "files"):

        endpoint = f"{BASE_URL}/{resource_type}/{identifier}/"

        try:
            response = await request_with_retries(client, endpoint)

            if response.status_code == 404:
                continue

            response.raise_for_status()

            record = response.json()["data"]
            attributes = record["attributes"]

            # Verify resource identity.
            if (
                record["id"] != identifier
                or record["type"] != resource_type
            ):
                raise OSFError("OSF returned a different record than requested.")

            # Validate individual file metadata.
            if resource_type == "files":

                if (
                    attributes.get("kind") != "file"
                    or attributes.get("guid") != identifier
                ):
                    raise OSFError("OpenTrace could not confirm an OSF file reference.")

            # Verify public registration and project status.
            elif attributes.get("public") is not True:
                raise OSFError("OSF resource is not public.")

            return record

        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            logger.warning("OSF record %s returned HTTP %s", identifier, status)
            if status == 429:
                raise OSFError(RATE_LIMIT) from error
            if status in {401, 403}:
                raise OSFError("OSF restricted access to a linked record.") from error
            raise OSFError("OpenTrace could not retrieve a linked OSF record.") from error

        except httpx.RequestError as error:
            raise OSFError(
                "Unable to reach OSF."
            ) from error

        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise OSFError(
                "OpenTrace could not read an OSF record."
            ) from error

    return None


async def fetch_listing(
    client: httpx.AsyncClient,
    node_id: str,
    kind: str,
    warnings: list[str],
    folder_id: str | None = None,
) -> list[dict]:
    """Retrieve OSF listing pages and preserve partial results."""

    # Do not make further requests after an OSF rate limit.
    if RATE_LIMIT in warnings:
        return []

    if kind not in PAGE_LIMITS:
        raise ValueError("Unsupported OSF listing type.")

    if not re.fullmatch(r"[a-z0-9]{5}", node_id):
        warn_once(warnings, "OpenTrace could not identify an OSF project.")
        return []

    path = "children" if kind == "children" else "files/osfstorage"
    if folder_id is not None:
        if not re.fullmatch(r"[a-f0-9]{24}", folder_id):
            warn_once(warnings, "OpenTrace could not identify an OSF folder.")
            return []
        path += f"/{folder_id}"

    base = f"{BASE_URL}/nodes/{node_id}/{path}/"
    url = base
    entries = {}
    visited = set()

    for page_number in range(1, MAX_PAGES + 1):
        try:
            visited.add(url)
            response = await request_with_retries(client, url)

            if response.status_code == 429:
                logger.warning("OSF rate limit while reading %s", base)
                warn_once(warnings, RATE_LIMIT)
                break

            response.raise_for_status()
            page = response.json()
            if not isinstance(page["data"], list):
                raise ValueError("Invalid OSF listing")

            # Retain usable records even if a later record is malformed.
            for entry in page["data"]:
                if (
                    not isinstance(entry, dict)
                    or not isinstance(entry.get("attributes"), dict)
                    or not isinstance(entry.get("id"), str)
                    or not entry["id"]
                ):
                    warn_once(warnings, LISTING_FAILURES[kind])
                    continue

                entries[entry["id"]] = entry

            # Follow only new pages of the original listing.
            next_url = page["links"].get("next")
            if next_url is None:
                break

            if (
                not isinstance(next_url, str)
                or not next_url.startswith(base + "?")
                or next_url in visited
            ):
                raise ValueError("Invalid OSF pagination link")

            if page_number == MAX_PAGES:
                warn_once(warnings, PAGE_LIMITS[kind])
                break

            url = next_url

        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as error:
            reason = (
                f"HTTP {error.response.status_code}"
                if isinstance(error, httpx.HTTPStatusError)
                else type(error).__name__
            )
            logger.warning("OSF listing %s page %s failed (%s)", base, page_number, reason)
            warn_once(warnings, LISTING_FAILURES[kind])
            break

    return list(entries.values())
