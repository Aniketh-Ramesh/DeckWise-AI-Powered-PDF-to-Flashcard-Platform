import pdfplumber


class PDFExtractionError(Exception):
    pass


def extract_pdf_pages(file):
    extracted_pages = []

    try:
        with pdfplumber.open(file) as pdf:

            for page_number, page in enumerate(
                pdf.pages, start=1
            ):
                text = page.extract_text() or ""

                cleaned_text = text.strip()

                extracted_pages.append({
                    "page": page_number,
                    "text": cleaned_text
                })

    except Exception as exc:
        raise PDFExtractionError(
            "Unable to read the PDF."
        ) from exc

    if not any(page["text"] for page in extracted_pages):
        raise PDFExtractionError(
            "No extractable text found in the PDF."
        )

    return extracted_pages