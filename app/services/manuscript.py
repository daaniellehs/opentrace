"""Retrieve and extract manuscript text from OpenAlex XML."""

import asyncio
import os
from xml.etree.ElementTree import ParseError

import httpx
from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException
from dotenv import load_dotenv

from app.integrations.openalex_content import ManuscriptError, fetch_xml
from app.schemas.manuscript import Manuscript
# Load local environment variables.
load_dotenv()


def extract_xml_text(content: bytes) -> str:
    """Extract manuscript paragraphs, declarations and linked URLs."""

    # Parse XML and locate the manuscript text.
    root = ElementTree.fromstring(content, forbid_dtd=True)
    document = root.find(".//{*}text")

    if document is None:
        raise ManuscriptError("No manuscript text found.")

    # Exclude bibliographic reference lists.
    for references in document.iterfind(".//{*}listBibl"):
        references.clear()

    paragraphs = []

    # Extract paragraphs throughout the manuscript.
    for paragraph in document.iterfind(".//{*}p"):
        text = " ".join("".join(paragraph.itertext()).split())

        if not text:
            continue

        # Preserve links stored in XML attributes.
        for ref in paragraph.iterfind(".//{*}ref"):
            url = ref.get("target", "")

            if url.startswith(("https://", "http://")) and url not in text:
                text += f" ({url})"

        paragraphs.append(text)

    if not paragraphs:
        raise ManuscriptError(
            "No readable manuscript paragraphs found."
        )

    return "\n\n".join(paragraphs)

async def retrieve_manuscript(metadata: dict) -> Manuscript:
    """Retrieve XML using the original OpenAlex work record."""

    api_key = os.getenv("OPENALEX_API_KEY", "")

    try:
        # Retrieve available manuscript content.
        async with httpx.AsyncClient() as client:
            content = await fetch_xml(metadata, client, api_key)

        if content is None:
            return Manuscript(
                status="unavailable",
                source="OpenAlex"
            )

        # Extract text without blocking other requests.
        text = await asyncio.to_thread(extract_xml_text, content)

        work_id = metadata["id"].rstrip("/").split("/")[-1]

        # Return standardized manuscript content and provenance.
        return Manuscript(
            status="retrieved",
            source="OpenAlex",
            format="xml",
            url=f"https://content.openalex.org/works/{work_id}.grobid-xml",
            text=text,
        )

    except ManuscriptError as error:
        reason = str(error)

    except (ParseError, DefusedXmlException, LookupError, ValueError):
        reason = "The manuscript XML could not be processed safely."

    return Manuscript(
        status="failed",
        source="OpenAlex",
        error=reason
    )