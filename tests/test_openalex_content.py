"""Test manuscript retrieval without contacting OpenAlex."""

import asyncio

import httpx
import pytest

from app.integrations.openalex_content import (
    ManuscriptError,
    fetch_xml
)


def test_xml_download():
    """Retrieve XML when manuscript content is available."""

    async def run():

        # Simulate a successful OpenAlex response.
        def respond(request):
            return httpx.Response(
                200,
                headers={"Content-Type": "application/xml"},
                content=b"<TEI/>"
            )

        metadata = {
            "id": "https://openalex.org/W4393289766",
            "has_content": {"grobid_xml": True}
        }

        transport = httpx.MockTransport(respond)

        async with httpx.AsyncClient(transport=transport) as client:
            result = await fetch_xml(metadata, client, "test")

            assert result == b"<TEI/>"

    asyncio.run(run())


def test_xml_unavailable():
    """Avoid external requests when XML is unavailable."""

    async def run():

        def respond(request):
            pytest.fail("Unexpected external request.")

        metadata = {
            "has_content": {"grobid_xml": False}
        }

        transport = httpx.MockTransport(respond)

        async with httpx.AsyncClient(transport=transport) as client:
            result = await fetch_xml(metadata, client, "test")

            assert result is None

    asyncio.run(run())


def test_missing_api_key():
    """Reject retrieval without an API key."""

    async def run():

        metadata = {
            "id": "https://openalex.org/W4393289766",
            "has_content": {"grobid_xml": True}
        }

        async with httpx.AsyncClient() as client:
            with pytest.raises(ManuscriptError):
                await fetch_xml(metadata, client, "")

    asyncio.run(run())


def test_invalid_content_type():
    """Reject HTML returned instead of XML."""

    async def run():

        def respond(request):
            return httpx.Response(
                200,
                headers={"Content-Type": "text/html"},
                content=b"<html>Error</html>"
            )

        metadata = {
            "id": "https://openalex.org/W4393289766",
            "has_content": {"grobid_xml": True}
        }

        transport = httpx.MockTransport(respond)

        async with httpx.AsyncClient(transport=transport) as client:
            with pytest.raises(ManuscriptError):
                await fetch_xml(metadata, client, "test")

    asyncio.run(run())


def test_xml_size_limit():
    """Reject manuscripts exceeding the configured size limit."""

    async def run():

        def respond(request):
            return httpx.Response(
                200,
                headers={"Content-Type": "application/xml"},
                content=b"<TEI>Large document</TEI>"
            )

        metadata = {
            "id": "https://openalex.org/W4393289766",
            "has_content": {"grobid_xml": True}
        }

        transport = httpx.MockTransport(respond)

        async with httpx.AsyncClient(transport=transport) as client:
            with pytest.raises(ManuscriptError):
                await fetch_xml(
                    metadata, client, "test", max_bytes=5
                )

    asyncio.run(run())