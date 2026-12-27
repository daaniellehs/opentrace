"""Retrieve public OSF registrations and research projects."""

import re

import httpx

from app.integrations.http_client import request_with_retries


BASE_URL = "https://api.osf.io/v2"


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
        raise OSFError("Invalid OSF URL.")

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
                raise OSFError("OSF resource mismatch.")

            # Validate individual file metadata.
            if resource_type == "files":

                if (
                    attributes.get("kind") != "file"
                    or attributes.get("guid") != identifier
                ):
                    raise OSFError("Invalid OSF file record.")

            # Verify public registration and project status.
            elif attributes.get("public") is not True:
                raise OSFError("OSF resource is not public.")

            return record

        except httpx.HTTPStatusError as error:
            raise OSFError(
                f"OSF returned HTTP {error.response.status_code}."
            ) from error

        except httpx.RequestError as error:
            raise OSFError(
                "Unable to reach OSF."
            ) from error

        except (ValueError, KeyError, TypeError, AttributeError) as error:
            raise OSFError(
                "Invalid OSF response."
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

    # Validate the OSF resource identifier.
    if not re.fullmatch(r"[a-z0-9]{5}", node_id):
        warnings.append("Invalid OSF node identifier.")
        return []

    # Select the appropriate resource endpoint.
    path = "children" if kind == "children" else "files/osfstorage"

    if folder_id is not None:

        if not re.fullmatch(r"[a-f0-9]{24}", folder_id):
            warnings.append("Invalid OSF folder identifier.")
            return []

        path += f"/{folder_id}"

    base = f"{BASE_URL}/nodes/{node_id}/{path}/"
    url = base

    entries = {}

    # Retrieve up to five pages per resource.
    for _ in range(5):

        try:
            response = await request_with_retries(client, url)

            if response.status_code == 429:
                raise OSFError("OSF rate limit reached.")

            response.raise_for_status()
            page = response.json()

            # Collect unique resource records.
            for entry in page["data"]:
                if isinstance(entry.get("attributes"), dict):
                    entries[entry["id"]] = entry

            # Identify the next page of results.
            url = page["links"].get("next")

            if not url:
                return list(entries.values())

            # Restrict pagination to the original endpoint.
            if not url.startswith(base + "?"):
                raise ValueError("Unexpected pagination link")

        except (
            httpx.HTTPError,
            ValueError,
            KeyError,
            TypeError,
            AttributeError
        ):
            warnings.append(f"Could not finish listing {base}")
            return list(entries.values())

    warnings.append(f"Page limit reached for {base}")

    return list(entries.values())