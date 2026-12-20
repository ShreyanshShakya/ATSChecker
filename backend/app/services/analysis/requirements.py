import re

from app.schemas.analysis import Requirement

SKILL_TERMS = {
    "python", "java", "javascript", "typescript", "sql", "postgresql", "mysql",
    "machine learning", "deep learning", "natural language processing", "nlp",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "power bi",
    "tableau", "excel", "aws", "azure", "gcp", "docker", "kubernetes", "fastapi",
    "flask", "rest api", "git", "linux", "spark", "hadoop", "llm", "rag",
    "computer vision", "statistics", "data analysis", "data visualization",
}


def extract_requirements(text: str) -> list[Requirement]:
    requirements: list[Requirement] = []
    seen: set[tuple[str, str]] = set()
    for sentence in re.split(r"(?<=[.!?;\n])\s*", text):
        excerpt = sentence.strip()
        if not excerpt:
            continue
        lowered = excerpt.lower()
        importance = (
            "required" if re.search(
                r"\b(required|must have|must possess|minimum|required qualification)\b", lowered
            ) else "preferred" if re.search(
                r"\b(preferred|nice to have|bonus|desirable)\b", lowered
            ) else "unspecified"
        )
        found = sorted(
            (term for term in SKILL_TERMS
             if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", lowered)),
            key=lambda term: lowered.find(term),
        )
        for term in found:
            key = (term, importance)
            if key in seen:
                continue
            seen.add(key)
            requirements.append(Requirement(
                text=term,
                category="skill",
                importance=importance,
                source_excerpt=excerpt[:500],
            ))
    return requirements
