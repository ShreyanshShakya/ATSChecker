from app.schemas.analysis import AnalysisRequest
from app.services.analysis.engine import analyze


def test_analysis_returns_evidence_for_exact_match() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "SKILLS\nPython, SQL\nPROJECTS\nBuilt a Python API.",
            "sections": {"skills": "Python, SQL", "projects": "Built a Python API."},
        },
        job_description="Required: Python. Preferred: Docker. Experience with SQL.",
    )
    result = analyze(request)
    assert result.alignment.score is not None
    python = next(item for item in result.matches if item.requirement.text == "python")
    assert python.status == "matched"
    assert python.evidence
    docker = next(item for item in result.matches if item.requirement.text == "docker")
    assert docker.status == "not_found_in_resume"


def test_empty_supported_requirements_returns_null_score() -> None:
    request = AnalysisRequest(
        resume={"extracted_text": "A sufficiently long resume body.", "sections": {}},
        job_description="We are seeking a curious and motivated teammate for this role.",
    )
    result = analyze(request)
    assert result.alignment.score is None
    assert result.alignment.total_weight == 0
