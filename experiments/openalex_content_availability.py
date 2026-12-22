"""Investigate manuscript availability through OpenAlex."""

import time

import requests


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
    "10.1002/zaac.201400141",
]

results = []

# Retrieve manuscript availability metadata.
for doi in DOIS:
    url = f"https://api.openalex.org/works/https://doi.org/{doi}"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        metadata = response.json()
        content = metadata.get("has_content") or {}
        access = metadata.get("open_access") or {}

        result = {
            "doi": doi,
            "oa": access.get("oa_status"),
            "xml": content.get("grobid_xml"),
            "pdf": content.get("pdf"),
        }

        results.append(result)
        print(result)

    except requests.RequestException as error:
        print(doi, error)

    time.sleep(0.3)


# Summarize reported manuscript availability.
print("\n--- SUMMARY ---")
print("Publications:", len(DOIS))
print("Successful requests:", len(results))
print("XML available:", sum(r["xml"] is True for r in results))
print("PDF available:", sum(r["pdf"] is True for r in results))
print(
    "PDF only:",
    sum(r["pdf"] is True and r["xml"] is False for r in results),
)
print(
    "Neither available:",
    sum(r["pdf"] is False and r["xml"] is False for r in results),
)