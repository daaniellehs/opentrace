import pytest

from app.services.doi import normalize_doi

# Ensure DOI is normalized if valid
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
    assert normalize_doi(value) == expected


# Ensure invalid DOIs are rejected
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
    with pytest.raises(ValueError):
        normalize_doi(value)


# Ensure normalizing a DOI twice results in the same DOI
def test_normalization_is_idempotent():
    doi = "https://doi.org/10.7554/eLife.73430"

    normalized = normalize_doi(doi)

    assert normalize_doi(normalized) == normalized