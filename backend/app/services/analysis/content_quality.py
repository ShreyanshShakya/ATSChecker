import re

from app.schemas.analysis import ContentQualityReport, ResumeInput, WeakBullet

VAGUE_PATTERNS = (
    (re.compile(r"\bworked on\b", re.IGNORECASE), "Vague phrasing: describe the action you personally performed."),
    (re.compile(r"\bresponsible for\b", re.IGNORECASE), "Responsibility-led phrasing: describe the result or deliverable."),
    (re.compile(r"\bhelped with\b|\bassisted with\b", re.IGNORECASE), "Clarify your individual contribution."),
    (re.compile(r"\binvolved in\b|\bparticipated in\b", re.IGNORECASE), "Clarify the action and your ownership."),
    (re.compile(r"\bfamiliar with\b|\bexposure to\b", re.IGNORECASE), "This describes familiarity rather than demonstrated application."),
)
ACTION_STARTS = {
    "built", "build", "created", "developed", "design", "designed", "deployed", "implemented",
    "engineered", "optimized", "automated", "analyzed", "analysed", "trained", "evaluated",
    "integrated", "led", "launched", "reduced", "increased", "improved", "processed", "managed",
    "delivered", "tested", "migrated", "maintained", "orchestrated", "streamlined", "generated",
    "extracted", "achieved", "conducted", "prepared", "established", "advanced",
}
BULLET_MARKERS = ("•", "●", "▪", "◦", "-", "–", "—", "*")
METRIC_PATTERN = re.compile(
    r"(?<!\w)\d+(?:\.\d+)?\s*(?:%|percent\b|x\b|k\b|m\b|b\b|"
    r"gb\b|mb\b|tb\b|ms\b|seconds?\b|minutes?\b|hours?\b|days?\b|"
    r"weeks?\b|months?\b|years?\b|users?\b|records?\b|rows?\b|"
    r"files?\b|cities?\b|requests?\b|transactions?\b|\+)",
    re.IGNORECASE,
)
RESULT_NUMBER_PATTERN = re.compile(
    r"\b(?:reduced|increased|improved|decreased|boosted|saved|processed|handled|"
    r"served|generated|automated|cut|raised|lowered|grew|scaled)\b.{0,80}"
    r"(?<!\w)\d+(?:\.\d+)?",
    re.IGNORECASE,
)


def _has_metric_evidence(text: str) -> bool:
    return bool(METRIC_PATTERN.search(text) or RESULT_NUMBER_PATTERN.search(text))


def _marked_bullet_blocks(section_text: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []

    for raw_line in section_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith(BULLET_MARKERS):
            if current:
                blocks.append(" ".join(current))
            current = [line.lstrip("".join(BULLET_MARKERS)).strip()]
        elif current:
            # PDF and DOCX parsers often wrap one displayed bullet across several lines.
            current.append(line)

    if current:
        blocks.append(" ".join(current))
    return blocks


def _candidate_bullets(sections: dict[str, str]) -> list[str]:
    candidates: list[str] = []
    for section_name in ("experience", "projects"):
        section_text = sections.get(section_name, "")
        if not section_text.strip():
            continue

        has_markers = any(
            line.strip().startswith(BULLET_MARKERS)
            for line in section_text.splitlines()
        )
        if has_markers:
            blocks = _marked_bullet_blocks(section_text)
            for block in blocks:
                normalized = re.sub(r"\s+", " ", block).strip()
                label = re.match(r"^(purpose|action|result)\s*:\s*", normalized, re.IGNORECASE)
                if label and label.group(1).lower() == "purpose":
                    # Purpose statements describe the project; Action and Result blocks
                    # carry the achievement evidence this diagnostic is intended to assess.
                    continue
                if label:
                    normalized = normalized[label.end():].strip()
                if 35 <= len(normalized) <= 500:
                    candidates.append(normalized)
            continue

        # Fallback for document formats whose list styling is not emitted as text markers.
        for raw_line in section_text.splitlines():
            line = re.sub(r"\s+", " ", raw_line.strip())
            if not 35 <= len(line) <= 500:
                continue
            first_word = re.sub(r"[^a-z]", "", line.lower().split(maxsplit=1)[0])
            if first_word in ACTION_STARTS or any(
                pattern.search(line) for pattern, _ in VAGUE_PATTERNS
            ):
                candidates.append(line)

    return candidates


def analyze_content_quality(resume: ResumeInput) -> ContentQualityReport:
    bullets = _candidate_bullets(resume.sections)
    quantified = [bullet for bullet in bullets if _has_metric_evidence(bullet)]
    weak: list[WeakBullet] = []

    for bullet in bullets:
        issue = next(
            (message for pattern, message in VAGUE_PATTERNS if pattern.search(bullet)),
            None,
        )
        if issue is None and not _has_metric_evidence(bullet):
            issue = "No measurable scale or outcome was detected; add verified metrics where useful."
        if issue:
            weak.append(WeakBullet(text=bullet[:350], issue=issue))

    findings: list[str] = []
    if not resume.sections.get("experience") and not resume.sections.get("projects"):
        findings.append(
            "Experience and Projects sections were not detected; bullet quality could not be assessed reliably."
        )
    elif not bullets:
        findings.append("No clear achievement-style bullets were detected in Experience or Projects.")
    else:
        findings.append(
            f"Detected {len(bullets)} achievement-style bullets; {len(quantified)} contain metric evidence."
        )
        if len(quantified) < len(bullets):
            findings.append(
                "Add verified scale or outcome metrics where they strengthen the claim; do not invent numbers."
            )
        if any(any(pattern.search(item) for pattern, _ in VAGUE_PATTERNS) for item in bullets):
            findings.append(
                "Some bullets use vague or responsibility-led phrasing; clarify your specific contribution."
            )

    ratio = round(len(quantified) / len(bullets) * 100, 1) if bullets else None
    return ContentQualityReport(
        bullets_analyzed=len(bullets),
        quantified_bullets=len(quantified),
        quantified_bullet_ratio=ratio,
        weak_bullets=weak[:8],
        findings=findings,
    )
