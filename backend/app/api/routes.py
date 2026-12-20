from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.schemas.resume import ResumeParseResponse
from app.services.analysis.engine import analyze
from app.services.parsing.service import parse_resume

api_router = APIRouter()


@api_router.post("/resumes/parse", response_model=ResumeParseResponse, tags=["resumes"])
async def parse_resume_route(file: UploadFile = File(...)) -> ResumeParseResponse:
    allowed = {
        "application/pdf": ".pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    }
    suffix = "." + (file.filename or "").rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else ""
    if suffix not in {".pdf", ".docx"}:
        raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported.")

    content = await file.read(settings.max_upload_size_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds the configured upload limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    expected_mime = allowed[suffix == ".pdf" and "application/pdf" or "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type and file.content_type not in {expected_mime, "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="File extension and media type do not agree.")

    try:
        return parse_resume(content, suffix[1:])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@api_router.post("/analyses", response_model=AnalysisResponse, tags=["analysis"])
def analyze_route(request: AnalysisRequest) -> AnalysisResponse:
    return analyze(request)
