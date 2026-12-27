"""Investigate OSF individual file identification."""

import asyncio
from pprint import pprint

import httpx

from app.integrations.http_client import request_with_retries


IDENTIFIERS = ["t83rf", "pgbz4"]


async def main():
    """Investigate potential file and identifier endpoints."""

    async with httpx.AsyncClient() as client:

        for identifier in IDENTIFIERS:

            for endpoint in ["files", "guids"]:

                url = f"https://api.osf.io/v2/{endpoint}/{identifier}/"

                print(f"\n--- {url} ---")

                try:
                    response = await request_with_retries(client, url)

                    print("Status:", response.status_code)

                    if response.status_code == 200:
                        record = response.json().get("data") or {}

                        print("ID:", record.get("id"))
                        print("Type:", record.get("type"))

                        pprint(record.get("attributes"))
                        pprint(record.get("relationships"))

                    elif response.status_code in {403, 429}:
                        return

                except httpx.HTTPError as error:
                    print("Error:", error)


if __name__ == "__main__":
    asyncio.run(main())