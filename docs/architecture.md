# Architecture

DocIntel Lite is intentionally split into a small extraction pipeline and an output contract.

## Processing flow

1. The CLI or optional HTTP API receives a PDF path or upload.
2. The extractor opens the PDF with PyMuPDF and extracts embedded page text.
3. When OCR is enabled and a page has fewer than the configured minimum text characters, that page is rendered and passed to Tesseract through pytesseract.
4. Page-level results are validated with Pydantic.
5. A document-level model checks page ordering and aggregate counts.
6. The CLI serializes the model to JSON; the API returns the same JSON-compatible structure.

## Main modules

- `extractor.py`: PDF lifecycle, native text extraction, optional OCR, and processing errors.
- `models.py`: strict document and page response contracts.
- `cli.py`: Typer command-line interface.
- `api.py`: optional FastAPI upload interface.

## Extension points

Potential future extensions include layout-aware extraction, table extraction, file size and page-count limits, asynchronous processing, custom extraction schemas, and structured field extraction. These are not included in the current starter.
