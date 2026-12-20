# API contract (v1)

Base path: `/api/v1`

## Health

`GET /health` returns service health.

## Parse resume

`POST /resumes/parse` multipart field `file`.

Supported: PDF and DOCX. Response includes `document_id` (request-scoped identifier), `file_type`, `extracted_text`, `sections`, `page_count` when available, and `diagnostics`.

The identifier is not a persistent document reference. Content is not stored.

## Analyze resume against job description

`POST /analyses`

Request:
```json
{
  "resume": {
    "extracted_text": " ... ",
    "sections": {"skills": "Python, SQL"}
  },
  "job_description": " ... "
}
```

Response includes extracted requirements, evidence-backed matches, an alignment score with formula metadata, readability observations, and limitations.

See OpenAPI at `/docs` for canonical field definitions.
