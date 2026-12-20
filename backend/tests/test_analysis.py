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


def test_image_only_resume_can_receive_a_readability_result() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "",
            "sections": {},
            "document_diagnostics": [
                {"code": "NO_EXTRACTABLE_TEXT", "severity": "warning", "message": "No selectable text."}
            ],
        },
        job_description="We seek a curious and motivated teammate with strong collaboration skills.",
    )
    result = analyze(request)
    assert result.readability.score == 0
    assert result.alignment.score is None


def test_content_quality_requires_measurement_evidence_not_dates() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "Experience",
            "sections": {
                "experience": (
                    "- Developed an internal tool during 2025 to support daily reporting workflows.\n"
                    "- Improved reporting latency by 35% through automated data processing."
                )
            },
        },
        job_description="Build tools and collaborate with the engineering team in this role.",
    )
    result = analyze(request)
    assert result.content_quality.bullets_analyzed == 2
    assert result.content_quality.quantified_bullets == 1


def test_repeated_jd_skill_uses_highest_requirement_priority_once() -> None:
    request = AnalysisRequest(
        resume={"extracted_text": "Python and Docker experience", "sections": {"skills": "Python, Docker"}},
        job_description=(
            "Python is a preferred skill. "
            "Must have experience with Python and Docker."
        ),
    )
    result = analyze(request)
    python = [item for item in result.requirements if item.text == "python"]
    assert len(python) == 1
    assert python[0].importance == "required"
    assert sum(item.requirement.text == "python" for item in result.matches) == 1


def test_alias_match_requires_explicit_resume_evidence() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "Databases: Postgres",
            "sections": {"skills": "Databases: Postgres"},
        },
        job_description="PostgreSQL is required for this position and will be used daily.",
    )
    result = analyze(request)
    postgres = next(item for item in result.matches if item.requirement.text == "postgresql")
    assert postgres.status == "matched"
    assert postgres.match_type == "alias"
    assert postgres.evidence[0].text
