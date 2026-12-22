"""Test manuscript XML extraction and error handling."""

import pytest
from defusedxml.common import DefusedXmlException

from app.integrations.openalex_content import ManuscriptError
from app.services.manuscript import extract_xml_text


def test_extract_manuscript_text():
    """Extract paragraphs from the manuscript body."""

    xml = b"""
    <TEI>
        <text>
            <body>
                <p>This study was preregistered.</p>
            </body>
        </text>
    </TEI>
    """

    assert extract_xml_text(xml) == "This study was preregistered."


def test_extract_data_availability():
    """Include availability statements outside the body."""

    xml = b"""
    <TEI>
        <text>
            <body>
                <p>Research findings.</p>
            </body>
            <back>
                <div>
                    <p>Data and code are available through OSF.</p>
                </div>
            </back>
        </text>
    </TEI>
    """

    text = extract_xml_text(xml)

    assert "Data and code are available through OSF." in text


def test_preserve_repository_links():
    """Preserve URLs stored in XML attributes."""

    xml = b"""
    <TEI>
        <text>
            <body>
                <p>Available on <ref target="https://osf.io/abc12">OSF</ref>.</p>
            </body>
        </text>
    </TEI>
    """

    assert "https://osf.io/abc12" in extract_xml_text(xml)


def test_exclude_references():
    """Exclude bibliographic references from extracted text."""

    xml = b"""
    <TEI>
        <text>
            <body>
                <p>Research findings.</p>
            </body>
            <back>
                <listBibl>
                    <p>Unrelated preregistered research.</p>
                </listBibl>
            </back>
        </text>
    </TEI>
    """

    assert extract_xml_text(xml) == "Research findings."


def test_missing_manuscript_text():
    """Reject XML without a manuscript text element."""

    with pytest.raises(ManuscriptError):
        extract_xml_text(b"<TEI/>")


def test_empty_manuscript():
    """Reject manuscripts without readable paragraphs."""

    with pytest.raises(ManuscriptError):
        extract_xml_text(b"<TEI><text/></TEI>")


def test_reject_unsafe_xml():
    """Reject XML containing document type declarations."""

    xml = b"""
    <!DOCTYPE TEI>
    <TEI><text><body><p>Example</p></body></text></TEI>
    """

    with pytest.raises(DefusedXmlException):
        extract_xml_text(xml)