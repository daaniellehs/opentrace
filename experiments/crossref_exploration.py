import requests
import csv
import time
from pathlib import Path

# File locations
experiment_dir = Path(__file__).resolve().parent
sample_file = experiment_dir / "sample_dois.txt"
output_file = experiment_dir / "crossref_results.csv"

# Load the shared DOI sample
dois = [
    line.strip()
    for line in sample_file.read_text(encoding="utf-8").splitlines()
    if line.strip()
]


def extract_first(values):
    """Return the first available value from a list."""
    return values[0] if values else None


def extract_year(metadata):
    """Extract the publication year, if available."""
    published = metadata.get("published") or {}
    date_parts = published.get("date-parts") or []

    if date_parts and date_parts[0]:
        return date_parts[0][0]

    return None


def extract_authors(authors):
    """Extract author names while preserving authorship order."""
    names = []

    for author in authors or []:
        name = author.get("name") or " ".join(
            part for part in [
                author.get("given"),
                author.get("family")
            ] if part
        )

        if name:
            names.append(name)

    return names or None


def retrieve_publication(doi):
    """Retrieve and standardize Crossref publication metadata."""
    url = f"https://api.crossref.org/works/{doi}"

    response = requests.get(url, timeout=10)
    response.raise_for_status()

    metadata = response.json()["message"]

    return {
        "doi": metadata.get("DOI"),
        "title": extract_first(metadata.get("title")),
        "type": metadata.get("type"),
        "authors": extract_authors(metadata.get("author")),
        "year": extract_year(metadata),
        "abstract": metadata.get("abstract"),
        "publication_outlet": extract_first(
            metadata.get("container-title")
        ),
        "publisher": metadata.get("publisher")
    }


# Assess metadata availability
fields = [
    "doi",
    "title",
    "authors",
    "year",
    "abstract",
    "publication_outlet",
    "type"
]

results = []

for doi in dois:

    print(f"Retrieving {doi}...")

    result = {
        "requested_doi": doi,
        "retrieval_status": None,
        "doi_match": None,
        "publisher": None,
        "error": None
    }

    try:
        publication = retrieve_publication(doi)

        returned_doi = publication.get("doi")

        result["retrieval_status"] = "Success"
        result["doi_match"] = (
            returned_doi.casefold() == doi.casefold()
            if returned_doi else False
        )
        result["publisher"] = publication.get("publisher")

        for field in fields:
            result[f"{field}_available"] = bool(
                publication.get(field)
            )

    except (requests.RequestException, ValueError,
            KeyError, TypeError, IndexError) as error:

        result["retrieval_status"] = "Failed"
        result["error"] = str(error)

        for field in fields:
            result[f"{field}_available"] = None

    results.append(result)

    # Brief pause between requests
    time.sleep(1)


# Export results
columns = [
    "requested_doi",
    "retrieval_status",
    "doi_match",
    "publisher",
    *[f"{field}_available" for field in fields],
    "error"
]

with output_file.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()
    writer.writerows(results)


# Summarize metadata availability
successful = [
    result for result in results
    if result["retrieval_status"] == "Success"
]

print("\n--- Crossref feasibility results ---")
print(f"Publications tested: {len(results)}")
print(f"Successful retrievals: {len(successful)}")
print(f"Matching DOIs: {sum(r['doi_match'] for r in successful)}")

if successful:
    print("\nMetadata availability:")

    for field in fields:
        count = sum(
            result[f"{field}_available"]
            for result in successful
        )

        percentage = count / len(successful) * 100

        print(
            f"{field}: {count}/{len(successful)} "
            f"({percentage:.1f}%)"
        )

print(f"\nResults saved to: {output_file}")