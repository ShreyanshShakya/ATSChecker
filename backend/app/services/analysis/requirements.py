import re

from app.schemas.analysis import Requirement

SKILL_TERMS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "php", "kotlin",
    "swift", "rust", "scala", "sql", "nosql", "postgresql", "pgvector", "mysql", "sqlite",
    "mongodb", "redis", "cassandra", "dynamodb", "oracle", "qdrant", "pinecone",
    "neo4j", "chromadb", "faiss", "weaviate", "elasticsearch",
    "machine learning", "deep learning", "natural language processing", "nlp",
    "computer vision", "data science", "data analysis", "data engineering",
    "data visualization", "statistics", "pytorch", "tensorflow", "keras", "jax",
    "scikit-learn", "xgboost", "lightgbm", "catboost", "opencv", "hugging face",
    "transformers", "llm", "large language model", "llm api", "rag", "graph rag",
    "langchain", "langgraph", "llamaindex", "crewai", "autogen", "semantic kernel",
    "openai api", "anthropic api", "vector database", "embeddings", "chunking",
    "hybrid retrieval", "semantic retrieval", "reranking", "metadata filtering",
    "function calling", "tool calling", "model context protocol", "pydantic",
    "async workflows", "asynchronous programming", "asyncio", "type validation",
    "rest api", "rest/grpc apis", "grpc", "graphql", "apis", "microservices",
    "multi-agent workflows", "multi-agent systems", "multi-agent ai systems", "agent orchestration",
    "planning loops", "state management", "state/memory management", "memory management",
    "human-in-the-loop", "retry logic", "retries", "fallback handling", "fallbacks",
    "model routing", "caching", "parallelization",
    "inference runtimes", "latency optimization", "latency", "throughput",
    "token optimization", "token spend", "model integration",
    "observability", "opentelemetry", "langsmith", "langfuse", "tracing",
    "evaluation pipelines", "evaluations", "automated evals", "experiment tracking",
    "hallucination detection", "hallucination checks", "guardrails", "access controls",
    "drift monitoring", "cost monitoring", "safety monitoring", "failure modes",
    "sandboxing", "permissions", "audit logs", "red-teaming", "prompt injection",
    "data leakage prevention", "prompt engineering", "context pipelines",
    "aws", "azure", "gcp", "amazon s3", "ec2", "lambda", "sagemaker",
    "docker", "kubernetes", "terraform", "git", "github actions", "jenkins", "ci/cd",
    "testing", "version control", "system design",
    "linux", "bash", "apache spark", "pyspark", "hadoop", "airflow", "kafka", "dbt",
    "databricks", "snowflake", "mlflow", "pytest", "unittest", "playwright",
    "pandas", "numpy", "scipy", "matplotlib", "plotly", "seaborn", "power bi",
    "tableau", "excel", "fastapi", "flask", "django", "spring boot", ".net",
    "node.js", "react", "angular", "vue", "next.js", "express.js", "nibabel",
    "quantlib", "ollama", "openrouter", "qwen",
}

# Each group represents one capability with explicitly stated alternatives or examples.
# The alternatives remain visible in the API response and are counted only once.
ALTERNATIVE_GROUPS: tuple[
    tuple[str, re.Pattern[str], tuple[str, ...], str], ...
] = (
    (
        "relevant degree or equivalent experience",
        re.compile(
            r"\bBachelor(?:['’]s)?\s+or\s+Master(?:['’]s)?\s+degree\s+in\s+([^.;]+)",
            re.IGNORECASE,
        ),
        (
            "computer science", "engineering", "math", "mathematics", "statistics",
            "equivalent practical experience",
        ),
        "education",
    ),
    (
        "ML/DL frameworks or LLM application stacks",
        re.compile(
            r"\bML\s*/\s*DL\s+frameworks?\s*\(([^)]*)\)\s*(?:and/or|or)\s*"
            r"LLM\s+application\s+stacks?\b",
            re.IGNORECASE,
        ),
        ("pytorch", "tensorflow", "hugging face", "transformers", "llm application stacks"),
        "technical_skill",
    ),
    (
        "SQL/NoSQL data stores",
        re.compile(r"\bdata\s+stores?\s*\(\s*SQL\s*/\s*NoSQL\s*\)", re.IGNORECASE),
        ("sql", "nosql"),
        "technical_skill",
    ),
    (
        "vector search / embeddings",
        re.compile(r"\bvector\s+search\s*/\s*embeddings\b", re.IGNORECASE),
        ("vector search", "embeddings"),
        "technical_skill",
    ),
    (
        "vector/graph stores",
        re.compile(r"\bvector\s*/\s*graph\s+stores?\s*\(([^)]*)\)", re.IGNORECASE),
        (
            "postgresql", "pgvector", "qdrant", "pinecone", "redis", "neo4j",
            "chromadb", "faiss", "weaviate",
        ),
        "technical_skill",
    ),
    (
        "cloud platforms",
        re.compile(r"\bcloud\s+platforms?\s*\(([^)]*)\)", re.IGNORECASE),
        ("aws", "azure", "gcp"),
        "technical_skill",
    ),
    (
        "LLM APIs",
        re.compile(r"\bllm\s+apis?\s*\(([^)]*)\)", re.IGNORECASE),
        ("openai", "anthropic", "google", "open-weight models"),
        "technical_skill",
    ),
    (
        "agent frameworks",
        re.compile(r"\bagent\s+frameworks?\s*\(([^)]*)\)", re.IGNORECASE),
        ("langgraph", "crewai", "autogen", "semantic kernel", "langchain"),
        "technical_skill",
    ),
    (
        "observability tools",
        re.compile(r"\bobservability\s+tools?\s*\(([^)]*)\)", re.IGNORECASE),
        ("langsmith", "langfuse", "opentelemetry"),
        "technical_skill",
    ),
    (
        "MLOps/LLMOps tooling",
        re.compile(
            r"\bMLOps\s*/\s*LLMOps\s+tooling\s*\(([^)]*)\)", re.IGNORECASE
        ),
        ("experiment tracking", "ci/cd", "automated evals"),
        "technical_skill",
    ),
    (
        "AI security / red-teaming",
        re.compile(
            r"\bsecurity\s*/\s*red-teaming\s+experience\s+for\s+AI\s+systems\s*"
            r"\(([^)]*)\)",
            re.IGNORECASE,
        ),
        ("prompt injection defenses", "data-leakage prevention"),
        "technical_skill",
    ),
    (
        "AI domain experience",
        re.compile(r"\bdomain\s+experience\s+in\s+([^.;]+)", re.IGNORECASE),
        ("nlp", "computer vision", "multimodal systems", "speech"),
        "technical_skill",
    ),
    (
        "REST/gRPC APIs",
        re.compile(r"\bREST\s*/\s*gRPC\s+APIs?\b", re.IGNORECASE),
        ("rest api", "grpc"),
        "technical_skill",
    ),
)

IMPORTANCE_RANK = {"unspecified": 1, "preferred": 2, "required": 3}
REQUIRED_HEADING = re.compile(
    r"\b(required|mandatory|minimum)\b.*\b(skills?|qualifications?|requirements?)\b",
    re.IGNORECASE,
)
PREFERRED_HEADING = re.compile(
    r"\b(preferred|desirable|nice\s+to\s+haves?|bonus)\b.*"
    r"\b(skills?|qualifications?|requirements?)\b",
    re.IGNORECASE,
)
RESET_HEADINGS = {
    "role summary", "key responsibilities", "responsibilities", "about the role",
    "what you will do", "what you will bring", "role overview", "role description",
    "job overview", "overview",
}
PREFERRED_STANDALONE_HEADINGS = {
    "preferred", "preferred skills", "preferred qualifications", "preferred requirements",
    "nice to have", "nice to haves", "nice to have skills", "nice to have qualifications",
    "bonus", "bonus skills", "bonus qualifications", "desired qualifications",
    "desired skills",
}
REQUIRED_STANDALONE_HEADINGS = {
    "required", "required skills", "required qualifications", "required requirements",
    "must have", "must have skills", "must have qualifications", "minimum qualifications",
}


def _clean_line(line: str) -> tuple[str, bool]:
    stripped = line.strip()
    had_bullet = bool(re.match(r"^(?:[•●▪◦*-]|\d+[.)])\s*", stripped))
    cleaned = re.sub(r"^(?:[•●▪◦*-]|\d+[.)])\s*", "", stripped).strip()
    return cleaned, had_bullet


def _normalize_heading(line: str) -> str:
    normalized = line.strip().lower()
    normalized = re.sub(r"^[#*_]+|[#*_]+$", "", normalized)
    normalized = re.sub(r"[-_]+", " ", normalized)
    normalized = re.sub(r"[:\s]+$", "", normalized)
    return re.sub(r"\s+", " ", normalized)


def _heading_importance(line: str, had_bullet: bool) -> str | None:
    normalized = _normalize_heading(line)
    if len(normalized) > 90 or re.search(r"[.!?]", normalized):
        return None
    if normalized in REQUIRED_STANDALONE_HEADINGS or REQUIRED_HEADING.search(normalized):
        return "required"
    if normalized in PREFERRED_STANDALONE_HEADINGS or PREFERRED_HEADING.search(normalized):
        return "preferred"
    if normalized in RESET_HEADINGS or normalized in {
        "qualifications", "requirements", "what we are looking for",
    }:
        return "unspecified"
    if not had_bullet and normalized in {"required skills", "required qualifications"}:
        return "required"
    return None


def _explicit_importance(text: str, inherited: str) -> str:
    lowered = text.lower()
    if re.search(r"\b(required|mandatory|must[- ]have|must possess|minimum)\b", lowered):
        return "required"
    if re.search(r"\b(preferred|nice to have|bonus|desirable)\b", lowered):
        return "preferred"
    return inherited


def _store(collected: dict[str, Requirement], requirement: Requirement) -> None:
    previous = collected.get(requirement.text)
    if previous is None or IMPORTANCE_RANK[requirement.importance] > IMPORTANCE_RANK[previous.importance]:
        collected[requirement.text] = requirement
        return
    if IMPORTANCE_RANK[requirement.importance] == IMPORTANCE_RANK[previous.importance]:
        merged_terms = list(dict.fromkeys([*previous.match_terms, *requirement.match_terms]))
        if merged_terms != previous.match_terms:
            previous.match_terms = merged_terms


def _contains_term(text: str, term: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE))


def extract_requirements(text: str) -> list[Requirement]:
    """Extract capabilities while carrying section importance and grouping explicit options."""
    collected: dict[str, Requirement] = {}
    inherited_importance = "unspecified"

    for raw_line in text.splitlines():
        line, had_bullet = _clean_line(raw_line)
        if not line:
            continue

        heading_importance = _heading_importance(line, had_bullet)
        if heading_importance is not None:
            inherited_importance = heading_importance
            continue

        clauses = re.split(r"(?<=[.!?;])\s+", line)
        for excerpt in clauses:
            excerpt = excerpt.strip()
            if not excerpt:
                continue
            importance = _explicit_importance(excerpt, inherited_importance)
            lowered = excerpt.lower()
            occupied_spans: list[tuple[int, int]] = []

            for label, pattern, accepted_terms, category in ALTERNATIVE_GROUPS:
                group_match = pattern.search(excerpt)
                if not group_match:
                    continue
                occupied_spans.append(group_match.span())
                options_text = (
                    group_match.group(1).lower() if group_match.lastindex else lowered
                )
                terms = [
                    term for term in accepted_terms
                    if _contains_term(options_text, term)
                    or (term == "postgresql" and _contains_term(options_text, "postgres"))
                ]
                if label in {"REST/gRPC APIs", "vector search / embeddings"}:
                    terms = list(accepted_terms)
                if label == "ML/DL frameworks or LLM application stacks":
                    if "llm application stacks" in lowered:
                        terms.append("llm application stacks")
                if not terms:
                    continue
                _store(
                    collected,
                    Requirement(
                        text=label,
                        category=category,
                        importance=importance,
                        source_excerpt=excerpt[:500],
                        match_terms=list(dict.fromkeys(terms)),
                    ),
                )

            # Prefer the most specific phrase when skill terms overlap (e.g. latency
            # optimization should not also create a separate latency requirement).
            found_terms: list[tuple[str, int, int]] = []
            for term in SKILL_TERMS:
                match = re.search(
                    r"(?<!\w)" + re.escape(term) + r"(?!\w)", excerpt, re.IGNORECASE
                )
                if match and not any(
                    start <= match.start() and match.end() <= end
                    for start, end in occupied_spans
                ):
                    found_terms.append((term, match.start(), match.end()))

            accepted_spans: list[tuple[int, int]] = []
            for term, start, end in sorted(
                found_terms, key=lambda item: (-(item[2] - item[1]), item[1])
            ):
                if any(
                    outer_start <= start and end <= outer_end
                    for outer_start, outer_end in accepted_spans
                ):
                    continue
                accepted_spans.append((start, end))
                _store(
                    collected,
                    Requirement(
                        text=term,
                        category="technical_skill",
                        importance=importance,
                        source_excerpt=excerpt[:500],
                    ),
                )

    return list(collected.values())
