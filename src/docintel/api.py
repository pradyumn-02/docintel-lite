"""Optional FastAPI interface. Install the api extra to use this module."""

import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile

from .extractor import DocumentProcessingError, extract_pdf

app = FastAPI(title="DocIntel Lite API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Return a simple liveness response."""
    return {"status": "ok"}


@app.post("/v1/extract")
async def extract(
    file: UploadFile = File(...),
    ocr: bool = Query(default=False),
    min_text_chars: int = Query(default=20, ge=0),
    dpi: int = Query(default=200, ge=72),
    language: str = Query(default="eng", min_length=1),
):
    """Accept a PDF upload and return validated extraction JSON."""
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Upload a PDF file")

    content = await file.read()
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Uploaded file does not appear to be a PDF")

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temporary:
            temporary.write(content)
            temp_path = Path(temporary.name)

        result = extract_pdf(
            temp_path,
            ocr=ocr,
            min_text_chars=min_text_chars,
            dpi=dpi,
            language=language,
        )
        response = result.model_dump(mode="json")
        response["source_file"] = Path(file.filename).name
        return response
    except DocumentProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        await file.close()
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
