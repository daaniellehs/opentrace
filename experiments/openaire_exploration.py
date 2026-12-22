"""Assess OpenAIRE coverage of associated research outputs."""

import csv
import time
from pathlib import Path

import requests


# Reference publications and positive control.
DOIS = [
    "10.1016/j.chbr.2024.100410",
    "10.1080/01691864.2026.2761700",
    "10.1007/s11292-026-09803-y",
    "10.1177/21582440261519012",
    "10.1111/bjop.12700",
    "10.1371/journal.pone.0281086",
    "10.7554/eLife.73430",
    "10.1177/2515245918810225",
    "10.1073/pnas.1708274114",
    "10.1146/annurev-psych-122216-011836",
    "10.1126/science.aac4716",
    "10.1177/0956797611417632",
    "10.1177/14773708261450067",
    "10.1002/zaac.201400141"
]

BASE_URL = "https://api.scholexplorer.openaire.eu/v3/Links"
RESOURCE_TYPES = ["dataset", "software", "other"]
OUTPUT_FILE = Path(__file__).with_name("openaire_results.csv")

results = []
rate_limited = False

for doi in DOIS:
    print(f"\nSearching: {doi}")

    for resource_type in RESOURCE_TYPES:

        # Retrieve research outputs linked to the publication.
        params = {
            "targetPid": doi,
            "sourceType": resource_type
        }

        try:
            response = requests.get(
                BASE_URL,
                params=params,
                timeout=15
            )

            # Stop the experiment if the API rate limit is reached.
            if response.status_code == 429:
                print("Rate limit reached.")
                rate_limited = True
                break

            response.raise_for_status()
            data = response.json()

            links = data.get("result") or []
            total = data.get("totalLinks", 0)

            print(f"{resource_type}: {total}")

            if not links:
                results.append({
                    "publication_doi": doi,
                    "resource_type": resource_type,
                    "status": "No links found"
                })

            # Extract resource metadata and relationship semantics.
            for link in links:
                resource = link.get("source") or {}
                relationship = link.get("RelationshipType") or {}
                identifiers = resource.get("Identifier") or []

                # Retrieve the associated research output DOI.
                output_doi = next(
                    (
                        item.get("ID")
                        for item in identifiers
                        if item.get("IDScheme", "").lower() == "doi"
                    ),
                    None
                )

                results.append({
                    "publication_doi": doi,
                    "resource_type": resource_type,
                    "resource_subtype": resource.get("subType"),
                    "title": resource.get("Title"),
                    "output_doi": output_doi,
                    "relationship": relationship.get("Name"),
                    "relationship_subtype": relationship.get("SubType"),
                    "total_links": total,
                    "additional_pages": data.get("totalPages", 0) > 1,
                    "status": "Retrieved"
                })

        except (requests.RequestException, ValueError) as error:
            print(f"Error: {error}")

            results.append({
                "publication_doi": doi,
                "resource_type": resource_type,
                "status": "Request failed",
                "error": str(error)
            })

        time.sleep(1)

    if rate_limited:
        break


# Export experimental results for methodological evaluation.
fields = [
    "publication_doi",
    "resource_type",
    "resource_subtype",
    "title",
    "output_doi",
    "relationship",
    "relationship_subtype",
    "total_links",
    "additional_pages",
    "status",
    "error"
]

with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("\nResults saved:", OUTPUT_FILE)