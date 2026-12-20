from io import BytesIO
from typing import Annotated
from zipfile import BadZipFile, ZipFile

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import settings
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.schemas.resume import ResumeParseResponse
from app.services.analysis.engine import analyze
from app.services.parsing.service import parse_resume

api_router = APIRouter()

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def _validate_file_signature(content: bytes, suffix: str) -> None:
    if suffix == ".pdf":
        if b"%PDF-" not in content[:1024]:
            raise HTTPException(status_code=415, detail="The uploaded file is not a valid PDF.")
        return

    try:
        with ZipFile(BytesIO(content)) as archive:
            infos = archive.infolist()
            if len(infos) > 2000:
                raise HTTPException(status_code=413, detail="The DOCX contains too many package entries.")
            names = {info.filename for info in infos}
            if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                raise HTTPException(status_code=415, detail="The DOCX package is missing required Word parts.")
            total_uncompressed = sum(info.file_size for info in infos)
            if total_uncompressed > 40 * 1024 * 1024 or any(
                info.file_size > max(1, info.compress_size) * 1000 for info in infos
            ):
                raise HTTPException(status_code=413, detail="The DOCX expands beyond the allowed processing limits.")
    except BadZipFile as exc:
        raise HTTPException(status_code=415, detail="The uploaded DOCX file is not a valid Office document.") from exc


@api_router.post("/resumes/parse", response_model=ResumeParseResponse, tags=["resumes"])
async def parse_resume_route(file: Annotated[UploadFile, File()]) -> ResumeParseResponse:
    filename = file.filename or ""
    suffix = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if suffix not in MIME_TYPES:
        raise HTTPException(status_code=415, detail="Only PDF and DOCX files are supported.")

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    content = await file.read(max_bytes + 1)
    await file.close()
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the configured upload limit.")
    if not content:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    expected_mime = MIME_TYPES[suffix]
    if file.content_type and file.content_type not in {expected_mime, "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="File extension and media type do not agree.")

    _validate_file_signature(content, suffix)
    try:
        return parse_resume(content, suffix[1:])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@api_router.post("/analyses", response_model=AnalysisResponse, tags=["analysis"])
def analyze_route(request: AnalysisRequest) -> AnalysisResponse:
    return analyze(request)
