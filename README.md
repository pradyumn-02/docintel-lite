# DocIntel Lite

[![Tests](https://github.com/pradyumn-02/docintel-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/pradyumn-02/docintel-lite/actions/workflows/tests.yml)

A lightweight Python toolkit for extracting text from PDFs, optionally applying OCR to scanned pages, and returning schema-validated JSON.

> **Status: early-stage starter (v0.1.0).** OCR requires the Tesseract executable and language data to be installed separately. Layout reconstruction, table extraction, and domain-specific field extraction are not implemented yet.

## Features

- Extract embedded text from searchable PDFs using PyMuPDF.
- Optional OCR fallback for pages with little or no embedded text.
- Validate the document and page output with Pydantic.
- Process files from a command-line interface.
- Optional FastAPI upload endpoint.
- Automated tests and GitHub Actions CI.

## Requirements

- Python 3.10+
- Tesseract OCR (only when OCR is enabled)

## Install

```bash
git clone https://github.com/pradyumn-02/docintel-lite.git
cd docintel-lite
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Install optional features:

```bash
python -m pip install -e ".[api]"   # HTTP API
python -m pip install -e ".[ocr]"   # OCR Python dependencies
python -m pip install -e ".[all]"   # All optional dependencies and dev tools
```

The Python OCR package is not enough by itself: install the Tesseract application and the language packs you need, then ensure the `tesseract` executable is available on your PATH.

## CLI

Extract text from a searchable PDF:

```bash
docintel extract path/to/document.pdf --output output.json
```

Enable OCR for pages with fewer than 20 embedded text characters:

```bash
docintel extract scanned.pdf --ocr --language eng --dpi 250 --output scanned.json
```

Useful options:

- `--min-text-chars`: OCR fallback threshold per page (default: 20).
- `--dpi`: PDF render resolution for OCR (default: 200; minimum: 72).
- `--language`: Tesseract language code (default: `eng`).

## Optional HTTP API

Install the API extra and start the development server:

```bash
python -m pip install -e ".[api]"
uvicorn docintel.api:app --reload
```

Upload a PDF:

```bash
curl -X POST "http://127.0.0.1:8000/v1/extract?ocr=false" \\
  -F "file=@document.pdf"
```

- Health check: `GET /health`
- Extraction: `POST /v1/extract` (multipart field: `file`; optional query parameter: `ocr`)

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

## JSON response

Each document response contains `schema_version`, `source_file`, `processed_at`, `page_count`, `total_characters`, and a `pages` array. Each page contains:

| Field | Description |
|---|---|
| `page_number` | 1-based page index |
| `text` | Extracted page text |
| `extraction_method` | `text`, `ocr`, `text+ocr`, or `empty` |
| `character_count` | Character count of extracted text |

Example (illustrative):

```json
{
  "schema_version": "1.0",
  "source_file": "invoice.pdf",
  "processed_at": "2027-01-01T12:00:00Z",
  "page_count": 1,
  "total_characters": 23,
  "pages": [
    {
      "page_number": 1,
      "text": "Example extracted text",
      "extraction_method": "text",
      "character_count": 23
    }
  ]
}
```

## Development

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest --cov=docintel --cov-report=term-missing
```

## Current limitations

- Password-protected PDFs are not supported.
- Reading order, layout, and table reconstruction are not implemented.
- OCR quality depends on scan quality, resolution, orientation, and installed language data.
- The API currently has no authentication, rate limiting, or upload-size enforcement. Do not expose it publicly without adding appropriate protections.
- Domain-specific fields (for example invoice number, supplier, date, and totals) are not extracted yet.
- The starter has not been independently security-audited or benchmarked on a representative document corpus.

## Roadmap

See [CHANGELOG.md](CHANGELOG.md) for the current release notes and [docs/architecture.md](docs/architecture.md) for design notes. Contributions are welcome; read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Security and privacy

Only process documents you are authorised to handle. Do not upload confidential or personal documents to public issues. Treat extracted text as untrusted input, especially when passing it to downstream language models or business systems.

## License

MIT. See [LICENSE](LICENSE).
