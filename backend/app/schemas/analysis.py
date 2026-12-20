from pydantic import BaseModel, Field

from app.schemas.resume import Diagnostic


class ResumeInput(BaseModel):
    extracted_text: str = Field(default="", max_length=100_000)
    sections: dict[str, str] = Field(default_factory=dict)
    file_type: str = "unknown"
    page_count: int | None = None
    document_diagnostics: list[Diagnostic] = Field(default_factory=list)


class AnalysisRequest(BaseModel):
    resume: ResumeInput
    job_description: str = Field(min_length=30, max_length=30_000)


class Requirement(BaseModel):
    text: str
    category: str
    importance: str
    source_excerpt: str
    match_terms: list[str] = Field(default_factory=list)


class MatchEvidence(BaseModel):
    section: str
    text: str


class RequirementMatch(BaseModel):
    requirement: Requirement
    status: str
    match_type: str
    evidence: list[MatchEvidence] = Field(default_factory=list)
    explanation: str


class ScoreBreakdown(BaseModel):
    score: float | None
    formula: str
    matched_weight: float
    total_weight: float
    excluded_for_review: int
    reason: str | None = None


class ReadabilityReport(BaseModel):
    score: int
    grade: str
    formula: str
    penalty_points: int
    findings: list[Diagnostic] = Field(default_factory=list)


class WeakBullet(BaseModel):
    text: str
    issue: str


class ContentQualityReport(BaseModel):
    bullets_analyzed: int
    quantified_bullets: int
    quantified_bullet_ratio: float | None
    weak_bullets: list[WeakBullet] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    requirements: list[Requirement]
    matches: list[RequirementMatch]
    alignment: ScoreBreakdown
    readability: ReadabilityReport
    content_quality: ContentQualityReport
    readability_findings: list[str]
    limitations: list[str]
