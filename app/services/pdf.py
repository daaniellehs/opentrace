"""Validate PDF content and extract manuscript text in memory."""

from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError


# Limit PDF processing to 20 MB.
MAX_PDF_SIZE = 20 * 1024 * 1024


class InvalidPDFError(Exception):
    """The retrieved document is not a usable PDF."""


class PDFExtractionError(Exception):
    """Text could not be extracted from the PDF."""


def extract_pdf_text(content: bytes) -> str:
    """Validate PDF content and extract readable text."""

    # Reject empty or oversized documents.
    if not content or len(content) > MAX_PDF_SIZE:
        raise InvalidPDFError("Invalid PDF size.")

    # Verify the PDF file signature.
    if not content.startswith(b"%PDF-"):
        raise InvalidPDFError("The retrieved document is not a PDF.")

    try:
        # Open the PDF directly in memory.
        reader = PdfReader(BytesIO(content))

        if reader.is_encrypted:
            raise InvalidPDFError("The PDF is encrypted.")

        # Extract text from each page.
        pages = []

        for page in reader.pages:
            text = page.extract_text()

            if text:
                pages.append(text)

        manuscript_text = "\n".join(pages).strip()

        # Reject documents without extractable text.
        if not manuscript_text:
            raise PDFExtractionError("No readable text was extracted.")

        return manuscript_text

    except (PyPdfError, ValueError, OSError) as error:
        raise PDFExtractionError("Unable to process PDF.") from error