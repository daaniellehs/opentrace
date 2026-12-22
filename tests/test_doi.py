"""Test DOI normalization, validation, and consistency."""

import pytest

from app.services.doi import normalize_doi


# Test supported DOI formats and preservation of valid punctuation.
@pytest.mark.parametrize(
    "value, expected",
    [
        (
            "10.7554/eLife.73430",
            "10.7554/elife.73430"
        ),
        (
            "https://doi.org/10.7554/eLife.73430",
            "10.7554/elife.73430"
        ),
        (
            "http://dx.doi.org/10.7554/eLife.73430",
            "10.7554/elife.73430"
        ),
        (
            "doi:10.7554/eLife.73430",
            "10.7554/elife.73430"
        ),
        (
            "  10.7554/eLife.73430  ",
            "10.7554/elife.73430"
        ),
        (
            "10.1234/example.",
            "10.1234/example."
        ),
    ]
)
def test_normalize_valid_doi(value, expected):
    """Verify that valid DOI inputs are normalized correctly."""

    assert normalize_doi(value) == expected


# Test empty, malformed, unsupported, and multiple DOI inputs.
@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "invalid",
        "10.1234",
        "10.1234/",
        "https://example.com/10.1234/test",
        "10.1234/test 10.5678/example",
        "10.1234/test,10.5678/example",
    ]
)
def test_reject_invalid_doi(value):
    """Verify that invalid DOI inputs raise a ValueError."""

    with pytest.raises(ValueError):
        normalize_doi(value)


def test_normalization_is_idempotent():
    """Verify that repeated normalization produces the same result."""

    doi = "https://doi.org/10.7554/eLife.73430"

    normalized = normalize_doi(doi)

    assert normalize_doi(normalized) == normalized