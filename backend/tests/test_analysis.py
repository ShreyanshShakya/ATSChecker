from app.schemas.analysis import AnalysisRequest
from app.services.analysis.engine import analyze


def test_analysis_returns_evidence_for_exact_match() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "SKILLS\nPython, SQL\nPROJECTS\nBuilt a Python API.",
            "sections": {"skills": "Python, SQL", "projects": "Built a Python API."},
        },
        job_description="Required: Python. Preferred: Docker. Experience with SQL.",
    )
    result = analyze(request)
    assert result.alignment.score is not None
    python = next(item for item in result.matches if item.requirement.text == "python")
    assert python.status == "matched"
    assert python.evidence
    docker = next(item for item in result.matches if item.requirement.text == "docker")
    assert docker.status == "not_found_in_resume"


def test_empty_supported_requirements_returns_null_score() -> None:
    request = AnalysisRequest(
        resume={"extracted_text": "A sufficiently long resume body.", "sections": {}},
        job_description="We are seeking a curious and motivated teammate for this role.",
    )
    result = analyze(request)
    assert result.alignment.score is None
    assert result.alignment.total_weight == 0


def test_image_only_resume_can_receive_a_readability_result() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "",
            "sections": {},
            "document_diagnostics": [
                {"code": "NO_EXTRACTABLE_TEXT", "severity": "warning", "message": "No selectable text."}
            ],
        },
        job_description="We seek a curious and motivated teammate with strong collaboration skills.",
    )
    result = analyze(request)
    assert result.readability.score == 0
    assert result.alignment.score is None


def test_content_quality_requires_measurement_evidence_not_dates() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "Experience",
            "sections": {
                "experience": (
                    "- Developed an internal tool during 2025 to support daily reporting workflows.\n"
                    "- Improved reporting latency by 35% through automated data processing."
                )
            },
        },
        job_description="Build tools and collaborate with the engineering team in this role.",
    )
    result = analyze(request)
    assert result.content_quality.bullets_analyzed == 2
    assert result.content_quality.quantified_bullets == 1


def test_repeated_jd_skill_uses_highest_requirement_priority_once() -> None:
    request = AnalysisRequest(
        resume={"extracted_text": "Python and Docker experience", "sections": {"skills": "Python, Docker"}},
        job_description=(
            "Python is a preferred skill. "
            "Must have experience with Python and Docker."
        ),
    )
    result = analyze(request)
    python = [item for item in result.requirements if item.text == "python"]
    assert len(python) == 1
    assert python[0].importance == "required"
    assert sum(item.requirement.text == "python" for item in result.matches) == 1


def test_alias_match_requires_explicit_resume_evidence() -> None:
    request = AnalysisRequest(
        resume={
            "extracted_text": "Databases: Postgres",
            "sections": {"skills": "Databases: Postgres"},
        },
        job_description="PostgreSQL is required for this position and will be used daily.",
    )
    result = analyze(request)
    postgres = next(item for item in result.matches if item.requirement.text == "postgresql")
    assert postgres.status == "matched"
    assert postgres.match_type == "alias"
    assert postgres.evidence[0].text


def test_required_heading_context_and_alternative_groups_are_handled() -> None:
    job_description = """Role Summary
Design, build, and deploy reliable multi-agent AI systems.
Key Responsibilities
• Build RAG and Graph RAG pipelines (ingestion, chunking, embeddings, hybrid retrieval, reranking, metadata filtering).
• Connect agents via MCP (Model Context Protocol), function calling, and REST/gRPC APIs.
Required Skills & Qualifications
• Strong Python (async workflows, typing/validation like Pydantic) and backend engineering fundamentals.
• Hands-on experience with LLM APIs (OpenAI, Anthropic, Google, open-weight models) and agent frameworks (LangGraph, CrewAI, AutoGen, Semantic Kernel, etc.).
• Practical familiarity with vector/graph stores (e.g., Postgres/pgvector, Qdrant, Pinecone, Redis, Neo4j).
• Production deployment experience with Docker, cloud platforms (AWS, Azure, GCP), CI/CD, and observability tools (e.g., LangSmith, Langfuse, OpenTelemetry).
Preferred Qualifications
• Experience with Kubernetes.
"""
    request = AnalysisRequest(
        resume={
            "extracted_text": (
                "SKILLS\nPython, Ollama, PostgreSQL, Redis, Docker, REST APIs, Embeddings\n"
                "PROJECTS\nBuilt multi-agent AI systems with Python and Ollama."
            ),
            "sections": {
                "skills": "Python, Ollama, PostgreSQL, Redis, Docker, REST APIs, Embeddings",
                "projects": "Built multi-agent AI systems with Python and Ollama.",
            },
        },
        job_description=job_description,
    )
    result = analyze(request)
    requirements = {item.text: item for item in result.requirements}
    matches = {item.requirement.text: item for item in result.matches}

    assert requirements["python"].importance == "required"
    assert requirements["docker"].importance == "required"
    assert requirements["ci/cd"].importance == "required"
    assert requirements["kubernetes"].importance == "preferred"

    assert requirements["LLM APIs"].importance == "required"
    assert set(requirements["LLM APIs"].match_terms) >= {"openai", "anthropic", "google"}
    assert matches["LLM APIs"].status == "matched"
    assert matches["LLM APIs"].match_type == "alias"

    assert requirements["agent frameworks"].importance == "required"
    assert requirements["vector/graph stores"].importance == "required"
    assert matches["vector/graph stores"].status == "matched"
    assert matches["vector/graph stores"].match_type == "alternative"
    assert matches["cloud platforms"].status == "not_found_in_resume"
    assert matches["REST/gRPC APIs"].status == "matched"

    # Vendor examples are grouped rather than inflated into separate scored requirements.
    assert "pinecone" not in requirements
    assert "qdrant" not in requirements
    assert "aws" not in requirements
    assert "azure" not in requirements
    assert "gcp" not in requirements


def test_actual_ai_engine_jd_and_sanitized_resume_regression() -> None:
    job_description = """Role Overview
We’re looking for an AI Engineer to take AI capabilities from prototype to reliable, scalable production.
You’ll bridge model research and software engineering—building APIs, orchestration workflows, evaluation harnesses, and monitoring.

Key Responsibilities
• Design, build, and deploy AI-powered features, microservices, and APIs.
• Develop LLM workflows—such as retrieval-augmented generation (RAG), tool-using agents, prompt/context pipelines, and fine-tuning where warranted.
• Partner with data scientists and backend engineers on data pipelines, model integration, latency optimization, and caching.
• Implement evaluations, guardrails, access controls, and observability (drift, cost, safety, and failure modes).
• Document architecture trade-offs and translate technical constraints for product and business stakeholders.

Required Qualifications
• Bachelor’s or Master’s degree in Computer Science, Engineering, Math/Statistics, or equivalent practical experience.
• Strong Python and software engineering fundamentals (APIs, testing, version control, system design).
• Hands-on experience with ML/DL frameworks (e.g., PyTorch, TensorFlow, Hugging Face) and/or LLM application stacks.
• Familiarity with data stores (SQL/NoSQL) and vector search/embeddings for retrieval workflows.
• Experience shipping and monitoring services on cloud platforms (AWS, GCP, or Azure) and containers (e.g., Docker).

Nice-to-Haves
• MLOps/LLMOps tooling (experiment tracking, CI/CD for models, automated evals).
• Security/red-teaming experience for AI systems (prompt injection defenses, data-leakage prevention).
• Domain experience in NLP, computer vision, multimodal systems, or speech.
"""
    projects = """AgentForge – Multi-Agent Software Engineering Assistant
Python | Ollama | Qwen | Embeddings | Semantic Retrieval
• Purpose:
Build a local AI assistant that supports software engineering tasks through specialized agents and reusable project context.
• Action:
Implemented specialized Analyst, Architect, Planner, Critic, and Consensus agents for task analysis, planning, and review. Developed persistent project memory using nomic-embed-text, cosine-similarity retrieval, relevance ranking, and keyword fallback.
• Result:
Established a reusable context-retrieval workflow that surfaces relevant project decisions, architecture details, code patterns, requirements, and previous error fixes for subsequent tasks.
Aster – AI Research Orchestration System
Node.js | FastAPI | Docker | Distributed ML Training
• Purpose:
Develop an auditable research workflow connecting research questions, hypothesis development, experiment execution, result analysis, and report generation.
• Action:
Integrated a Node.js research orchestrator with FastAPI services and Docker-based infrastructure.
Worked on research execution workflows, backend integration, and connectivity with distributed machine learning training components.
• Result:
Advanced an end-to-end orchestration workflow linking research planning and experiment execution with backend services and report-generation components.
Speech Emotion Recognition Using CNN
Python | TensorFlow | CNN | MFCC
• Purpose:
Classify emotional states from speech recordings to support automated speech emotion analysis.
• Action:
Extracted Mel-Frequency Cepstral Coefficients (MFCCs) as audio features and developed a CNN-based emotion classification model using TensorFlow.
• Result:
Achieved 72% classification accuracy. Research was published at IEEE DECON and indexed on IEEE Xplore."""
    experience = """• Conducted AI market and competitive research across 50+ companies, examining industry developments and AI solutions.
• Prepared 10+ technical presentations and research reports to communicate findings and support research activities."""
    resume = {
        "extracted_text": (
            "Computer Science undergraduate with LLM-powered applications and Python. "
            "B.Tech in Computer Science and Engineering. "
            "Python, Java, SQL, Ollama, Qwen, embeddings, semantic retrieval, RAG, "
            "FastAPI, REST APIs, Docker, Git, Redis, PostgreSQL, TensorFlow, PyTorch. "
            + projects + "\n" + experience
        ),
        "sections": {
            "summary": (
                "Computer Science undergraduate with LLM-powered applications and Python. "
                "Experienced in integrating LLMs with backend services and building AI workflows "
                "using Python, Ollama, Qwen, FastAPI and Docker."
            ),
            "education": "B.Tech in Computer Science and Engineering. Expected June 2027.",
            "skills": (
                "Programming: Python, Java, SQL\n"
                "Agentic AI: Multi-Agent Systems, Agent Orchestration, Autonomous Workflows, Prompt Engineering\n"
                "LLMs and Memory: Ollama, Qwen, Embeddings, Semantic Retrieval, Persistent Project Memory, RAG\n"
                "Backend and Infrastructure: FastAPI, Node.js, REST APIs, Docker, Git, Redis, PostgreSQL\n"
                "Machine Learning: TensorFlow, PyTorch, CNN, MFCC, XGBoost, Scikit-learn"
            ),
            "projects": projects,
            "experience": experience,
        },
    }
    result = analyze(AnalysisRequest(resume=resume, job_description=job_description))
    requirements = {item.text: item for item in result.requirements}
    matches = {item.requirement.text: item for item in result.matches}

    # Importance follows each actual JD section, including a standalone Nice-to-Haves heading.
    assert requirements["python"].importance == "required"
    assert requirements["relevant degree or equivalent experience"].importance == "required"
    assert requirements["MLOps/LLMOps tooling"].importance == "preferred"
    assert requirements["AI security / red-teaming"].importance == "preferred"
    assert requirements["AI domain experience"].importance == "preferred"

    # Compound qualifications are grouped rather than scored as isolated examples.
    assert requirements["ML/DL frameworks or LLM application stacks"].importance == "required"
    assert requirements["SQL/NoSQL data stores"].importance == "required"
    assert requirements["vector search / embeddings"].importance == "required"
    assert set(requirements["cloud platforms"].match_terms) == {"aws", "gcp", "azure"}
    assert "statistics" not in requirements
    assert "pytorch" not in requirements
    assert "tensorflow" not in requirements
    assert "hugging face" not in requirements
    assert "nlp" not in requirements
    assert "computer vision" not in requirements
    assert "latency" not in requirements

    # Evidence must be found in the appropriate resume sections.
    assert matches["relevant degree or equivalent experience"].status == "matched"
    assert matches["relevant degree or equivalent experience"].evidence[0].section == "education"
    assert matches["ML/DL frameworks or LLM application stacks"].status == "matched"
    assert matches["SQL/NoSQL data stores"].status == "matched"
    assert matches["vector search / embeddings"].status == "matched"
    assert matches["version control"].status == "matched"
    assert matches["version control"].match_type == "alias"
    assert matches["cloud platforms"].status == "not_found_in_resume"
    assert matches["AI domain experience"].status == "matched"
    assert matches["AI domain experience"].match_type == "alternative"

    # Wrapped PDF Action/Result blocks are recombined; Purpose blocks are not counted as achievements.
    assert result.content_quality.bullets_analyzed == 8
    assert result.content_quality.quantified_bullets == 3
    assert result.content_quality.quantified_bullet_ratio == 37.5
