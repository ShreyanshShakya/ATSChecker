import re

from app.schemas.analysis import Requirement

SKILL_TERMS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "php", "kotlin",
    "swift", "rust", "scala", "sql", "postgresql", "mysql", "sqlite", "mongodb",
    "redis", "cassandra", "dynamodb", "oracle", "machine learning", "deep learning",
    "natural language processing", "nlp", "computer vision", "data science",
    "data analysis", "data engineering", "data visualization", "statistics",
    "pytorch", "tensorflow", "keras", "jax", "scikit-learn", "xgboost", "lightgbm",
    "catboost", "opencv", "hugging face", "transformers", "llm", "large language model",
    "rag", "langchain", "llamaindex", "llamaindex", "openai api", "vector database",
    "chromadb", "faiss", "pinecone", "weaviate", "elasticsearch",
    "pandas", "numpy", "scipy", "matplotlib", "plotly", "seaborn", "power bi",
    "tableau", "excel", "fastapi", "flask", "django", "spring boot", ".net",
    "node.js", "react", "angular", "vue", "next.js", "express.js", "rest api",
    "graphql", "microservices", "aws", "azure", "gcp", "amazon s3", "ec2",
    "lambda", "sagemaker", "docker", "kubernetes", "terraform", "git",
    "github actions", "jenkins", "ci/cd", "linux", "bash", "apache spark",
    "pyspark", "hadoop", "airflow", "kafka", "dbt", "databricks", "snowflake",
    "mlflow", "pytest", "unittest", "playwright", "nibabel", "quantlib",
}


def extract_requirements(text: str) -> list[Requirement]:
    importance_rank = {"unspecified": 1, "preferred": 2, "required": 3}
    collected: dict[str, Requirement] = {}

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
            (
                term for term in SKILL_TERMS
                if re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", lowered)
            ),
            key=lambda term: lowered.find(term),
        )
        for term in found:
            previous = collected.get(term)
            if previous is None or importance_rank[importance] > importance_rank[previous.importance]:
                collected[term] = Requirement(
                    text=term,
                    category="technical_skill",
                    importance=importance,
                    source_excerpt=excerpt[:500],
                )

    return list(collected.values())
