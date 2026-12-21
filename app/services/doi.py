import re
import string


DOI_PREFIX = re.compile(
    r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)",
    re.IGNORECASE | re.ASCII
)

DOI_PATTERN = re.compile(r"10\.[0-9]{4,9}/\S+")

MULTIPLE_DOIS = re.compile(r"[,;]10\.[0-9]{4,9}/")

LOWERCASE_ASCII = str.maketrans(
    string.ascii_uppercase,
    string.ascii_lowercase
)


def normalize_doi(value: str) -> str:
    """Normalize a DOI and validate its basic structure."""

    doi = value.strip()

    doi = DOI_PREFIX.sub("", doi, count=1)

    doi = doi.translate(LOWERCASE_ASCII)

    if MULTIPLE_DOIS.search(doi):
        raise ValueError("Please enter one DOI at a time.")

    if not DOI_PATTERN.fullmatch(doi):
        raise ValueError(
            "No valid DOI was entered. Please try again."
        )

    return doi