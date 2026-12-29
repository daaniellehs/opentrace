"""Discover and classify research outputs associated with OSF records."""

import asyncio
import re
from datetime import datetime, timezone

import httpx

from app.integrations.osf import (
    OSFError,
    PAGE_LIMITS,
    fetch_listing,
    fetch_osf_resource,
    warn_once,
)
from app.schemas.evidence import Evidence, Indicator
from app.schemas.osf import OSFContainer, OSFDiscovery, OSFRegistration
from app.services.evidence import extract_repository_urls


# Configure OSF retrieval limits.
OSF_TIMEOUT = 15


# Identify explicitly labeled materials folders.
MATERIAL_FOLDERS = {
    "materials",
    "study materials",
    "supplementary materials",
    "research materials",
    "experimental materials",
}


# Identify outputs through specific contextual descriptions.
SPECIFIC = {
    "open_materials": (
        r"interview (?:guides?|questions?|protocols?)|"
        r"data collection scripts?|"
        r"experimental (?:software|setup|protocols?|tools?)|"
        r"survey instruments?|"
        r"coding manuals?|"
        r"simulation instructions?|"
        r"web scraping|"
        r"infrastructure|"
        r"monitoring software|"
        r"data collection software"
    ),
    "open_code": (
        r"(?:analys(?:is|es)|analytical|statistical|"
        r"replication|simulation) (?:code|scripts?|syntax|software)|"
        r"data (?:processing|cleaning|preparation|wrangling)|"
        r"pre ?processing|"
        r"plotting scripts?"
    ),
    "open_data": (
        r"transcripts?|"
        r"interview recordings?|"
        r"(?:survey|questionnaire) responses?|"
        r"(?:simulation|model) (?:results?|outputs?)|"
        r"raw data|processed data"
    ),
}


# Identify broader and potentially overlapping output categories.
GENERAL = {
    "open_materials": (
        r"materials?|software|instruments?|"
        r"questionnaires?|stimuli|vignettes?|protocols?|"
        r"apparatus|scrapers?|crawlers?|instructions?|"
        r"scales?|consent forms?|scripts?"
    ),
    "open_code": (
        r"code|scripts?|software|"
        r"analys(?:is|es)|syntax|notebooks?|"
        r"pipelines?|workflows?|algorithms?|results?"
    ),
    "open_data": (
        r"data|datasets?|databases?|interviews?|"
        r"recordings?|observations?|measurements?|"
        r"logs?|field notes?|annotations?|"
        r"results?|analysis files?"
    ),
}


def match_labels(name: str, rules: dict) -> set[Indicator]:
    """Return all categories matching a normalized OSF label."""

    # Normalize capitalization, punctuation and separators.
    label = re.sub(r"[\W_]+", " ", name.casefold()).strip()

    return {
        indicator
        for indicator, pattern in rules.items()
        if re.search(rf"\b(?:{pattern})\b", label)
    }


def identify_outputs(
    container: str,
    entries: list[dict],
) -> dict[Indicator, list[str]]:
    """Identify candidate outputs using file and container descriptions."""

    # Determine the purpose of the component or folder.
    context = (
        match_labels(container, SPECIFIC)
        or match_labels(container, GENERAL)
    )

    outputs: dict[Indicator, list[str]] = {}

    for entry in entries:
        attributes = entry.get("attributes") or {}
        name = attributes.get("name")

        # Inspect named files independently of their format.
        if attributes.get("kind") != "file" or not isinstance(name, str):
            continue

        stem = name.rsplit(".", 1)[0]

        # Exclude standalone administrative documentation.
        if re.fullmatch(r"readme|licen[cs]e|codebook", stem, re.I):
            continue

        # Prioritize specific file descriptions over general context.
        candidates = (
            match_labels(stem, SPECIFIC)
            or context
            or match_labels(stem, GENERAL)
        )

        # Preserve overlapping candidate classifications.
        for indicator in sorted(candidates):
            outputs.setdefault(indicator, []).append(name)

    return outputs


def verified_evidence(
    osf: OSFDiscovery | None,
    indicator: Indicator,
    reported: list[Evidence],
) -> list[Evidence]:
    """Identify independently supported adoption through OSF records."""

    if osf is None:
        return []

    evidence = []
    seen = set()

    # Identify repository links associated with relevant manuscript claims.
    reported_urls = {
        url.rstrip("/")
        for item in reported
        if item.indicator == indicator
        and item.status in {"adoption_reported", "not_adopted"}
        for url in item.repository_urls
    }

    # Verify the existence of explicitly referenced registrations.
    if indicator == "preregistration":
        for registration in osf.registrations:
            if registration.url.rstrip("/") not in reported_urls:
                continue

            evidence.append(
                Evidence(
                    indicator=indicator,
                    status="adoption_verified",
                    statement=(
                        f"Public OSF registration identified: "
                        f"{registration.title or registration.url}. "
                        "Registration timing relative to data "
                        "collection was not assessed."
                    ),
                    source="OSF",
                    source_url=registration.url,
                    repository_urls=[registration.url],
                    retrieved_at=osf.checked_at,
                )
            )

        return evidence

    # Restrict output verification to supported indicators.
    if indicator not in {
        "open_materials",
        "open_code",
        "open_data",
    }:
        return []

    # Verify directly referenced materials.
    if indicator == "open_materials":
        for url, path in osf.linked_files.items():
            parts = path.strip("/").split("/")
            folders = parts[:-1]

            if not any(
                folder.casefold() in MATERIAL_FOLDERS
                for folder in folders
            ):
                continue

            evidence.append(
                Evidence(
                    indicator=indicator,
                    status="adoption_verified",
                    statement=f"Public OSF file identified: {path}.",
                    source="OSF",
                    source_url=url,
                    repository_urls=[url],
                    retrieved_at=osf.checked_at,
                )
            )

            seen.add(parts[-1])

    # Require explicit repository context for research outputs.
    container_rules = {
        "open_materials": (
            r"materials?|stimuli|questionnaires?|"
            r"experimental materials?|study materials?"
        ),
        "open_code": (
            r"analytical code|analysis code|analysis scripts?|"
            r"statistical code|replication code|code|scripts?"
        ),
        "open_data": (
            r"data|datasets?|research data|raw data|"
            r"processed data|transcripts?"
        ),
    }

    for output in osf.outputs:
        files = output.candidates.get(indicator, [])

        if not files:
            continue

        # Normalize the component or folder description.
        label = re.sub(
            r"[\W_]+",
            " ",
            output.container.casefold(),
        ).strip()

        # Exclude ambiguous containers from automatic verification.
        if not re.fullmatch(
            container_rules[indicator],
            label,
        ) and not (
            indicator == "open_materials"
            and label in MATERIAL_FOLDERS
        ):
            continue

        project_url = f"https://osf.io/{output.project}"

        # Construct a reference to the associated OSF resource.
        if re.fullmatch(r"[a-z0-9]{5}", output.container_id):
            source_url = f"https://osf.io/{output.container_id}"
        else:
            source_url = project_url

        # Require a connection to the relevant manuscript claim.
        if not reported_urls.intersection({project_url, source_url}):
            continue

        # Avoid repeating directly referenced materials.
        remaining = [
            name for name in files
            if name not in seen
        ]

        if not remaining:
            continue

        evidence.append(
            Evidence(
                indicator=indicator,
                status="adoption_verified",
                statement=(
                    f"Public OSF files identified in "
                    f"{output.container}: {', '.join(remaining)}."
                ),
                source="OSF",
                source_url=source_url,
                repository_urls=[source_url],
                retrieved_at=osf.checked_at,
            )
        )

    return evidence


def osf_allows_caching(osf: OSFDiscovery | None) -> bool:
    """Cache only complete results or deliberate page limits."""

    return osf is None or all(
        warning in PAGE_LIMITS.values() for warning in osf.warnings
    )


def record_project(
    url: str,
    record: dict,
    result: OSFDiscovery,
) -> str | None:
    """Preserve linked OSF records and identify their associated project."""

    kind = record["type"]

    # Directly linked projects and components.
    if kind == "nodes":
        return record["id"]

    if kind not in {"files", "registrations"}:
        return None

    attributes = record.get("attributes") or {}
    relationships = record.get("relationships") or {}

    # Identify the parent project through the appropriate relationship.
    key = "node" if kind == "files" else "registered_from"
    parent = (relationships.get(key) or {}).get("data") or {}

    project = (
        parent.get("id")
        if parent.get("type") == "nodes"
        else None
    )

    # Preserve directly linked file paths.
    if kind == "files":
        path = attributes.get("materialized_path")

        if isinstance(path, str) and path:
            result.linked_files[url] = path

        else:
            warn_once(result.warnings, "OSF did not provide a linked file's location.")

    # Preserve public registration information.
    else:
        result.registrations.append(
            OSFRegistration(
                url=url,
                title=attributes.get("title"),
                registered_at=attributes.get("date_registered"),
                project_url=(
                    f"https://osf.io/{project}"
                    if project else None
                ),
            )
        )

    return project


def add_outputs(
    result: OSFDiscovery,
    project: str,
    identifier: str,
    label: str,
    files: list[dict],
) -> None:
    """Classify and retain candidate outputs from an OSF container."""

    candidates = identify_outputs(label, files)

    if candidates:
        result.outputs.append(
            OSFContainer(
                project=project,
                container_id=identifier,
                container=label,
                candidates=candidates,
            )
        )


async def collect_osf(
    result: OSFDiscovery,
    client: httpx.AsyncClient,
) -> None:
    """Resolve linked records and inspect each OSF node once."""

    projects: set[str] = set()
    warnings = result.warnings

    # Resolve individual OSF URLs.
    for url in result.urls:
        try:
            record = await fetch_osf_resource(url, client)

        except OSFError as error:
            cause = error.__cause__

            # Stop retrieval when OSF imposes a rate limit.
            if (
                isinstance(cause, httpx.HTTPStatusError)
                and cause.response.status_code == 429
            ):
                raise

            warn_once(warnings, str(error))
            continue

        if not record:
            warn_once(warnings, "A linked OSF record could not be found publicly.")
            continue

        project = record_project(url, record, result)

        if project:
            projects.add(project)

        else:
            warn_once(warnings, "OpenTrace could not identify a linked OSF project.")

    # Initialize unique project locations.
    nodes = {
        project: (project, "Project root")
        for project in sorted(projects)
    }

    # Identify components and prioritize their descriptive labels.
    for project in sorted(projects):
        children = await fetch_listing(
            client, project, "children", warnings
        )

        for child in children:
            attributes = child.get("attributes") or {}

            if attributes.get("public") is True:
                nodes[child["id"]] = (
                    project,
                    attributes.get("title") or "",
                )

    # Retrieve and classify files from each unique node.
    for node, (project, label) in nodes.items():
        files = await fetch_listing(
            client, node, "files", warnings
        )

        add_outputs(result, project, node, label, files)

        # Limit folder exploration to directly linked nodes.
        if node not in projects:
            continue

        for entry in files:
            attributes = entry.get("attributes") or {}

            if attributes.get("kind") != "folder":
                continue

            folder = entry["id"]

            contents = await fetch_listing(
                client,
                node,
                "files",
                warnings,
                folder,
            )

            add_outputs(
                result,
                project,
                folder,
                attributes.get("name") or "",
                contents,
            )


def create_discovery(urls: list[str]) -> OSFDiscovery:
    """Initialize an OSF discovery record with unique URLs."""

    return OSFDiscovery(
        urls=list(dict.fromkeys(url.rstrip("/") for url in urls)),
        checked_at=datetime.now(timezone.utc),
    )


async def discover_outputs(
    urls: list[str],
    client: httpx.AsyncClient,
    registrations: list[OSFRegistration] | None = None,
    linked_files: dict[str, str] | None = None,
) -> tuple[list[dict], list[str]]:
    """Provide candidate outputs for independent repository exploration."""

    result = create_discovery(urls)

    try:
        await collect_osf(result, client)

    except OSFError as error:
        warn_once(result.warnings, str(error))

    # Preserve compatibility with existing exploration scripts.
    if registrations is not None:
        registrations.extend(result.registrations)

    if linked_files is not None:
        linked_files.update(result.linked_files)

    return (
        [output.model_dump() for output in result.outputs],
        result.warnings,
    )


async def inspect_osf(
    abstract: str | None,
    text: str | None,
) -> OSFDiscovery | None:
    """Collect OSF findings while preserving publication availability."""

    # Extract repository URLs from the abstract and manuscript.
    urls = extract_repository_urls(abstract, text)

    if not urls:
        return None

    result = create_discovery(urls)

    try:
        # Limit the total duration of OSF retrieval.
        async with asyncio.timeout(OSF_TIMEOUT):
            async with httpx.AsyncClient() as client:
                await collect_osf(result, client)

    except TimeoutError:
        result.warnings.append(
            "OSF lookup timed out. Results may be incomplete."
        )

    except OSFError as error:
        warn_once(result.warnings, str(error))

    except (
        httpx.HTTPError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        result.warnings.append(
            "Some OSF information could not be processed."
        )

    return result