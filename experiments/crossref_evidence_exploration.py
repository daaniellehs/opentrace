import requests
from pprint import pprint

doi = "10.1016/j.chbr.2024.100410"

url = f"https://api.crossref.org/works/{doi}"

response = requests.get(url, timeout=10)
response.raise_for_status()

metadata = response.json()["message"]

fields = ["license", "relation", "link", "assertion"]

for field in fields:
    print(f"\n--- {field.upper()} ---")
    pprint(metadata.get(field))