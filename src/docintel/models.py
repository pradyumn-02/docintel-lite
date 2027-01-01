"""Validated response models for extracted documents."""

from datetime import datetime, timezone  # noqa: I001
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


ExtractionMethod = Literal["text", "ocr", "text+ocr", "empty"]


class PageResult(BaseModel):
    """Validated extraction result for one PDF page."""

    model_config = ConfigDict(extra="forbid")

    page_number: int = Field(ge=1)
    text: str
    extraction_method: ExtractionMethod
    character_count: int = Field(ge=0)

    @model_validator(mode="after")
    def character_count_matches_text(self):
        if self.character_count != len(self.text):
            raise ValueError("character_count must match the length of text")
        if self.extraction_method == "empty" and self.text:
            raise ValueError("empty extraction method requires empty text")
        if self.extraction_method != "empty" and not self.text:
            raise ValueError("non-empty extraction method requires text")
        return self


class DocumentResult(BaseModel):
    """Validated document-level response."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = "1.0"
    source_file: str
    processed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    page_count: int = Field(ge=0)
    total_characters: int = Field(ge=0)
    pages: list[PageResult]

    @field_validator("processed_at")
    @classmethod
    def timestamp_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("processed_at must include a timezone")
        return value

    @model_validator(mode="after")
    def counts_match_pages(self):
        if self.page_count != len(self.pages):
            raise ValueError("page_count must equal the number of pages")
        expected_characters = sum(page.character_count for page in self.pages)
        if self.total_characters != expected_characters:
            raise ValueError("total_characters must equal the sum of page character counts")
        expected_numbers = list(range(1, self.page_count + 1))
        actual_numbers = [page.page_number for page in self.pages]
        if actual_numbers != expected_numbers:
            raise ValueError("page numbers must be consecutive and start at 1")
        return self
