from io import BytesIO

import pymupdf
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_parse_resume_endpoint() -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "SKILLS\nPython and SQL")
    content = document.tobytes()
    document.close()
    response = client.post(
        "/api/v1/resumes/parse",
        files={"file": ("resume.pdf", BytesIO(content), "application/pdf")},
    )
    assert response.status_code == 200
    assert "Python" in response.json()["extracted_text"]


def test_reject_unsupported_file() -> None:
    response = client.post(
        "/api/v1/resumes/parse",
        files={"file": ("resume.exe", b"content", "application/octet-stream")},
    )
    assert response.status_code == 415


def test_reject_pdf_with_invalid_signature() -> None:
    response = client.post(
        "/api/v1/resumes/parse",
        files={"file": ("resume.pdf", b"not a pdf document", "application/pdf")},
    )
    assert response.status_code == 415


def test_reject_docx_that_is_not_a_valid_zip_package() -> None:
    response = client.post(
        "/api/v1/resumes/parse",
        files={
            "file": (
                "resume.docx",
                b"not a DOCX package",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 415
