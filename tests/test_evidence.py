"""Test open science evidence extraction and classification."""

import pytest

from app.schemas.evidence import Evidence
from app.services.evidence import (
    classify_evidence,
    extract_evidence,
    extract_repository_urls,
)


# Test preregistration and Registered Report identification.
@pytest.mark.parametrize(
    "indicator, text, expected",
    [
        (
            "preregistration",
            "We preregistered our hypotheses.",
            "adoption_reported"
        ),
        (
            "preregistration",
            "We pre-registered our hypotheses.",
            "adoption_reported"
        ),
        (
            "preregistration",
            "Our preregistration is available online.",
            "adoption_reported"
        ),
        (
            "preregistration",
            "This study was not preregistered.",
            "not_adopted"
        ),
        (
            "preregistration",
            "Preregistration is increasingly common.",
            None
        ),
        (
            "registered_report",
            "This study is a Registered Report.",
            "adoption_reported"
        ),
        (
            "registered_report",
            "This article is not a Registered Report.",
            "not_adopted"
        ),
        (
            "registered_report",
            "We preregistered our hypotheses.",
            None
        ),
    ]
)
def test_registration_statements(indicator, text, expected):
    """Distinguish specific claims from general mentions."""

    evidence = extract_evidence(text, indicator, "Manuscript")

    assert [item.status for item in evidence] == (
        [expected] if expected else []
    )


# Test public, restricted and insufficient availability evidence.
@pytest.mark.parametrize(
    "text, public, restricted",
    [
        # Public availability.
        (
            "Data are publicly available on OSF.",
            {"open_data"},
            set()
        ),
        (
            "Analysis code is available on GitHub.",
            {"open_code"},
            set()
        ),
        (
            "Study materials are available on OSF.",
            {"open_materials"},
            set()
        ),
        (
            "Questionnaires have been deposited in a public repository.",
            {"open_materials"},
            set()
        ),

        # Explicit non-adoption.
        (
            "Data are not publicly available.",
            set(),
            {"open_data"}
        ),
        (
            "Analysis code is not publicly available.",
            set(),
            {"open_code"}
        ),
        (
            "Materials are not publicly available.",
            set(),
            {"open_materials"}
        ),

        # Availability upon request.
        (
            "Data are available upon reasonable request.",
            set(),
            {"open_data"}
        ),
        (
            "Data are available on request.",
            set(),
            {"open_data"}
        ),
        (
            "Data can be obtained upon request.",
            set(),
            {"open_data"}
        ),
        (
            "Source code is available on written request.",
            set(),
            {"open_code"}
        ),
        (
            "Custom software may be requested from the first author.",
            set(),
            {"open_code"}
        ),
        (
            "Stimuli can be obtained by contacting the authors.",
            set(),
            {"open_materials"}
        ),

        # Access restrictions.
        (
            "Access to the dataset requires approval.",
            set(),
            {"open_data"}
        ),
        (
            "The datasets supporting the findings of this study are "
            "available from the corresponding author on request.",
            set(),
            {"open_data"}
        ),

        # Multiple research outputs in one statement.
        (
            "Data, code, and materials will be made available upon request.",
            set(),
            {"open_data", "open_code", "open_materials"}
        ),
        (
            "Data are restricted but analysis scripts are freely accessible.",
            {"open_code"},
            {"open_data"}
        ),

        # Insufficient or ambiguous evidence.
        (
            "Data were collected in 2024.",
            set(),
            set()
        ),
        (
            "The code was written in Python.",
            set(),
            set()
        ),
        (
            "Materials were presented to participants.",
            set(),
            set()
        ),
        (
            "Additional data are available upon request.",
            set(),
            set()
        ),
        (
            "Data will be publicly available after publication.",
            set(),
            set()
        ),
        (
            "Data are stored on OSF.",
            set(),
            set()
        ),
        (
            "We used statistical software for analysis.",
            set(),
            set()
        ),
    ]
)
def test_output_availability(text, public, restricted):
    """Check all three outputs independently for each statement."""

    # Prevent contradictory expectations within a test case.
    assert public.isdisjoint(restricted)

    for indicator in ("open_data", "open_code", "open_materials"):

        evidence = extract_evidence(text, indicator, "Manuscript")

        # Determine the expected classification.
        if indicator in public:
            expected = ["adoption_reported"]

        elif indicator in restricted:
            expected = ["not_adopted"]

        else:
            expected = []

        assert [item.status for item in evidence] == expected, indicator

        # Verify preservation of the original evidence.
        for item in evidence:
            assert item.statement == text
            assert item.indicator == indicator


def test_shared_statement():
    """Preserve the same statement and URL for both data and code."""

    text = "Data and code are available through OSF (https://osf.io/kqtue)."

    for indicator in ("open_data", "open_code"):

        evidence = extract_evidence(text, indicator, "Manuscript")

        assert len(evidence) == 1
        assert evidence[0].status == "adoption_reported"
        assert evidence[0].statement == text
        assert evidence[0].repository_urls == ["https://osf.io/kqtue"]

    assert extract_evidence(text, "open_materials", "Manuscript") == []


def test_repository_urls():
    """Remove duplicates and preserve the order of distinct links."""

    text = (
        "See https://osf.io/kqtue, https://osf.io/9y26z "
        "and https://osf.io/kqtue."
    )

    assert extract_repository_urls(text) == [
        "https://osf.io/kqtue",
        "https://osf.io/9y26z"
    ]


def test_conflicting_statements():
    """Retain contradictory statements from the same manuscript."""

    text = (
        "Data are publicly available on OSF. "
        "Data are not publicly available."
    )

    evidence = extract_evidence(text, "open_data", "Manuscript")

    result = classify_evidence("open_data", evidence, True)

    assert result.status == "conflicting_evidence"

    assert [item.status for item in result.evidence] == [
        "adoption_reported",
        "not_adopted"
    ]


# Test the hierarchy of reported and verified evidence.
@pytest.mark.parametrize(
    "statement, expected",
    [
        (
            "Data are publicly available on OSF.",
            "adoption_verified"
        ),
        (
            "Data are available upon request.",
            "conflicting_evidence"
        ),
    ]
)
def test_verified_evidence(statement, expected):
    """Prioritize verification only when the sources agree."""

    evidence = extract_evidence(
        statement,
        "open_data",
        "Manuscript"
    )

    # Simulate independently verified repository evidence.
    evidence.append(
        Evidence(
            indicator="open_data",
            status="adoption_verified",
            statement="Public dataset identified.",
            source="OSF"
        )
    )

    result = classify_evidence("open_data", evidence, True)

    assert result.status == expected
    assert len(result.evidence) == 2


# Distinguish missing evidence from unsuccessful retrieval.
@pytest.mark.parametrize(
    "complete, expected",
    [
        (True, "no_evidence_found"),
        (False, "retrieval_incomplete"),
    ]
)
def test_missing_evidence(complete, expected):
    """Distinguish a completed search from incomplete retrieval."""

    result = classify_evidence("open_data", [], complete)

    assert result.status == expected
    assert bool(result.limitations) == (not complete)


def test_preserve_partial_evidence():
    """Keep abstract evidence when manuscript retrieval fails."""

    text = "Data are publicly available on OSF."

    evidence = extract_evidence(text, "open_data", "Abstract")

    result = classify_evidence("open_data", evidence, False)

    assert result.status == "adoption_reported"
    assert result.evidence == evidence
    assert result.limitations


def test_indicator_independence():
    """Exclude data evidence when assessing analysis code."""

    text = "Data are publicly available on OSF."

    evidence = extract_evidence(text, "open_data", "Manuscript")

    result = classify_evidence("open_code", evidence, True)

    assert result.status == "no_evidence_found"
    assert result.evidence == []

def test_supplemented_research_outputs():
    """Identify supplementary data and analysis code."""

    text = (
        "Data and analysis code are supplemented "
        "on OSF (https://osf.io/yvfq5/)."
    )

    for indicator in ("open_data", "open_code"):
        evidence = extract_evidence(text, indicator, "Manuscript")

        assert len(evidence) == 1
        assert evidence[0].status == "adoption_reported"

# Test supplementary file descriptions.
@pytest.mark.parametrize(
    "text, indicator",
    [
        ("S2 File.Synthetic data for analysis.", "open_data"),
        ("S3 File. Raw dataset.", "open_data"),
        ("S5 File.Output data by crime category.", "open_data"),
        ("S8 File.R code for null test analyses.", "open_code"),
        ("S9 File. Python script for analysis.", "open_code"),
        ("S10 File.Questionnaire.", "open_materials"),
        ("S11 File.Experimental stimuli.", "open_materials"),
    ]
)
def test_supplementary_evidence(text, indicator):
    """Recognize research outputs in supplementary file descriptions."""

    evidence = extract_evidence(text, indicator, "Manuscript")

    assert len(evidence) == 1
    assert evidence[0].status == "adoption_reported"
    assert evidence[0].statement == text


def test_consecutive_supplementary_files():
    """Preserve individual supplementary file descriptions."""

    text = (
        "S7 File.Output data by MSOA -sensitivity analysis."
        "(CSV) S8 File.R code for null test analyses.(R)"
    )

    data = extract_evidence(text, "open_data", "Manuscript")
    code = extract_evidence(text, "open_code", "Manuscript")

    assert len(data) == 1
    assert len(code) == 1
    assert data[0].statement.startswith("S7 File.")
    assert code[0].statement.startswith("S8 File.")


@pytest.mark.parametrize(
    "text",
    [
        "We analyzed synthetic data.",
        "We used R code to conduct the analyses.",
        "Participants completed a questionnaire.",
        "S1 File.Data availability statement.",
    ]
)
def test_insufficient_supplementary_evidence(text):
    """Reject ordinary mentions without evidence of sharing."""

    for indicator in ("open_data", "open_code", "open_materials"):
        assert extract_evidence(text, indicator, "Manuscript") == []