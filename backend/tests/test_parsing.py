from io import BytesIO

import pymupdf
from docx import Document

from app.services.parsing.service import parse_resume


def test_parse_pdf_and_detect_sections() -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "Candidate\n\nSKILLS\nPython, SQL\n\nEDUCATION\nB.Tech")
    content = document.tobytes()
    document.close()
    result = parse_resume(content, "pdf")
    assert result.file_type == "pdf"
    assert result.page_count == 1
    assert "Python" in result.extracted_text
    assert {section.name for section in result.sections} == {"skills", "education"}


def test_parse_docx_including_table_text() -> None:
    document = Document()
    document.add_paragraph("EXPERIENCE")
    document.add_paragraph("Built services with Python.")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Skills"
    table.cell(0, 1).text = "SQL"
    buffer = BytesIO()
    document.save(buffer)
    result = parse_resume(buffer.getvalue(), "docx")
    assert "Python" in result.extracted_text
    assert "SQL" in result.extracted_text
    assert any(item.code == "TABLE_LAYOUT_PRESENT" for item in result.diagnostics)


def test_image_only_pdf_returns_diagnostic() -> None:
    document = pymupdf.open()
    document.new_page()
    content = document.tobytes()
    document.close()
    result = parse_resume(content, "pdf")
    assert any(item.code == "NO_EXTRACTABLE_TEXT" for item in result.diagnostics)


def test_invalid_pdf_rejected() -> None:
    try:
        parse_resume(b"not a pdf", "pdf")
    except ValueError as exc:
        assert "malformed" in str(exc).lower()
    else:
        raise AssertionError("Expected invalid PDF to be rejected.")


def test_pdf_parallel_columns_are_flagged_as_a_potential_risk() -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((50, 60), "Left column first item")
    page.insert_text((50, 90), "Left column second item")
    page.insert_text((340, 60), "Right column first item")
    page.insert_text((340, 90), "Right column second item")
    content = document.tobytes()
    document.close()

    result = parse_resume(content, "pdf")
    assert any(
        item.code == "POSSIBLE_MULTI_COLUMN_LAYOUT" for item in result.diagnostics
    )
