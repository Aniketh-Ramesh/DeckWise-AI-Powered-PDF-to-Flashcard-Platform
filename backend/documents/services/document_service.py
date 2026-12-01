import logging

from documents.models import Document
from .pdf_service import extract_pdf_pages, PDFExtractionError


logger = logging.getLogger(__name__)


def process_document(document):

    document.status = Document.Status.PROCESSING
    document.error_message = ""
    document.extracted_pages = []
    document.save()

    try:
        with document.file.open("rb") as file:
            pages = extract_pdf_pages(file)

        document.extracted_pages = pages
        document.status = Document.Status.COMPLETED
        document.save()

    except PDFExtractionError as exc:
        document.status = Document.Status.FAILED
        document.error_message = str(exc)
        document.save()

    except Exception:
        logger.exception(
            "Document processing failed: %s",
            document.id
        )

        document.status = Document.Status.FAILED
        document.error_message = "Document processing failed."
        document.save()

    return document