from io import BytesIO
from uuid import uuid4

import fitz
from docx import Document

from app.schemas.resume import Diagnostic, ResumeParseResponse, Section
from app.services.parsing.diagnostics import docx_layout_diagnostics, pdf_layout_diagnostics
from app.services.parsing.diagnostics import docx_layout_diagnostics, pdf_layout_diagnostics
from app.services.parsing.sections import detect_sections


def parse_resume(content: bytes, file_type: str) -> ResumeParseResponse:
    page_count: int | None = None
    diagnostics: list[Diagnostic] = []
    try:
        if file_type == "pdf":
            with fitz.open(stream=content, filetype="pdf") as document:
                if document.is_encrypted:
                    raise ValueError("Encrypted PDFs are not supported.")
                page_count = document.page_count
                if page_count == 0:
                    raise ValueError("The PDF contains no pages.")
                extracted = "\n".join(page.get_text("text") for page in document)
                diagnostics.extend(pdf_layout_diagnostics(document))
                diagnostics.extend(pdf_layout_diagnostics(document))
        elif file_type == "docx":
            document = Document(BytesIO(content))
            diagnostics.extend(docx_layout_diagnostics(document))
            paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
            table_rows = [
                " | ".join(cell.text.strip() for cell in row.cells)
                for table in document.tables
                for row in table.rows
            ]
            extracted = "\n".join([*paragraphs, *table_rows])
        else:
            raise ValueError("Unsupported document type.")
    except (fitz.FileDataError, fitz.EmptyFileError) as exc:
        raise ValueError("The PDF is malformed or cannot be read.") from exc
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError("The document could not be parsed.") from exc

    extracted = extracted.strip()
    if not extracted:
        diagnostics.append(Diagnostic(
            code="NO_EXTRACTABLE_TEXT",
            severity="warning",
            message="No selectable text was extracted. This may be a scanned or image-only document.",
        ))
    sections = [Section(name=name, text=body) for name, body in detect_sections(extracted)]
    if not sections and extracted:
        diagnostics.append(Diagnostic(
            code="NO_STANDARD_SECTIONS",
            severity="info",
            message="No recognized section headings were found; review the extracted text.",
        ))
    return ResumeParseResponse(
        document_id=str(uuid4()),
        file_type=file_type,
        extracted_text=extracted,
        sections=sections,
        page_count=page_count,
        diagnostics=diagnostics,
    )
