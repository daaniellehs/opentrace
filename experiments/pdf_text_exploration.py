
import requests
import csv
import time
from pathlib import Path
from io import BytesIO
from pypdf import PdfReader

directory = Path(__file__).resolve().parent

# Read results from the previous experiment.
with (directory / "openalex_pdf_results.csv").open(
    encoding="utf-8"
) as file:
    publications = list(csv.DictReader(file))

for publication in publications:

    # Only test previously successful PDF responses.
    if publication["pdf_header_detected"] != "True":
        continue

    doi = publication["doi"]
    url = publication["pdf_url"]

    print(f"\n--- {doi} ---")

    try:
        # Retrieve the PDF.
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # Read the PDF directly from memory.
        reader = PdfReader(BytesIO(response.content))

        # Extract text from all pages.
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        print("Number of pages:", len(reader.pages))
        print("Extracted characters:", len(text))

        print("\nText preview:")
        print(text[:1000])

        # Identify potentially relevant passages.
        keywords = [
            "preregistration",
            "preregistered",
            "registered report",
            "pre-registration",
            "data availability",
            "code availability",
            "research materials",
            "osf.io",
            "github.com",
            "zenodo"
        ]

        print("\nKeyword occurrences:")

        for keyword in keywords:
            count = text.lower().count(keyword)
            print(f"{keyword}: {count}")

    except Exception as error:
        print("Retrieval or extraction failed:", error)

    time.sleep(2)