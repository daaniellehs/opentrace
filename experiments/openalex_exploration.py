import requests
import csv
import time
from pathlib import Path

directory = Path(__file__).resolve().parent

# Read experimental DOIs.
dois = (directory / "sample_dois.txt").read_text(
    encoding="utf-8"
).splitlines()

results = []

for doi in dois:
    doi = doi.strip()

    if not doi:
        continue

    print(f"Retrieving: {doi}")

    result = {
        "input_doi": doi,
        "success": False,
        "doi_match": False,
        "title_available": False,
        "authors_available": False,
        "year_available": False,
        "publication_outlet_available": False,
        "type_available": False,
        "abstract_available": False,
        "publisher": None,
        "open_access": None,
        "oa_status": None,
        "published_pdf_available": False,
        "preprint_identified": False,
        "error": None
    }

    try:
        url = f"https://api.openalex.org/works/https://doi.org/{doi}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        metadata = response.json()

        primary_location = metadata.get("primary_location") or {}
        source = primary_location.get("source") or {}
        open_access = metadata.get("open_access") or {}
        locations = metadata.get("locations") or []

        result.update({
            "success": True,
            "doi_match": (
                metadata.get("doi", "").lower()
                == f"https://doi.org/{doi}".lower()
            ),
            "title_available": bool(metadata.get("title")),
            "authors_available": bool(metadata.get("authorships")),
            "year_available": bool(metadata.get("publication_year")),
            "publication_outlet_available": bool(source.get("display_name")),
            "type_available": bool(metadata.get("type")),
            "abstract_available": bool(metadata.get("abstract_inverted_index")),
            "publisher": source.get("host_organization_name"),
            "open_access": open_access.get("is_oa"),
            "oa_status": open_access.get("oa_status"),
            "published_pdf_available": any(
                location.get("version") == "publishedVersion"
                and location.get("pdf_url")
                for location in locations
            ),
            "preprint_identified": any(
                (location.get("raw_type") or "").lower()
                in ["preprint", "posted-content"]
                and location.get("version") == "submittedVersion"
                for location in locations
            )
        })

    except requests.RequestException as error:
        result["error"] = str(error)

    results.append(result)

    time.sleep(1)

# Save results to CSV.
output_path = directory / "openalex_results.csv"

with output_path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nResults saved to: {output_path}")