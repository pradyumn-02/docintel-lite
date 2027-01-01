import fitz
import pytest

from docintel.extractor import DocumentProcessingError, extract_pdf


def test_extracts_searchable_pdf_text(tmp_path):
    path = tmp_path / "sample.pdf"
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "DocIntel extraction test text")
    document.save(path)
    document.close()

    result = extract_pdf(path)
    assert result.page_count == 1
    assert "DocIntel extraction test text" in result.pages[0].text
    assert result.pages[0].extraction_method == "text"


def test_extracts_multiple_pages_and_preserves_order(tmp_path):
    path = tmp_path / "multi.pdf"
    document = fitz.open()
    for content in ("first page", "second page"):
        page = document.new_page()
        page.insert_text((72, 72), content)
    document.save(path)
    document.close()

    result = extract_pdf(path)
    assert [page.page_number for page in result.pages] == [1, 2]
    assert result.total_characters == sum(page.character_count for page in result.pages)


def test_rejects_non_pdf_input(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("not a pdf")
    with pytest.raises(DocumentProcessingError, match="\.pdf"):
        extract_pdf(path)


def test_rejects_missing_file(tmp_path):
    with pytest.raises(DocumentProcessingError, match="does not exist"):
        extract_pdf(tmp_path / "missing.pdf")


def test_rejects_invalid_ocr_parameters(tmp_path):
    path = tmp_path / "sample.pdf"
    document = fitz.open()
    document.new_page()
    document.save(path)
    document.close()

    with pytest.raises(ValueError, match="min_text_chars"):
        extract_pdf(path, min_text_chars=-1)
    with pytest.raises(ValueError, match="dpi"):
        extract_pdf(path, dpi=50)
