import requests
from pathlib import Path

doi = "10.1016/j.chbr.2024.100410"

# Retrieve Crossref metadata.
url = f"https://api.crossref.org/works/{doi}"
response = requests.get(url, timeout=10)
response.raise_for_status()

metadata = response.json()["message"]

# Identify XML links.
xml_links = [
    link for link in metadata.get("link", [])
    if link.get("content-type") == "text/xml"
]

# Retrieve the first available XML document.
if xml_links:
    response = requests.get(xml_links[0]["URL"], timeout=10)

    print("Status code:", response.status_code)

    if response.ok:
        output_path = Path(__file__).parent / "sample_article.xml"
        output_path.write_bytes(response.content)

        print("File saved:", output_path)
        print("Response size:", len(response.content), "bytes")

    else:
        print(response.text)

else:
    print("No XML link available.")
    