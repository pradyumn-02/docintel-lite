from datetime import datetime

import pytest
from pydantic import ValidationError

from docintel.models import DocumentResult, PageResult


def test_page_rejects_invalid_page_number():
    with pytest.raises(ValidationError):
        PageResult(page_number=0, text="x", extraction_method="text", character_count=1)


def test_page_rejects_incorrect_character_count():
    with pytest.raises(ValidationError, match="character_count"):
        PageResult(page_number=1, text="hello", extraction_method="text", character_count=4)


def test_document_requires_timezone_aware_timestamp():
    with pytest.raises(ValidationError):
        DocumentResult(
            source_file="x.pdf",
            processed_at=datetime(2025, 1, 1),
            page_count=0,
            total_characters=0,
            pages=[],
        )


def test_document_page_count_must_match():
    page = PageResult(page_number=1, text="hello", extraction_method="text", character_count=5)
    with pytest.raises(ValidationError, match="page_count"):
        DocumentResult(source_file="x.pdf", page_count=2, total_characters=5, pages=[page])


def test_document_requires_sequential_page_numbers():
    pages = [
        PageResult(page_number=1, text="a", extraction_method="text", character_count=1),
        PageResult(page_number=3, text="b", extraction_method="text", character_count=1),
    ]
    with pytest.raises(ValidationError, match="consecutive"):
        DocumentResult(source_file="x.pdf", page_count=2, total_characters=2, pages=pages)
