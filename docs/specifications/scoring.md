# Scoring specification

ATSChecker reports two independent scores. Neither score represents a vendor ATS ranking, a probability of passing screening, or a hiring prediction.

## 1. Job alignment estimate

The analyzer extracts explicit qualifications, technical skills, and capabilities from job-description lines using a curated vocabulary. Education requirements are represented separately from technical skills.

### Importance classification

Requirements receive one of three importance levels:

| Classification | Weight |
|---|---:|
| Required | 3.0 |
| Preferred | 1.5 |
| Unspecified | 1.0 |

Explicit phrases such as `required`, `must-have`, `minimum`, `preferred`, `nice to have`, and `desirable` are recognized. Standalone headings including `Required Qualifications`, `Preferred Qualifications`, and `Nice-to-Haves` set the importance context for subsequent lines. Role overview and responsibility headings reset the context to unspecified so that a previous Required section cannot leak into later sections. Heading normalization tolerates common Markdown emphasis and hyphenation.

When the same requirement appears more than once, ATSChecker keeps one requirement at its highest detected importance instead of counting it repeatedly.

### Alternative lists

Clear parenthetical examples and explicit `or` lists are treated as one capability group rather than independent requirements. Supported groups include relevant degrees/equivalent practical experience, ML/DL frameworks or LLM application stacks, SQL/NoSQL data stores, vector search/embeddings, vector/graph stores, cloud platforms, LLM APIs, agent frameworks, observability products, MLOps/LLMOps tooling, AI security/red-teaming, and alternative AI domains such as NLP, computer vision, multimodal systems, or speech.

The API exposes `category` and `match_terms` for these requirements so the distinction between education and technical skills, and the accepted alternatives, remains visible. A match against one configured alternative earns the group's weight once. Canonical aliases may be used to match a named option (for example, `PostgreSQL` for `Postgres`).

### Calculation

A match receives full weight only when explicit resume text contains the requirement or one of its configured aliases/alternatives. A requirement not found receives zero match credit. Partial semantic matches are not currently awarded.

`alignment = matched importance weight / total extracted requirement weight × 100`

If no supported requirements are extracted from the JD, the score is `null` with an explanatory reason. A score of zero means supported requirements were extracted but no matching evidence was located in the supplied resume text.

Each positive match contains an excerpt from the resume. A missing match indicates only that explicit evidence was not found in the document; it does not establish that the candidate lacks the skill.

## 2. Document readability heuristic

This score starts at 100 and subtracts configured risk penalties. Each diagnostic code is counted once, even if a parser produces repeated instances.

| Finding | Penalty |
|---|---:|
| Possible multi-column PDF layout | 15 |
| DOCX tables present | 10 |
| No recognized resume sections | 8 |
| Extracted text below 300 characters | 10 |
| Repeated header/footer text | 5 |
| Header/footer content present in DOCX | 5 |
| Inline images present in DOCX | 5 |
| Text smaller than 8 pt in PDF | 4 |

If no selectable text is extracted, the readability score is 0.

The score is a diagnostic prioritization aid. It does not guarantee that any employer's parsing system will interpret the document correctly. Penalties are heuristics and will be recalibrated only against an annotated evaluation set.

## 3. Content-quality signals

The analyzer inspects achievement-style entries in Experience and Projects sections. Wrapped PDF/DOCX lines belonging to the same displayed bullet are recombined before analysis. When project entries use explicit `Purpose`, `Action`, and `Result` labels, Purpose blocks are excluded from achievement counts while Action and Result blocks are assessed. It reports:
- Number of detected candidate bullets.
- Number and percentage containing numeric/measurement evidence.
- A bounded list of bullets with vague phrasing or no detected measurement evidence.

The heuristic does not require every bullet to contain a number. It is a prompt to include verified scale or outcomes where those details make a claim clearer. Dates, years, or arbitrary numbers alone are not treated as metrics.

## Limitations

- The JD skill/capability taxonomy and alias dictionary are curated and incomplete.
- Section headings provide a deterministic importance heuristic; unusual JD structures can still be misclassified.
- Alternative groups cover a curated set of explicit qualification and example-list patterns; they do not perform general semantic reasoning.
- Exact and alias matching do not establish depth, recency, proficiency, or context of a skill.
- The readability score and content-quality indicators are not validated predictors of hiring outcomes.
- Never invent skills, accomplishments, metrics, or credentials to improve any score.
