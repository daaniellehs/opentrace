"""Normalize DOI input and validate its basic structure before retrieval."""

import re
import string


# Recognize supported DOI URLs and prefixes.
DOI_PREFIX = re.compile(
    r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)",
    re.IGNORECASE | re.ASCII
)

# Define the expected DOI structure.
DOI_PATTERN = re.compile(r"10\.[0-9]{4,9}/\S+")

# Detect multiple DOIs separated by commas or semicolons.
MULTIPLE_DOIS = re.compile(r"[,;]10\.[0-9]{4,9}/")

# Create a translation table for lowercase ASCII conversion.
LOWERCASE_ASCII = str.maketrans(
    string.ascii_uppercase,
    string.ascii_lowercase
)


def normalize_doi(value: str) -> str:
    """Normalize a DOI and validate its basic structure."""

    # Remove surrounding whitespace and recognized prefixes.
    doi = value.strip()
    doi = DOI_PREFIX.sub("", doi, count=1)

    # Convert ASCII letters to lowercase.
    doi = doi.translate(LOWERCASE_ASCII)

    # Reject multiple DOI submissions.
    if MULTIPLE_DOIS.search(doi):
        raise ValueError("Please enter one DOI at a time.")

    # Reject input that does not match the expected DOI structure.
    if not DOI_PATTERN.fullmatch(doi):
        raise ValueError(
            "No valid DOI was entered. Please try again."
        )

    return doi