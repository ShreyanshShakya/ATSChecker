import re

from app.schemas.analysis import MatchEvidence, Requirement, RequirementMatch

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
    "model context protocol": ("mcp",),
    "human-in-the-loop": ("human in the loop", "human-in-loop"),
    "multi-agent workflows": (
        "multi-agent systems", "multi-agent ai systems", "multi agent systems",
    ),
    "asynchronous programming": ("async programming", "async workflows", "asyncio"),
    "pydantic": ("pydantic v2",),
    "graph rag": ("graphrag", "graph-rag"),
    "LLM APIs": ("ollama", "openrouter", "llm api", "openai api", "anthropic api"),
    "cloud platforms": ("amazon web services", "microsoft azure", "google cloud platform"),
    "agent frameworks": ("langchain", "llamaindex"),
    "observability tools": ("opentelemetry", "open telemetry"),
    "aws": ("amazon web services",),
    "azure": ("microsoft azure",),
    "gcp": ("google cloud platform",),
}


def _find_evidence(
    candidate: str,
    content: str,
    section: str,
) -> MatchEvidence | None:
    match = re.search(
        r"(?<!\w)" + re.escape(candidate) + r"(?!\w)",
        content,
        re.IGNORECASE,
    )
    if not match:
        return None
    excerpt = content[max(0, match.start() - 100): min(len(content), match.end() + 140)]
    return MatchEvidence(section=section, text=excerpt.strip())


def match_requirement(
    requirement: Requirement,
    sections: dict[str, str],
    full_text: str,
) -> RequirementMatch:
    accepted_terms = requirement.match_terms or []
    accepted_term_aliases = [
        alias
        for term in accepted_terms
        for alias in ALIASES.get(term, ())
    ]
    candidates = list(dict.fromkeys([
        *accepted_terms,
        *accepted_term_aliases,
        requirement.text,
        *ALIASES.get(requirement.text, ()),
    ]))
    alternative_set = set(candidates).difference({requirement.text}) if accepted_terms else set()

    for section, content in sections.items():
        for candidate in candidates:
            evidence = _find_evidence(candidate, content, section)
            if evidence:
                match_type = (
                    "alternative" if candidate in alternative_set
                    else "exact" if candidate == requirement.text
                    else "alias"
                )
                return RequirementMatch(
                    requirement=requirement,
                    status="matched",
                    match_type=match_type,
                    evidence=[evidence],
                    explanation=(
                        f"Found explicit evidence for {candidate!r} in the {section} section."
                    ),
                )

    for candidate in candidates:
        evidence = _find_evidence(candidate, full_text, "unclassified")
        if evidence:
            match_type = (
                "alternative" if candidate in alternative_set
                else "exact" if candidate == requirement.text
                else "alias"
            )
            return RequirementMatch(
                requirement=requirement,
                status="matched",
                match_type=match_type,
                evidence=[evidence],
                explanation=(
                    "Found explicit evidence in extracted resume text, but no section was assigned."
                ),
            )

    return RequirementMatch(
        requirement=requirement,
        status="not_found_in_resume",
        match_type="none",
        evidence=[],
        explanation=(
            "No explicit evidence was found. This does not establish that the candidate lacks the skill."
        ),
    )
