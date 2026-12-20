import re

from app.schemas.analysis import MatchEvidence, RequirementMatch

ALIASES: dict[str, tuple[str, ...]] = {
    "natural language processing": ("nlp",),
    "scikit-learn": ("sklearn", "scikit learn"),
    "postgresql": ("postgres",),
    "rest api": ("restful api", "rest apis"),
    "machine learning": ("ml",),
    "large language model": ("large language models", "llm", "llms"),
    "hugging face": ("huggingface",),
    "node.js": ("nodejs",),
    "express.js": ("express",),
    "vector database": ("vector databases", "vector db", "vector dbs"),
    "ci/cd": ("continuous integration", "continuous delivery"),
    "apache spark": ("spark",),
}


def match_requirement(requirement: str, sections: dict[str, str], full_text: str) -> RequirementMatch:
    from app.schemas.analysis import Requirement

    candidates = (requirement, *ALIASES.get(requirement, ()))
    for section, content in sections.items():
        for candidate in candidates:
            match = re.search(
                r"(?<!\w)" + re.escape(candidate) + r"(?!\w)", content, re.IGNORECASE
            )
            if match:
                excerpt = content[max(0, match.start() - 100): min(len(content), match.end() + 140)]
                return RequirementMatch(
                    requirement=Requirement(
                        text=requirement, category="technical_skill", importance="unspecified", source_excerpt=""
                    ),
                    status="matched",
                    match_type="exact" if candidate == requirement else "alias",
                    evidence=[MatchEvidence(section=section, text=excerpt.strip())],
                    explanation="Found explicit evidence in the extracted resume section.",
                )
    for candidate in candidates:
        match = re.search(
            r"(?<!\w)" + re.escape(candidate) + r"(?!\w)", full_text, re.IGNORECASE
        )
        if match:
            excerpt = full_text[max(0, match.start() - 100): min(len(full_text), match.end() + 140)]
            return RequirementMatch(
                requirement=Requirement(
                    text=requirement, category="technical_skill", importance="unspecified", source_excerpt=""
                ),
                status="matched",
                match_type="exact" if candidate == requirement else "alias",
                evidence=[MatchEvidence(section="unclassified", text=excerpt.strip())],
                explanation="Found explicit evidence in extracted text, but no section was assigned.",
            )
    return RequirementMatch(
        requirement=Requirement(
            text=requirement, category="technical_skill", importance="unspecified", source_excerpt=""
        ),
        status="not_found_in_resume",
        match_type="none",
        evidence=[],
        explanation="No explicit evidence was found. This does not establish that the candidate lacks this skill.",
    )
