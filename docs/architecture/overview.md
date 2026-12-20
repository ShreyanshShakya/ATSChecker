# Architecture overview

## Design

The initial system is a modular monolith exposed through FastAPI. The parsing and analysis domains remain independent of HTTP and of any LLM provider.

```text
Client
  |
FastAPI routes + Pydantic contracts
  |
  +-- Parsing service
  |     +-- PDF extractor
  |     +-- DOCX extractor
  |     +-- section detector
  |     +-- extraction diagnostics
  |
  +-- Analysis service
        +-- JD requirement extractor
        +-- exact/alias matcher
        +-- evidence resolver
        +-- deterministic scoring
  |
JSON response (no document persistence)
```

## Trust boundaries

- Uploaded files are untrusted input.
- Enforce size/type/signature checks before parser invocation.
- Parsing is local; uploaded bytes are held in memory for the request and discarded afterwards.
- Do not log document text, contact data, or job description payloads.
- Future external AI calls require explicit opt-in and a documented data handling boundary.

## Scoring policy

Readability and job alignment are separate. A readable resume may be a poor fit for a job, and a strong fit may be difficult to parse. Scores must not obscure that distinction.

Initial alignment score uses requirement importance weights and only evidence-backed matches:
- required: weight 3
- preferred: weight 1.5
- unspecified: weight 1

Coverage = sum(weights for matched requirements) / sum(weights for all extracted requirements) * 100.
Partial matches contribute 0.5 coverage. Requirements marked needs_review are excluded from the denominator and separately reported.

If no requirements are extracted, return a null score and an explicit reason rather than 0 or 100.

## Readability checks

Initial checks are deterministic document diagnostics: extractable text presence, detected section coverage, suspiciously low text volume, and extractor warnings. These checks are not claims about how a particular ATS vendor will parse the file.

## Extension points

- Add semantic matcher behind a stable interface once benchmarked.
- Add content-quality recommendations without coupling them to score calculation.
- Add persistence only with explicit retention and deletion design.
- Add frontend through public API contracts.
