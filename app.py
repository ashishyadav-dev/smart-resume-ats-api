from fastapi import FastAPI, status, UploadFile, File, HTTPException, Form, Request
from fastapi.middleware.cors import CORSMiddleware
import time
from pdf_service import extract_text_from_pdf
from Ai import analyze_resume,improve_bullet
from schema import (
    AnalyzeResponse,
    Improve_Bullet_response,
    Improve_Bullet_request,
    JobRole,
    RoleKeywordsResponse,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed = time.perf_counter() - start
    response.headers["X-Process-Time"] = f"{elapsed:.4f}s"
    return response

ROLE_KEYWORDS = {
    JobRole.backend_developer: {
        "must_have_keywords": ["Python", "FastAPI", "REST API", "SQL", "PostgreSQL", "Git"],
        "bonus_keywords": ["Docker", "Redis", "Pytest", "CI/CD", "Kubernetes"],
    },
    JobRole.ai_engineer: {
        "must_have_keywords": ["Python", "LLM", "LangChain", "LangGraph", "RAG", "Prompt Engineering"],
        "bonus_keywords": ["FastAPI", "Vector Databases", "HuggingFace", "Docker", "Fine-tuning"],
    },
    JobRole.data_analyst: {
        "must_have_keywords": ["SQL", "Python", "Excel", "Pandas", "Power BI", "Data Visualization"],
        "bonus_keywords": ["Tableau", "A/B Testing", "NumPy", "Statistics", "ETL"],
    },
    JobRole.frontend_developer: {
        "must_have_keywords": ["HTML", "CSS", "JavaScript", "React", "TypeScript", "Git"],
        "bonus_keywords": ["Next.js", "Tailwind CSS", "Redux", "Testing Library", "Web Performance"],
    },
}


@app.get("/", status_code=status.HTTP_200_OK)
def home():
    return {
        "message": "This is a AI powered ATS system",
        "status": "OK",
    }


@app.post("/upload_pdf", status_code=status.HTTP_200_OK)
async def upload_pdf(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        text = extract_text_from_pdf(file_bytes, file.filename or "")
        return {
            "filename": file.filename,
            "word_count": len(text.split()),
            "text": text,
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    finally:
        await file.close()

@app.post("/analyze", response_model=AnalyzeResponse, status_code=status.HTTP_200_OK)
async def analyze_cv(
    file: UploadFile = File(...),
    job_description: str = Form(..., min_length=10),
):
    try:
        file_bytes = await file.read()
        text = extract_text_from_pdf(file_bytes, file.filename or "")
        ai_response = await analyze_resume(text,job_description)
        return AnalyzeResponse(
            filename=file.filename or "resume.pdf",
            word_count=len(text.split()),
            **ai_response.model_dump(),
        )       
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=str(e))
    finally:
        await file.close()


@app.post("/improve_bullet",response_model=Improve_Bullet_response,status_code=status.HTTP_200_OK)
async def improve_bull(data:Improve_Bullet_request):
    result = await improve_bullet(data.bullet,data.target_role)
    return result


@app.get("/keywords/{job_role}", response_model=RoleKeywordsResponse, status_code=status.HTTP_200_OK)
def get_role_keywords(job_role: JobRole):
    keywords = ROLE_KEYWORDS[job_role]
    return RoleKeywordsResponse(
        job_role=job_role.value,
        must_have_keywords=keywords["must_have_keywords"],
        bonus_keywords=keywords["bonus_keywords"],
    )