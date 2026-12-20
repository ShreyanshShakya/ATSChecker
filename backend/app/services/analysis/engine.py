from app.schemas.analysis import AnalysisRequest, AnalysisResponse, RequirementMatch, ScoreBreakdown
from app.services.analysis.matching import match_requirement
from app.services.analysis.requirements import extract_requirements


def analyze(request: AnalysisRequest) -> AnalysisResponse:
    requirements = extract_requirements(request.job_description)
    matches: list[RequirementMatch] = []
    for requirement in requirements:
        result = match_requirement(
            requirement.text,
            request.resume.sections,
            request.resume.extracted_text,
        )
        result.requirement = requirement
        matches.append(result)

    weights = {"required": 3.0, "preferred": 1.5, "unspecified": 1.0}
    total_weight = sum(weights[item.importance] for item in requirements)
    matched_weight = sum(
        weights[item.requirement.importance]
        for item in matches if item.status == "matched"
    )
    formula = "matched importance weight / total extracted importance weight * 100"
    if total_weight == 0:
        alignment = ScoreBreakdown(
            score=None, formula=formula, matched_weight=0, total_weight=0,
            excluded_for_review=0,
            reason="No supported skill requirements were extracted from the job description.",
        )
    else:
        alignment = ScoreBreakdown(
            score=round(matched_weight / total_weight * 100, 1),
            formula=formula, matched_weight=matched_weight,
            total_weight=total_weight, excluded_for_review=0,
        )

    findings: list[str] = []
    if len(request.resume.extracted_text.strip()) < 300:
        findings.append("Very little text was extracted; verify that the document is complete and text-based.")
    if not request.resume.sections:
        findings.append("No recognized resume sections were supplied.")
    if not findings:
        findings.append("Basic text and section checks completed; this is not a vendor-specific ATS simulation.")

    return AnalysisResponse(
        requirements=requirements,
        matches=matches,
        alignment=alignment,
        readability_findings=findings,
        limitations=[
            "This is a heuristic assessment, not a score from an employer's ATS.",
            "Only a bounded skill vocabulary is detected in this initial version.",
            "Absence of a term in the resume is not proof that the candidate lacks the skill.",
            "Semantic equivalence and experience-level fit are not evaluated in this version.",
        ],
    )
