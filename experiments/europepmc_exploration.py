import requests
import csv
import time
import xml.etree.ElementTree as ET
from pathlib import Path

directory = Path(__file__).resolve().parent

dois = (directory / "sample_dois.txt").read_text(
    encoding="utf-8"
).splitlines()

base_url = "https://www.ebi.ac.uk/europepmc/webservices/rest"

results = []

for doi in dois:

    doi = doi.strip()

    if not doi:
        continue

    print(f"\nTesting: {doi}")

    result = {
        "doi": doi,
        "record_found": False,
        "abstract_available": False,
        "pmcid": None,
        "xml_status_code": None,
        "xml_retrieved": False,
        "body_available": False,
        "body_characters": 0,
        "error": None
    }

    try:
        # Search for the publication using its DOI.
        response = requests.get(
            f"{base_url}/search",
            params={
                "query": f'DOI:"{doi}"',
                "format": "json",
                "resultType": "core"
            },
            timeout=15
        )

        response.raise_for_status()

        records = response.json()["resultList"]["result"]

        # Retain exact DOI matches.
        matches = [
            record for record in records
            if (record.get("doi") or "").lower() == doi.lower()
        ]

        if matches:
            result["record_found"] = True

            # Prefer a record with a PMCID.
            record = next(
                (r for r in matches if r.get("pmcid")),
                matches[0]
            )

            result["abstract_available"] = bool(
                record.get("abstractText")
            )

            pmcid = record.get("pmcid")
            result["pmcid"] = pmcid

            if pmcid:
                time.sleep(1)

                # Request the full-text XML.
                xml_response = requests.get(
                    f"{base_url}/{pmcid}/fullTextXML",
                    timeout=20
                )

                result["xml_status_code"] = xml_response.status_code

                xml_response.raise_for_status()

                # Parse and inspect the XML.
                root = ET.fromstring(xml_response.content)
                result["xml_retrieved"] = True

                body = root.find(".//body")

                if body is not None:
                    text = " ".join(body.itertext())

                    result["body_available"] = bool(text.strip())
                    result["body_characters"] = len(text)

                    # Print manuscript section headings.
                    headings = body.findall(".//sec/title")

                    print("Section headings:")

                    for heading in headings:
                        print(" -", "".join(heading.itertext()))

            else:
                result["error"] = "No PMCID available"

        else:
            result["error"] = "No matching publication found"

    except (requests.RequestException, ET.ParseError) as error:
        result["error"] = str(error)

    results.append(result)
    time.sleep(2)

# Save results.
output_path = directory / "europepmc_results.csv"

with output_path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nResults saved to: {output_path}")