# Scoring specification

ATSChecker reports two independent scores. Neither score represents a vendor ATS ranking, a probability of passing screening, or a hiring prediction.

## 1. Job alignment estimate

The first version extracts a curated but incomplete vocabulary of explicit technical skills from job-description sentences. Each unique skill + importance pair is a requirement.

Importance weights:

| Classification | Weight |
|---|---:|
| Required | 3.0 |
| Preferred | 1.5 |
| Unspecified | 1.0 |

A match receives full weight only when explicit resume text contains the requirement or a configured conservative alias. A requirement not found receives zero match credit. Partial semantic matches are not currently awarded.

`alignment = matched importance weight / total extracted requirement weight × 100`

If no supported skills are extracted from the JD, the score is `null` with an explanatory reason. A score of zero means supported requirements were extracted but no matching evidence was located in the supplied resume text.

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

The analyzer inspects candidate achievement-style lines in Experience and Projects sections. It reports:
- Number of detected candidate bullets.
- Number and percentage containing numeric/measurement evidence.
- A bounded list of bullets with vague phrasing or no detected measurement evidence.

The heuristic does not require every bullet to contain a number. It is a prompt to include verified scale or outcomes where those details make a claim clearer. Dates, years, or arbitrary numbers alone are not treated as metrics.

## Limitations

- The JD skill vocabulary and alias dictionary are curated and incomplete.
- Required/preferred classification is sentence-level and may misclassify loosely written job descriptions.
- Exact and alias matching do not establish depth, recency, proficiency, or context of a skill.
- The readability score and content-quality indicators are not validated predictors of hiring outcomes.
- Never invent skills, accomplishments, metrics, or credentials to improve any score.
