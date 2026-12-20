# Evaluation strategy

## Parser evaluation
Build a consent-cleared, synthetic or publicly licensed fixture set spanning single-column, multi-column, section variations, bullet styles, and PDF/DOCX documents. Manually annotate expected section text. Report extraction completeness and section detection precision/recall/F1.

## Matching evaluation
Create a labeled set of (requirement, resume evidence) pairs: exact, alias, semantically related but insufficient, unrelated, absent. Report precision, recall, F1, and false-positive rate. Prioritize precision because false claims of candidate qualification are harmful.

## Scoring evaluation
Verify deterministic reproducibility, arithmetic invariants, correct handling of empty requirements, and sensitivity to requirement importance.

## Release gates
- No fabricated evidence in positive matches.
- No division by zero or misleading empty score.
- Malformed/oversized files return controlled errors.
- Tests cover supported document types and failure conditions.
