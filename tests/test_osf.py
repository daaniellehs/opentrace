"""Test OSF discovery, output classification, and evidence verification."""

from datetime import datetime, timezone

import asyncio

import httpx

import pytest

from app.integrations.osf import OSFError, fetch_osf_resource
from app.schemas.evidence import Evidence
from app.schemas.osf import OSFContainer, OSFDiscovery, OSFRegistration
from app.services.osf import (
    create_discovery,
    identify_outputs,
    record_project,
    verified_evidence,
)


# Test contextual classification independently of file extensions.
@pytest.mark.parametrize(
    "container, filename, expected",
    [
        ("Analytical code", "analysis.html", "open_code"),
        ("Analytical code", "analysis.pdf", "open_code"),
        ("Data", "observations.csv", "open_data"),
        ("Data", "observations.rds", "open_data"),
        ("Materials", "questionnaire.docx", "open_materials"),
        ("Infrastructure", "life_test.R", "open_materials"),
        ("Infrastructure", "web_scraping_tool.py", "open_materials"),
        ("Infrastructure", "data_processing.R", "open_code"),
        ("Project root", "interview_transcripts.txt", "open_data"),
        ("Project root", "interview_guide.pdf", "open_materials"),
    ],
)
def test_output_classification(container, filename, expected):
    entries = [
        {
            "attributes": {
                "kind": "file",
                "name": filename,
            }
        }
    ]

    result = identify_outputs(container, entries)

    assert result == {expected: [filename]}


# Exclude standalone administrative documentation.
@pytest.mark.parametrize(
    "filename",
    [
        "README.md",
        "LICENSE.txt",
        "Codebook.docx",
    ],
)
def test_exclude_documentation(filename):
    entries = [
        {
            "attributes": {
                "kind": "file",
                "name": filename,
            }
        }
    ]

    assert identify_outputs("Data", entries) == {}


def test_exclude_folders():
    """Prevent folders from being treated as individual files."""

    entries = [
        {
            "attributes": {
                "kind": "folder",
                "name": "Data",
            }
        }
    ]

    assert identify_outputs("Data", entries) == {}


def test_duplicate_urls():
    """Remove duplicate OSF URLs while preserving their order."""

    result = create_discovery([
        "https://osf.io/kqtue",
        "https://osf.io/kqtue",
        "https://osf.io/9y26z",
    ])

    assert result.urls == [
        "https://osf.io/kqtue",
        "https://osf.io/9y26z",
    ]


def test_registration_project():
    """Identify the original project associated with a registration."""

    result = create_discovery([])

    record = {
        "type": "registrations",
        "attributes": {
            "title": "Study registration",
            "date_registered": "2023-03-20T15:23:59",
        },
        "relationships": {
            "registered_from": {
                "data": {
                    "type": "nodes",
                    "id": "yvfq5",
                }
            }
        },
    }

    project = record_project(
        "https://osf.io/6qbtr",
        record,
        result,
    )

    assert project == "yvfq5"
    assert len(result.registrations) == 1
    assert result.registrations[0].project_url == "https://osf.io/yvfq5"


def test_individual_file():
    """Retain directly referenced files and identify their project."""

    result = create_discovery([])

    record = {
        "type": "files",
        "attributes": {
            "materialized_path": "/Materials/questionnaire.xlsx",
        },
        "relationships": {
            "node": {
                "data": {
                    "type": "nodes",
                    "id": "yvfq5",
                }
            }
        },
    }

    project = record_project(
        "https://osf.io/t83rf",
        record,
        result,
    )

    assert project == "yvfq5"
    assert result.linked_files == {
        "https://osf.io/t83rf": "/Materials/questionnaire.xlsx"
    }


def test_verified_registration():
    """Verify a registration explicitly referenced by the manuscript."""

    osf = create_discovery([])

    osf.registrations.append(
        OSFRegistration(
            url="https://osf.io/6qbtr",
            title="Study registration",
        )
    )

    reported = [
        Evidence(
            indicator="preregistration",
            status="adoption_reported",
            statement="We preregistered our study.",
            source="Manuscript",
            repository_urls=["https://osf.io/6qbtr"],
        )
    ]

    result = verified_evidence(osf, "preregistration", reported)

    assert len(result) == 1
    assert result[0].status == "adoption_verified"
    assert result[0].source == "OSF"


def test_unrelated_registration():
    """Prevent unrelated registrations from verifying adoption."""

    osf = create_discovery([])

    osf.registrations.append(
        OSFRegistration(
            url="https://osf.io/6qbtr",
            title="Unrelated registration",
        )
    )

    assert verified_evidence(osf, "preregistration", []) == []


def test_verified_materials():
    """Verify directly linked files in a materials folder."""

    osf = create_discovery([])

    osf.linked_files = {
        "https://osf.io/t83rf": "/Materials/questionnaire.xlsx",
        "https://osf.io/pgbz4": "/Materials/instructions.pdf",
    }

    result = verified_evidence(osf, "open_materials", [])

    assert len(result) == 2
    assert all(
        item.status == "adoption_verified"
        for item in result
    )


# Verify reported outputs using corresponding repository components.
@pytest.mark.parametrize(
    "indicator, container, filename",
    [
        ("open_data", "Data", "dataset.csv"),
        ("open_code", "Analytical code", "analysis.html"),
        ("open_materials", "Materials", "questionnaire.pdf"),
    ],
)
def test_verified_outputs(indicator, container, filename):
    osf = create_discovery([])

    osf.outputs.append(
        OSFContainer(
            project="yvfq5",
            container_id="abc12",
            container=container,
            candidates={indicator: [filename]},
        )
    )

    reported = [
        Evidence(
            indicator=indicator,
            status="adoption_reported",
            statement="Research outputs are available on OSF.",
            source="Manuscript",
            repository_urls=["https://osf.io/yvfq5"],
        )
    ]

    result = verified_evidence(osf, indicator, reported)

    assert len(result) == 1
    assert result[0].status == "adoption_verified"
    assert filename in result[0].statement


def test_ambiguous_output():
    """Prevent mock analyses from verifying open analysis code."""

    osf = create_discovery([])

    osf.outputs.append(
        OSFContainer(
            project="yvfq5",
            container_id="abc12",
            container="Pre-registration",
            candidates={"open_code": ["mock_analysis.html"]},
        )
    )

    reported = [
        Evidence(
            indicator="open_code",
            status="adoption_reported",
            statement="Code is available on OSF.",
            source="Manuscript",
            repository_urls=["https://osf.io/yvfq5"],
        )
    ]

    assert verified_evidence(osf, "open_code", reported) == []


def test_missing_osf_information():
    """Handle publications without identified OSF resources."""

    assert verified_evidence(None, "open_data", []) == []


def test_missing_osf_resource():
    """Handle resources that cannot be found."""

    def handler(request):
        return httpx.Response(404)

    async def run():
        transport = httpx.MockTransport(handler)

        async with httpx.AsyncClient(transport=transport) as client:
            return await fetch_osf_resource(
                "https://osf.io/abc12",
                client,
            )

    assert asyncio.run(run()) is None


def test_osf_rate_limit():
    """Stop retrieval when OSF imposes a rate limit."""

    def handler(request):
        return httpx.Response(429)

    async def run():
        transport = httpx.MockTransport(handler)

        async with httpx.AsyncClient(transport=transport) as client:
            await fetch_osf_resource(
                "https://osf.io/abc12",
                client,
            )

    with pytest.raises(OSFError):
        asyncio.run(run())


def test_successful_osf_retrieval():
    """Retrieve a publicly accessible OSF registration."""

    def handler(request):
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "abc12",
                    "type": "registrations",
                    "attributes": {
                        "public": True,
                        "title": "Study registration",
                    },
                }
            },
        )

    async def run():
        transport = httpx.MockTransport(handler)

        async with httpx.AsyncClient(transport=transport) as client:
            return await fetch_osf_resource(
                "https://osf.io/abc12",
                client,
            )

    result = asyncio.run(run())

    assert result["id"] == "abc12"
    assert result["type"] == "registrations"

def test_conflicting_repository_evidence():
    """Preserve contradictions between manuscript and OSF evidence."""

    from app.services.evidence import classify_evidence

    osf = create_discovery([])

    osf.outputs.append(
        OSFContainer(
            project="yvfq5",
            container_id="mbxh9",
            container="Data",
            candidates={"open_data": ["dataset.csv"]},
        )
    )

    reported = [
        Evidence(
            indicator="open_data",
            status="not_adopted",
            statement="Data are not publicly available.",
            source="Manuscript",
            repository_urls=["https://osf.io/yvfq5"],
        )
    ]

    verified = verified_evidence(osf, "open_data", reported)

    result = classify_evidence(
        "open_data",
        reported + verified,
        True,
    )

    assert result.status == "conflicting_evidence"
    assert len(result.evidence) == 2