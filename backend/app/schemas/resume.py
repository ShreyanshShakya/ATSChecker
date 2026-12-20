from pydantic import BaseModel, Field


class Section(BaseModel):
    name: str
    text: str


class Diagnostic(BaseModel):
    code: str
    severity: str
    message: str


class ResumeParseResponse(BaseModel):
    document_id: str
    file_type: str
    extracted_text: str
    sections: list[Section]
    page_count: int | None = None
    diagnostics: list[Diagnostic] = Field(default_factory=list)
