import re

HEADINGS: dict[str, tuple[str, ...]] = {
    "summary": ("summary", "professional summary", "profile", "objective"),
    "experience": ("experience", "work experience", "professional experience", "employment"),
    "projects": ("projects", "personal projects", "academic projects"),
    "education": ("education", "academic background"),
    "skills": ("skills", "technical skills", "core competencies"),
    "certifications": ("certifications", "certificates", "licenses"),
}

_HEADING_LOOKUP = {
    alias: canonical
    for canonical, aliases in HEADINGS.items()
    for alias in aliases
}


def detect_sections(text: str) -> list[tuple[str, str]]:
    lines = text.splitlines()
    boundaries: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        candidate = re.sub(r"[:\s]+$", "", line.strip().lower())
        candidate = re.sub(r"^[^a-z]+|[^a-z]+$", "", candidate)
        if candidate in _HEADING_LOOKUP and len(line.strip()) <= 60:
            boundaries.append((index, _HEADING_LOOKUP[candidate]))

    sections: list[tuple[str, str]] = []
    for position, (start, name) in enumerate(boundaries):
        end = boundaries[position + 1][0] if position + 1 < len(boundaries) else len(lines)
        body = "\n".join(lines[start + 1 : end]).strip()
        if body:
            sections.append((name, body))
    return sections
