import requests
import time

project_id = "kqtue"
base_url = f"https://api.osf.io/v2/nodes/{project_id}/"

endpoints = {
    "project": base_url,
    "components": base_url + "children/",
    "files": base_url + "files/osfstorage/"
}

for name, url in endpoints.items():

    print(f"\n--- {name.upper()} ---")

    try:
        response = requests.get(url, timeout=20)
        print("Status code:", response.status_code)

        response.raise_for_status()
        result = response.json()
        data = result["data"]

        if isinstance(data, dict):
            attributes = data["attributes"]

            print("Title:", attributes.get("title"))
            print("Public:", attributes.get("public"))
            print("Category:", attributes.get("category"))

        elif isinstance(data, list):
            print("Number of returned items:", len(data))

            for item in data:
                attributes = item["attributes"]

                print({
                    "id": item.get("id"),
                    "title": attributes.get("title"),
                    "name": attributes.get("name"),
                    "category": attributes.get("category"),
                    "kind": attributes.get("kind")
                })

        if (result.get("links") or {}).get("next"):
            print("Additional results available.")

    except requests.RequestException as error:
        print("Request failed:", error)

    time.sleep(2)