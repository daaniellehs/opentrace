"""Investigate manuscript retrieval through OpenAlex TEI XML."""

import os
import xml.etree.ElementTree as ET
from getpass import getpass

import requests


# Retrieve credentials without storing them in the script.
api_key = os.getenv("OPENALEX_API_KEY") or getpass("API key: ")

url = "https://content.openalex.org/works/W4393289766.grobid-xml"

response = requests.get(
    url,
    params={"api_key": api_key},
    timeout=20
)

print("Status code:", response.status_code)
print("Content type:", response.headers.get("Content-Type"))

if response.status_code == 200:

    # Parse the XML document.
    root = ET.fromstring(response.content)

    # Remove XML namespaces for easier exploration.
    for element in root.iter():
        element.tag = element.tag.split("}")[-1].lower()

    # Extract manuscript paragraphs.
    paragraphs = [
        "".join(element.itertext())
        for element in root.findall(".//text//p")
    ]

    text = "\n".join(paragraphs)

    print("Paragraphs:", len(paragraphs))
    print("Characters:", len(text))

    # Inspect manuscript section headings.
    print("\n--- HEADINGS ---")

    for heading in root.findall(".//text//head"):
        print("".join(heading.itertext()))

    # Identify potential open science statements.
    keywords = [
        "osf.io",
        "preregist",
        "pre-regist",
        "data availability",
        "github",
        "open data",
        "open materials"
    ]

    print("\n--- POTENTIAL EVIDENCE ---")

    for paragraph in paragraphs:
        if any(word in paragraph.lower() for word in keywords):
            print(paragraph[:500])