import re
from collections import Counter
from typing import Any

import pymupdf
from docx.document import Document as DocxDocument

from app.schemas.resume import Diagnostic


def pdf_layout_diagnostics(document: pymupdf.Document) -> list[Diagnostic]:
    findings: list[Diagnostic] = []
    repeated_edge_text: Counter[str] = Counter()
    suspected_columns = False
    small_text_found = False

    for page_number in range(document.page_count):
        page = document.load_page(page_number)  # type: ignore[no-untyped-call]
        width = page.rect.width
        height = page.rect.height
        blocks = [
            block for block in page.get_text("blocks")
            if len(block) >= 7 and int(block[6]) == 0 and str(block[4]).strip()
        ]
        left = [block for block in blocks if float(block[2]) <= width * 0.47]
        right = [block for block in blocks if float(block[0]) >= width * 0.53]
        if len(left) >= 2 and len(right) >= 2:
            for left_block in left:
                for right_block in right:
                    overlaps_vertically = (
                        float(left_block[1]) < float(right_block[3])
                        and float(right_block[1]) < float(left_block[3])
                    )
                    if overlaps_vertically:
                        suspected_columns = True
                        break
                if suspected_columns:
                    break

        for block in blocks:
            y0, y1, raw_text = float(block[1]), float(block[3]), str(block[4])
            normalized = re.sub(r"\s+", " ", raw_text).strip().lower()
            if normalized and (y1 <= height * 0.10 or y0 >= height * 0.90):
                if len(normalized) <= 120:
                    repeated_edge_text[normalized] += 1

        page_dict: dict[str, Any] = page.get_text("dict")
        for block in page_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = str(span.get("text", "")).strip()
                    size = float(span.get("size", 99))
                    if len(text) >= 15 and size < 8:
                        small_text_found = True
                        break

    if suspected_columns:
        findings.append(Diagnostic(
            code="POSSIBLE_MULTI_COLUMN_LAYOUT",
            severity="warning",
            message=(
                "The PDF appears to contain parallel text columns. Some parsers may read "
                "column content in an unexpected order; review the extracted text preview."
            ),
        ))
    if any(count >= 2 for count in repeated_edge_text.values()):
        findings.append(Diagnostic(
            code="REPEATED_HEADER_OR_FOOTER",
            severity="info",
            message=(
                "Repeated text was detected near page edges. Keep essential contact details "
                "in the main document body as well."
            ),
        ))
    if small_text_found:
        findings.append(Diagnostic(
            code="SMALL_TEXT_PRESENT",
            severity="info",
            message=(
                "Some text appears smaller than 8 pt. Confirm that essential details remain "
                "readable when the resume is viewed or printed."
            ),
        ))
    return findings


def docx_layout_diagnostics(document: DocxDocument) -> list[Diagnostic]:
    findings: list[Diagnostic] = []
    if document.tables:
        findings.append(Diagnostic(
            code="TABLE_LAYOUT_PRESENT",
            severity="warning",
            message=(
                "The DOCX contains tables. Their cell text is extracted, but the flattened "
                "text order may differ from the visual layout."
            ),
        ))
    if document.inline_shapes:
        findings.append(Diagnostic(
            code="INLINE_IMAGES_PRESENT",
            severity="info",
            message=(
                "The DOCX contains inline images. Their contents are not OCR-processed; "
                "avoid placing essential text only inside images."
            ),
        ))

    edge_text: list[str] = []
    for section in document.sections:
        edge_text.extend(p.text.strip() for p in section.header.paragraphs if p.text.strip())
        edge_text.extend(p.text.strip() for p in section.footer.paragraphs if p.text.strip())
    if edge_text:
        findings.append(Diagnostic(
            code="HEADER_FOOTER_CONTENT_PRESENT",
            severity="info",
            message=(
                "The DOCX contains header or footer text. Confirm essential contact details "
                "also appear in the main document body."
            ),
        ))
    return findings
