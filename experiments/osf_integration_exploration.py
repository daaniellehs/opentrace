"""Test automatic OSF research output discovery."""

import asyncio
from pprint import pprint

import httpx

from app.services.osf import discover_outputs


URLS = [
    "https://osf.io/9y26z",
    "https://osf.io/kqtue",
    "https://osf.io/6qbtr",
    "https://osf.io/yvfq5",
]


async def main():
    """Discover research outputs from known OSF resources."""

    async with httpx.AsyncClient() as client:

        results, warnings = await discover_outputs(URLS, client)

        print("\n--- IDENTIFIED OUTPUTS ---")
        pprint(results)

        print("\n--- WARNINGS ---")
        pprint(warnings)


if __name__ == "__main__":
    asyncio.run(main())