import requests
import csv
import time
from pathlib import Path
from urllib.parse import urlparse

directory = Path(__file__).resolve().parent

dois = (directory / "sample_dois.txt").read_text(
    encoding="utf-8"
).splitlines()

results = []
blocked_hosts = set()

for doi in dois:
    doi = doi.strip()

    if not doi:
        continue

    print(f"Testing: {doi}")

    result = {
        "doi": doi,
        "pdf_url": None,
        "final_url": None,
        "status_code": None,
        "content_type": None,
        "pdf_header_detected": False,
        "error": None
    }

    try:
        # Retrieve OpenAlex metadata.
        url = f"https://api.openalex.org/works/https://doi.org/{doi}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        metadata = response.json()

        # Identify PDF links to the published version.
        pdf_links = [
            location["pdf_url"]
            for location in metadata.get("locations", [])
            if location.get("version") == "publishedVersion"
            and location.get("pdf_url")
        ]

        if pdf_links:
            pdf_url = pdf_links[0]
            result["pdf_url"] = pdf_url

            host = urlparse(pdf_url).hostname

            if host in blocked_hosts:
                result["error"] = "Source previously blocked or rate limited"

            else:
                # Inspect the response without downloading the entire file.
                with requests.get(
                    pdf_url, timeout=20, stream=True
                ) as pdf_response:

                    result["status_code"] = pdf_response.status_code
                    result["content_type"] = pdf_response.headers.get(
                        "Content-Type"
                    )
                    result["final_url"] = pdf_response.url

                    if pdf_response.status_code in (403, 429):
                        blocked_hosts.add(host)
                        blocked_hosts.add(
                            urlparse(pdf_response.url).hostname
                        )

                    if pdf_response.status_code == 200:
                        preview = next(
                            pdf_response.iter_content(chunk_size=1024),
                            b""
                        )

                        result["pdf_header_detected"] = b"%PDF-" in preview

        else:
            result["error"] = "No published PDF link available"

    except requests.RequestException as error:
        result["error"] = str(error)

    results.append(result)
    time.sleep(2)

# Save experimental results.
output_path = directory / "openalex_pdf_results.csv"

with output_path.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nResults saved to: {output_path}")