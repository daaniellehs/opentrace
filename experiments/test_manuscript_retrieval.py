"""Test manuscript retrieval using a known publication."""

import asyncio

from app.services.manuscript import retrieve_manuscript


metadata = {
    "id": "https://openalex.org/W4393289766",
    "has_content": {
        "grobid_xml": True,
        "pdf": True
    }
}


async def main():
    """Retrieve the manuscript and inspect known evidence."""

    manuscript = await retrieve_manuscript(metadata)

    print("Status:", manuscript.status)
    print("Source:", manuscript.source)
    print("Format:", manuscript.format)
    print("Error:", manuscript.error)

    if manuscript.text:
        text = manuscript.text.lower()

        print("Characters:", len(text))
        print("Preregistration:", "preregistered" in text)
        print("Registration URL:", "osf.io/9y26z" in text)
        print("Project URL:", "osf.io/kqtue" in text)
        print("Data statement:", "data and code are available" in text)


if __name__ == "__main__":
    asyncio.run(main())