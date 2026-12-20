from pydantic import BaseModel, Field


class ResumeInput(BaseModel):
    extracted_text: str = Field(min_length=1, max_length=100_000)
    sections: dict[str, str] = Field(default_factory=dict)


class AnalysisRequest(BaseModel):
    resume: ResumeInput
    job_description: str = Field(min_length=30, max_length=30_000)


class Requirement(BaseModel):
    text: str
    category: str
    importance: str
    source_excerpt: str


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


class AnalysisResponse(BaseModel):
    requirements: list[Requirement]
    matches: list[RequirementMatch]
    alignment: ScoreBreakdown
    readability_findings: list[str]
    limitations: list[str]
