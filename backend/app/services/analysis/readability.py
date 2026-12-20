from app.schemas.analysis import ReadabilityReport, ResumeInput
from app.schemas.resume import Diagnostic

PENALTIES = {
    "POSSIBLE_MULTI_COLUMN_LAYOUT": 15,
    "REPEATED_HEADER_OR_FOOTER": 5,
    "SMALL_TEXT_PRESENT": 4,
    "TABLE_LAYOUT_PRESENT": 10,
    "INLINE_IMAGES_PRESENT": 5,
    "HEADER_FOOTER_CONTENT_PRESENT": 5,
    "NO_STANDARD_SECTIONS": 8,
}


def assess_readability(resume: ResumeInput) -> ReadabilityReport:
    findings = list(resume.document_diagnostics)
    codes = {finding.code for finding in findings}
    penalty = sum(PENALTIES.get(code, 0) for code in codes)

    if len(resume.extracted_text.strip()) < 300:
        findings.append(Diagnostic(
            code="LOW_EXTRACTED_TEXT_VOLUME",
            severity="warning",
            message=(
                "Fewer than 300 characters were extracted. Check whether the document is "
                "complete and whether important content is stored as images."
            ),
        ))
        if "LOW_EXTRACTED_TEXT_VOLUME" not in codes:
            penalty += 10

    if not resume.sections and "NO_STANDARD_SECTIONS" not in codes:
        findings.append(Diagnostic(
            code="NO_RECOGNIZED_SECTIONS",
            severity="warning",
            message=(
                "No standard resume sections were recognized. Use clear headings such as "
                "Experience, Projects, Education, and Skills."
            ),
        ))
        penalty += 8

    if "NO_EXTRACTABLE_TEXT" in codes or not resume.extracted_text.strip():
        score = 0
        penalty = 100
    else:
        score = max(0, 100 - penalty)

    grade = (
        "Good text structure" if score >= 85
        else "Review suggested" if score >= 70
        else "Several parsing risks" if score >= 50
        else "High review priority"
    )
    return ReadabilityReport(
        score=score,
        grade=grade,
        formula="100 minus heuristic parsing-risk penalties, bounded to 0–100",
        penalty_points=min(100, penalty),
        findings=findings,
    )
