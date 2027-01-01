"""Command-line interface for DocIntel Lite."""

import json
from pathlib import Path

import typer

from .extractor import DocumentProcessingError, extract_pdf

app = typer.Typer(help="Extract PDF text and optionally OCR scanned pages into JSON.")


@app.command()
def extract(
    pdf: Path = typer.Argument(..., exists=True, readable=True, help="Input PDF file"),
    output: Path = typer.Option(Path("output.json"), "--output", "-o", help="JSON output path"),
    ocr: bool = typer.Option(False, "--ocr", help="OCR pages with little embedded text"),
    min_text_chars: int = typer.Option(20, min=0, help="OCR fallback threshold per page"),
    dpi: int = typer.Option(200, min=72, help="Rendering DPI used for OCR"),
    language: str = typer.Option("eng", help="Tesseract language code, e.g. eng"),
) -> None:
    """Extract a PDF to schema-validated JSON."""
    try:
        result = extract_pdf(
            pdf,
            ocr=ocr,
            min_text_chars=min_text_chars,
            dpi=dpi,
            language=language,
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(result.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        typer.echo(f"Extracted {result.page_count} page(s) to {output}")
    except (DocumentProcessingError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc


if __name__ == "__main__":
    app()
