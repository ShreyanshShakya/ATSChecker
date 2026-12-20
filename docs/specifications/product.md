# Product specification

## Problem

Candidates need to understand whether their resume is readable by document-processing software and how clearly it demonstrates the requirements of a particular role. ATSChecker provides a transparent, evidence-backed diagnostic rather than a fabricated probability of passing an employer's ATS.

## Primary user journey

1. Upload a PDF or DOCX resume.
2. Review the extracted text and detected sections.
3. Paste a job description.
4. Review extracted requirements and their importance.
5. Review exact/semantic matches with resume evidence.
6. Inspect separate document-readability and job-alignment assessments.
7. Apply recommendations manually; no source document is silently overwritten.

## Functional requirements

### Resume ingestion
- Accept PDF and DOCX only; enforce a configurable byte limit.
- Validate extension, declared MIME type and file signature where possible.
- Reject encrypted, malformed, empty, and image-only documents with explicit diagnostics.
- Extract text and retain page/paragraph provenance where available.
- Detect common sections using conservative heading aliases.
- Return a structured representation and extraction warnings.
- Do not persist uploaded files or log extracted personal data.

### Job description analysis
- Normalize and segment supplied text.
- Identify skill/qualification phrases using a transparent phrase dictionary and conservative rules.
- Classify a requirement as required/preferred only when wording supports that interpretation; otherwise use unspecified.
- Keep source excerpts for every extracted requirement.

### Matching
- Normalize case, punctuation and common aliases.
- Exact match first; semantic matching is a later opt-in capability and must be thresholded and evaluated.
- Every positive match must carry evidence.
- Use statuses: matched, partial, not_found_in_resume, and needs_review.
- Never infer that a candidate lacks a skill because it is absent from the document.

### Scoring
- Publish formulas and weights.
- Keep document readability separate from job alignment.
- Return component-level contributions and reasons.
- No generative model may directly produce numeric scores.
- Mark scores as heuristic estimates, not third-party ATS scores.

### Recommendations
- Prioritize actionable improvements.
- Recommendations must be traceable to extracted evidence or missing document evidence.
- Rewrites must preserve facts and metrics; ask the user for missing information rather than inventing it.

## Non-functional requirements
- Stable versioned API schemas.
- Type-checked Python services and automated tests.
- Clear errors for unsupported documents.
- Avoid retaining PII by default.
- Accessibility and responsive UI in frontend milestones.
- Deterministic outputs for identical inputs and configuration.

## Out of scope for initial release
- Predicting recruiter decisions or actual proprietary ATS rankings.
- Scraping authenticated job boards.
- Automatically inventing or adding candidate qualifications.
- Persistent candidate accounts and cloud resume storage.


## Implemented initial diagnostics

The first vertical currently supports PDF/DOCX upload, section extraction, common layout-risk flags, curated JD skill extraction, exact/alias matching with evidence, separate job alignment and readability estimates, baseline bullet-quality signals, and an extracted-text review panel. It does not yet include semantic embedding matching, LLM rewriting, user accounts, persistent resume history, or export.
