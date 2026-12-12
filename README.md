# Smart Resume ATS Scorer API

An AI-powered Applicant Tracking System (ATS) backend built with **FastAPI**, **pypdf**, **Pydantic**, and **Google Gemini** (`langchain-google-genai`). It extracts text from uploaded PDF resumes, evaluates them against a Job Description with structured LLM output, rewrites weak bullet points, and provides role-specific ATS keywords.

## Live Deployment (Railway)

- **Base URL:** https://smart-resume-ats-api-production.up.railway.app
- **Swagger UI:** https://smart-resume-ats-api-production.up.railway.app/docs
- **OpenAPI JSON:** https://smart-resume-ats-api-production.up.railway.app/openapi.json

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check (`{"message": ..., "status": "OK"}`) |
| `POST` | `/upload_pdf` | Extract and validate text from an uploaded `.pdf` resume (max 5 MB) |
| `POST` | `/analyze` | Score uploaded PDF resume against a `job_description` using Gemini |
| `POST` | `/improve_bullet` | Rewrite a resume bullet point into 3 ATS-friendly versions |
| `GET` | `/keywords/{job_role}` | Must-have & bonus keywords (`backend-developer`, `ai-engineer`, `data-analyst`, `frontend-developer`) |

### Quick `curl` Examples (Live API)

```bash
# Health check
curl https://smart-resume-ats-api-production.up.railway.app/

# Get ATS keywords for backend developer
curl https://smart-resume-ats-api-production.up.railway.app/keywords/backend-developer

# Improve a resume bullet
curl -X POST https://smart-resume-ats-api-production.up.railway.app/improve_bullet \
  -H "Content-Type: application/json" \
  -d '{"bullet": "Built a backend API in Python", "target_role": "Backend Developer"}'

# Analyze resume PDF against a Job Description
curl -X POST https://smart-resume-ats-api-production.up.railway.app/analyze \
  -F "file=@resume.pdf" \
  -F "job_description=Looking for a Python and FastAPI backend engineer."
```

## Features

- **In-Memory PDF Text Extraction (`pdf_service.py`):** Validates `.pdf` extension, enforces a 5 MB file limit, rejects empty/scanned PDFs, and normalizes extracted text into a clean single string using `io.BytesIO` (zero disk writes).
- **AI Resume Scoring (`POST /analyze`):** Evaluates a resume PDF against a Job Description and returns an ATS score (`0–100`), matched keywords, missing keywords, actionable improvement tips, and a final verdict.
- **Bullet Point Enhancer (`POST /improve_bullet`):** Rewrites weak resume bullets into impact-driven, ATS-friendly versions tailored to a target role.
- **Role Keyword Lookup (`GET /keywords/{job_role}`):** Fast `Enum`-validated endpoint returning must-have and bonus keywords for `backend-developer`, `ai-engineer`, `data-analyst`, and `frontend-developer`.
- **Production Middleware:** Includes `CORSMiddleware` and a custom `X-Process-Time` HTTP header middleware for request latency tracking.

## Tech Stack

- **Backend:** FastAPI, Uvicorn, Pydantic v2, `python-multipart`
- **PDF Processing:** `pypdf`
- **AI / LLM:** Google Gemini (`gemini-3.1-flash-lite`) via `langchain-google-genai` with `.with_structured_output()`
- **Testing:** `pytest` + `TestClient` (with mocked LLM calls)

## Project Structure

```text
ATS with ai/
├── app.py            # FastAPI routes, CORS & X-Process-Time middleware
├── pdf_service.py    # In-memory PDF validation and text extraction
├── schema.py         # Pydantic request/response models & JobRole Enum
├── Ai.py             # Gemini LLM integration with structured output
├── test_app.py       # Unit & endpoint tests (pytest)
└── .env              # GEMINI_API_KEY (gitignored)
```

## Setup & Run

```bash
# 1. Clone and install dependencies
git clone https://github.com/ashishyadav-dev/smart-resume-ats-api.git
cd smart-resume-ats-api
pip install -r requirements.txt

# 2. Configure .env (see .env.example)
cp .env.example .env
# Set GEMINI_API_KEY=your_api_key_here

# 3. Run the server
uvicorn app:app --reload
```

Open Swagger UI at `http://127.0.0.1:8000/docs`.

## Run Tests

```bash
pytest -v
```
