# ATSChecker

**An evidence-backed resume and job-description analysis platform.**

ATSChecker evaluates two separate questions:

1. Can a resume document be extracted and interpreted reliably?
2. How closely does the candidate's documented experience align with a specific job description?

It is an independent diagnostic tool, **not** a prediction of any employer's proprietary ATS ranking or hiring decision.

## Current capabilities

- Upload and parse PDF/DOCX resumes.
- Extract text from PDF pages, DOCX paragraphs and tables.
- Detect common resume sections (experience, projects, skills, education, summary and certifications).
- Flag image-only or low-text documents, possible multi-column layouts, tables, small text, and header/footer content.
- Extract a curated technical-skill vocabulary covering common software, data, cloud, and ML tools.
- Classify requirements as required, preferred or unspecified using explicit wording and section-heading context.
- Match explicit skills, conservative aliases, and grouped alternatives; each positive match links to resume evidence.
- Show resume text evidence for each positive match.
- Calculate a transparent, weighted job-alignment estimate, counting clearly labelled vendor/framework example lists as one capability group.
- Calculate an independent document-readability heuristic with visible penalties and findings.
- Inspect Experience and Projects bullets for vague phrasing and detected measurement evidence.
- Preview the exact text extracted from the resume in the browser.
- Download the structured analysis as JSON.
- Process uploaded files transiently; no resume storage or database is used in this initial version.

## Run with Docker

Requirements: Docker Desktop / Docker Engine with the Compose plugin.

```bash
git clone https://github.com/ShreyanshShakya/ATSChecker.git
cd ATSChecker
docker compose up --build
```

Open:

- Web app: http://localhost:3000
- Backend API: http://localhost:8000
- OpenAPI docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Stop the application with `Ctrl+C`, then run `docker compose down`.

## Run locally without Docker

### Backend

Requirements: Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

### Frontend

In a second terminal:

```bash
cd frontend
npm install
# Copy .env.local.example to .env.local if you need to change the API URL.
npm run dev
```

The web app expects the API at `http://127.0.0.1:8000/api/v1` by default.

## API workflow

1. `POST /api/v1/resumes/parse` with a multipart PDF/DOCX file in field `file`.
2. Review the extracted text and detected sections.
3. `POST /api/v1/analyses` with the extracted resume payload and a job description.
4. Inspect requirements, evidence-backed matches, alignment breakdown, and readability observations.

The parser returns the extracted content to the caller. It does not persist uploaded files.

## Scoring model

The initial job-alignment estimate weights matched requirements:

| Requirement classification | Weight |
|---|---:|
| Required | 3.0 |
| Preferred | 1.5 |
| Unspecified | 1.0 |

`matched importance weight / total extracted importance weight × 100`

A positive match requires explicit resume evidence or a configured alias. Requirements not found in the document receive no match credit, but this is **not** evidence that the candidate lacks the skill. If no supported requirements are extracted, the score is null rather than misleadingly reported as zero or 100.

The skill vocabulary is curated and still incomplete. Required/Preferred headings now propagate to subsequent requirements, and obvious parenthetical example lists are grouped as alternatives rather than counted as separate vendor requirements. This version does not perform embedding-based semantic similarity, full experience-level assessment, or infer that a candidate has a skill from related context. See [scoring specification](docs/specifications/scoring.md).

## Product and architecture

- [Product specification](docs/specifications/product.md)
- [Architecture overview](docs/architecture/overview.md)
- [API contract](docs/specifications/api.md)
- [Evaluation strategy](docs/evaluation/strategy.md)

## Roadmap

- M0 — repository foundation, architecture and API contracts
- M1 — resume ingestion and structured extraction
- M2 — ATS readability and parsing diagnostics
- M3 — job-description intelligence
- M4 — evidence-backed matching and scoring
- M5 — content quality and safe recommendations
- M6 — richer UI, analysis history and export
- M7 — evaluation, hardening and deployment

## Trust, privacy and limitations

- Resume files are processed for the request and are not saved by the application.
- Do not upload documents you are not authorized to process.
- No resume content is logged intentionally.
- This version uses deterministic rules and a curated, still-incomplete technical capability vocabulary; it is not an LLM-based evaluator.
- Layout checks are heuristics, not guarantees about how Workday, Greenhouse, Lever or another ATS will interpret a particular file.
- No score guarantees parsing success, interview selection or hiring outcomes.
- Always review extracted details and verify that any future recommendations accurately represent your experience.

## License

No license has been added yet. Until one is selected, standard copyright applies.
