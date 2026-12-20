# API contract (v1)

Base path: `/api/v1`

## Health

`GET /health` returns service health.

## Parse resume

`POST /resumes/parse` multipart field `file`.

Supported: PDF and DOCX. Upload size is configurable (8 MB by default). Extension, media type, and basic file signature/package structure are checked before parsing.

Response includes `document_id` (request-scoped identifier), `file_type`, `extracted_text`, `sections`, `page_count` when available, and `diagnostics`.

The parser returns the extracted text and findings to the caller. It does not persist the document.

## Analyze resume against job description

`POST /analyses`

Request:
```json
{
  "resume": {
    "extracted_text": " ... ",
    "sections": {
      "skills": "Python, SQL",
      "projects": "Built a Python API ..."
    },
    "file_type": "pdf",
    "page_count": 1,
    "document_diagnostics": [
      {
        "code": "POSSIBLE_MULTI_COLUMN_LAYOUT",
        "severity": "warning",
        "message": "..."
      }
    ]
  },
  "job_description": " ... "
}
```

`extracted_text` may be empty so that image-only documents can still receive a readability result. `document_diagnostics`, `file_type`, and `page_count` are optional inputs; they are normally populated from the parse endpoint response.

Response includes:
- Extracted qualifications and requirements, including category (`education` or `technical_skill`), importance classification, source excerpts, and accepted `match_terms` for grouped alternatives.
- Match status, match type (`exact`, `alternative`, or `alias`), and evidence excerpts.
- Weighted job alignment estimate and calculation details.
- Independent document readability score, formula, penalties, and findings.
- Content-quality bullet counts, metric-evidence ratio, and bounded review suggestions.
- Limitations explaining what the heuristics do not measure.

See the live OpenAPI schema at `/docs` for canonical field definitions.
