import os
import sys
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(__file__))

from app import app  # noqa: E402
from schema import AtsAnalysisAI, Improve_Bullet_response  # noqa: E402

client = TestClient(app)

MOCK_AI_ANALYSIS = AtsAnalysisAI(
    ats_score=82,
    matched_keyword=["Python", "FastAPI"],
    missing_keywords=["Docker"],
    improvments_tips="Add a project showing Docker containerization.",
    final_verdict=["Strong Python and FastAPI fit."],
)

MOCK_IMPROVED_BULLET = Improve_Bullet_response(
    improved_bullet="Engineered a scalable REST API using FastAPI and Python.",
    why_better="Uses a strong action verb and highlights backend architecture.",
)


def test_home_200_and_process_time_header():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "OK"
    assert "X-Process-Time" in response.headers


def test_keywords_valid_role():
    response = client.get("/keywords/backend-developer")
    assert response.status_code == 200
    body = response.json()
    assert body["job_role"] == "backend-developer"
    assert "FastAPI" in body["must_have_keywords"]


def test_keywords_invalid_role_returns_422():
    response = client.get("/keywords/chaiwala")
    assert response.status_code == 422


def test_upload_pdf_invalid_file_returns_400():
    response = client.post(
        "/upload_pdf",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400
    assert "PDF" in response.json()["detail"]


def test_analyze_success_200():
    with (
        patch("app.extract_text_from_pdf", return_value="Python FastAPI developer resume"),
        patch("app.analyze_resume", new=AsyncMock(return_value=MOCK_AI_ANALYSIS)),
    ):
        response = client.post(
            "/analyze",
            files={"file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
            data={"job_description": "Looking for a Python and FastAPI backend engineer."},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "resume.pdf"
    assert body["word_count"] == 4
    assert body["ats_score"] == 82
    assert "X-Process-Time" in response.headers


def test_analyze_short_jd_returns_422():
    response = client.post(
        "/analyze",
        files={"file": ("resume.pdf", b"%PDF-1.4 fake", "application/pdf")},
        data={"job_description": "short"},
    )
    assert response.status_code == 422


def test_improve_bullet_success_200():
    with patch("app.improve_bullet", new=AsyncMock(return_value=MOCK_IMPROVED_BULLET)):
        response = client.post(
            "/improve_bullet",
            json={
                "bullet": "Made a weather API using Python and FastAPI",
                "target_role": "Backend Developer",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert "FastAPI" in body["improved_bullet"]
    assert len(body["why_better"]) > 0
