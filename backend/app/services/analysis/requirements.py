import re

from app.schemas.analysis import Requirement

SKILL_TERMS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "php", "kotlin",
    "swift", "rust", "scala", "sql", "postgresql", "pgvector", "mysql", "sqlite",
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
    "rest api", "rest/grpc apis", "grpc", "graphql", "microservices",
    "multi-agent workflows", "multi-agent systems", "multi-agent ai systems", "agent orchestration",
    "planning loops", "state management", "state/memory management", "memory management",
    "human-in-the-loop", "retry logic", "retries", "fallback handling", "fallbacks",
    "model routing", "caching", "parallelization",
    "inference runtimes", "latency optimization", "latency", "throughput",
    "token optimization", "token spend",
    "observability", "opentelemetry", "langsmith", "langfuse", "tracing",
    "evaluation pipelines", "evaluations", "hallucination detection", "hallucination checks",
    "sandboxing", "permissions",
    "audit logs", "aws", "azure", "gcp", "amazon s3", "ec2", "lambda", "sagemaker",
    "docker", "kubernetes", "terraform", "git", "github actions", "jenkins", "ci/cd",
    "linux", "bash", "apache spark", "pyspark", "hadoop", "airflow", "kafka", "dbt",
    "databricks", "snowflake", "mlflow", "pytest", "unittest", "playwright",
    "pandas", "numpy", "scipy", "matplotlib", "plotly", "seaborn", "power bi",
    "tableau", "excel", "fastapi", "flask", "django", "spring boot", ".net",
    "node.js", "react", "angular", "vue", "next.js", "express.js", "nibabel",
    "quantlib", "ollama", "openrouter",
}

# These are explicit alternative lists in a JD. They count as one capability,
# not one separate requirement per vendor/framework named in the parentheses.
ALTERNATIVE_GROUPS: tuple[tuple[str, re.Pattern[str], tuple[str, ...]], ...] = (
    (
        "vector/graph stores",
        re.compile(r"\bvector\s*/\s*graph\s+stores?\s*\(([^)]*)\)", re.IGNORECASE),
        ("postgresql", "pgvector", "qdrant", "pinecone", "redis", "neo4j",
         "chromadb", "faiss", "weaviate"),
    ),
    (
        "cloud platforms",
        re.compile(r"\bcloud\s+platforms?\s*\(([^)]*)\)", re.IGNORECASE),
        ("aws", "azure", "gcp"),
    ),
    (
        "LLM APIs",
        re.compile(r"\bllm\s+apis?\s*\(([^)]*)\)", re.IGNORECASE),
        ("openai", "anthropic", "google", "open-weight models", "ollama", "openrouter"),
    ),
    (
        "agent frameworks",
        re.compile(r"\bagent\s+frameworks?\s*\(([^)]*)\)", re.IGNORECASE),
        ("langgraph", "crewai", "autogen", "semantic kernel", "langchain"),
    ),
    (
        "observability tools",
        re.compile(r"\bobservability\s+tools?\s*\(([^)]*)\)", re.IGNORECASE),
        ("langsmith", "langfuse", "opentelemetry"),
    ),
    (
        "REST/gRPC APIs",
        re.compile(r"\brest\s*/\s*grpc\s+apis?\b", re.IGNORECASE),
        ("rest api", "grpc"),
    ),
)

IMPORTANCE_RANK = {"unspecified": 1, "preferred": 2, "required": 3}
REQUIRED_HEADING = re.compile(
    r"\b(required|mandatory|minimum)\b.*\b(skills?|qualifications?|requirements?)\b",
    re.IGNORECASE,
)
PREFERRED_HEADING = re.compile(
    r"\b(preferred|desirable|nice\s+to\s+have)\b.*\b(skills?|qualifications?|requirements?)\b",
    re.IGNORECASE,
)
RESET_HEADINGS = {
    "role summary", "key responsibilities", "responsibilities", "about the role",
    "what you will do", "what you will bring", "role overview",
}


def _clean_line(line: str) -> tuple[str, bool]:
    stripped = line.strip()
    had_bullet = bool(re.match(r"^(?:[•●▪◦*-]|\d+[.)])\s*", stripped))
    cleaned = re.sub(r"^(?:[•●▪◦*-]|\d+[.)])\s*", "", stripped).strip()
    return cleaned, had_bullet


def _heading_importance(line: str, had_bullet: bool) -> str | None:
    normalized = re.sub(r"[:\s]+$", "", line.strip().lower())
    if len(normalized) > 90 or re.search(r"[.!?]", normalized):
        return None
    if REQUIRED_HEADING.search(normalized):
        return "required"
    if PREFERRED_HEADING.search(normalized):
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


def _store(
    collected: dict[str, Requirement],
    requirement: Requirement,
) -> None:
    previous = collected.get(requirement.text)
    if previous is None or IMPORTANCE_RANK[requirement.importance] > IMPORTANCE_RANK[previous.importance]:
        collected[requirement.text] = requirement
        return
    if IMPORTANCE_RANK[requirement.importance] == IMPORTANCE_RANK[previous.importance]:
        merged_terms = list(dict.fromkeys([*previous.match_terms, *requirement.match_terms]))
        if merged_terms != previous.match_terms:
            previous.match_terms = merged_terms


def extract_requirements(text: str) -> list[Requirement]:
    """Extract explicit skills while carrying Required/Preferred section context."""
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

            for label, pattern, accepted_terms in ALTERNATIVE_GROUPS:
                group_match = pattern.search(excerpt)
                if not group_match:
                    continue
                occupied_spans.append(group_match.span())
                options_text = group_match.group(1).lower() if group_match.lastindex else lowered
                terms = [
                    term for term in accepted_terms
                    if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", options_text)
                ]
                if label == "REST/gRPC APIs":
                    terms = list(accepted_terms)
                if not terms:
                    continue
                _store(
                    collected,
                    Requirement(
                        text=label,
                        category="technical_skill",
                        importance=importance,
                        source_excerpt=excerpt[:500],
                        match_terms=terms,
                    ),
                )

            for term in sorted(
                SKILL_TERMS,
                key=lambda item: lowered.find(item) if item in lowered else len(lowered),
            ):
                match = re.search(
                    r"(?<!\w)" + re.escape(term) + r"(?!\w)", excerpt, re.IGNORECASE
                )
                if not match or any(
                    start <= match.start() and match.end() <= end
                    for start, end in occupied_spans
                ):
                    continue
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
