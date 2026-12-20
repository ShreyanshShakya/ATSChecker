from app.schemas.analysis import AnalysisRequest, AnalysisResponse, RequirementMatch, ScoreBreakdown
from app.services.analysis.content_quality import analyze_content_quality
from app.services.analysis.matching import match_requirement
from app.services.analysis.readability import assess_readability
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

    readability = assess_readability(request.resume)
    content_quality = analyze_content_quality(request.resume)
    readability_findings = [item.message for item in readability.findings]
    if not readability_findings:
        readability_findings.append("No configured parsing-risk heuristics were triggered.")

    return AnalysisResponse(
        requirements=requirements,
        matches=matches,
        alignment=alignment,
        readability=readability,
        content_quality=content_quality,
        readability_findings=readability_findings,
        limitations=[
            "The job-alignment and readability scores are independent heuristics, not scores from an employer's ATS.",
            "Only a bounded skill vocabulary is detected; unsupported requirements may not appear in the match report.",
            "Absence of a term in the resume is not proof that the candidate lacks the skill.",
            "Semantic equivalence and experience-level fit are not evaluated in this version.",
            "Content quality checks identify writing signals; they do not judge the truth or impact of a candidate's achievements.",
        ],
    )
