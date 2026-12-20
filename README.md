# ATSChecker

An evidence-backed resume analysis platform for job seekers.

ATSChecker evaluates two separate questions:
1. Can a document be extracted and interpreted reliably?
2. How closely does the candidate's documented experience align with a specific job description?

It is **not** a prediction of any employer's proprietary ATS ranking or hiring decision.

## Current status

**Milestone M0 — foundation and M1 — first analysis vertical** are being established.

The first vertical focuses on reliable PDF/DOCX ingestion, structured resume extraction, job-description requirements, deterministic matching, explainable scoring, and actionable findings. The interface and later capabilities will build on these stable contracts.

## Product principles

- Evidence before score: every match and finding should point to source text or a documented deterministic rule.
- Separate document readability from job relevance.
- Missing evidence means `not_found_in_resume`, not proof that a candidate lacks the skill.
- Deterministic core: LLMs must not invent scores, skills, experience, or metrics.
- Privacy by design: documents are processed transiently by default and are not logged.
- Honest limitations: compatibility checks are heuristics, not guarantees about third-party ATS products.

## Planned technology

- Backend: Python, FastAPI, Pydantic
- Parsing: PyMuPDF and python-docx
- Matching: normalized exact matching plus configurable semantic matching
- Persistence: initially minimal; document contents are not retained by default
- Frontend: Next.js / TypeScript in a subsequent milestone
- Quality: pytest, Ruff, mypy, GitHub Actions, Docker

## Local development

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/health

## API workflow

1. `POST /api/v1/resumes/parse` with a PDF or DOCX file.
2. `POST /api/v1/analyses` with the extracted resume payload and a job description.
3. Inspect the structured analysis: requirements, evidence-backed matches, independent readability findings, and score breakdown.

The parser endpoint returns extracted content to the caller; the application does not persist uploaded documents.

## Repository layout

```text
backend/
  app/
    api/            HTTP routes and dependencies
    core/           configuration and errors
    schemas/         versioned request/response contracts
    services/
      parsing/      PDF/DOCX extraction and section detection
      analysis/     requirement extraction, matching and scoring
  tests/
docs/
  specifications/
  architecture/
evaluation/
  fixtures/
.github/workflows/
```

## Roadmap

- M0: repository foundation, architecture and API contracts
- M1: robust resume ingestion and structured extraction
- M2: ATS readability and parsing diagnostics
- M3: job description intelligence
- M4: evidence-backed matching and scoring
- M5: content quality and safe recommendations
- M6: user interface, history and export
- M7: evaluation, hardening and deployment

See [architecture](docs/architecture/overview.md) and [product specification](docs/specifications/product.md).

## Disclaimer

ATSChecker provides an independent heuristic assessment. Different employers configure their recruitment systems differently. No score can guarantee parsing success, interview selection, or hiring outcomes.
