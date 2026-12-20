# Initial scoring specification

## Job alignment estimate

The first implementation extracts a bounded vocabulary of explicit skill terms from job-description sentences. Each unique skill + importance pair is one requirement.

Importance weights:
- Required: 3.0
- Preferred: 1.5
- Unspecified: 1.0

An evidence-backed exact or configured alias match receives full weight. A missing mention receives zero. No semantic or inferred experience match is credited in this version.

Score = matched weight / total extracted weight × 100.

If no supported requirements are extracted, score is null with an explanatory reason.

## Limitations

- This is a prototype heuristic, not a validated measure of hiring success.
- The term vocabulary is intentionally small and must be expanded using evaluation fixtures.
- Sentence-level importance classification can misclassify poorly written job descriptions.
- The score is sensitive to detected vocabulary and must always be displayed with coverage details.
- Do not label this as a proprietary "ATS score"; call it a job alignment estimate.
