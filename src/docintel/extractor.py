"""PDF text extraction with optional OCR fallback for scanned pages."""

from pathlib import Path
from typing import Any

import fitz

from .models import DocumentResult, PageResult


class DocumentProcessingError(RuntimeError):
    """Raised when a PDF cannot be opened or processed."""


def _ocr_page(page: Any, *, dpi: int, language: str) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise DocumentProcessingError(
            "OCR dependencies are missing. Install them with: pip install '.[ocr]'"
        ) from exc

    try:
        pixmap = page.get_pixmap(dpi=dpi, alpha=False)
        image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
        return pytesseract.image_to_string(image, lang=language).strip()
    except Exception as exc:
        raise DocumentProcessingError(
            "OCR failed. Check that Tesseract and the requested language data are installed."
        ) from exc


def extract_pdf(
    pdf_path: str | Path,
    *,
    ocr: bool = False,
    min_text_chars: int = 20,
    dpi: int = 200,
    language: str = "eng",
) -> DocumentResult:
    """Extract each page's text and optionally OCR pages below the text threshold."""
    path = Path(pdf_path)
    if not path.is_file():
        raise DocumentProcessingError(f"PDF file does not exist: {path}")
    if path.suffix.lower() != ".pdf":
        raise DocumentProcessingError("Input must be a .pdf file")
    if min_text_chars < 0:
        raise ValueError("min_text_chars must be >= 0")
    if dpi < 72:
        raise ValueError("dpi must be >= 72")

    try:
        document = fitz.open(path)
    except Exception as exc:
        raise DocumentProcessingError("Could not open PDF. It may be corrupt or encrypted.") from exc

    results: list[PageResult] = []
    try:
        if document.needs_pass:
            raise DocumentProcessingError("Encrypted PDFs are not supported in this version.")

        for index, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            method = "text" if text else "empty"

            if ocr and len(text) < min_text_chars:
                ocr_text = _ocr_page(page, dpi=dpi, language=language)
                if ocr_text:
                    text = f"{text}\n\n{ocr_text}" if text else ocr_text
                    method = "text+ocr" if method == "text" else "ocr"

            results.append(
                PageResult(
                    page_number=index,
                    text=text,
                    extraction_method=method,
                    character_count=len(text),
                )
            )
    except DocumentProcessingError:
        raise
    except Exception as exc:
        raise DocumentProcessingError("An unexpected error occurred while processing the PDF.") from exc
    finally:
        document.close()

    return DocumentResult(
        source_file=path.name,
        page_count=len(results),
        total_characters=sum(item.character_count for item in results),
        pages=results,
    )
