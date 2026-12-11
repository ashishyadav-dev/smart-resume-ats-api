import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from schema import AtsAnalysisAI, Improve_Bullet_response

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

SYSTEM_PROMPT_FOR_RESUME = """
You are a strict, accurate Applicant Tracking System (ATS) and Senior Technical Recruiter.
Your job is to evaluate a candidate's resume against a given Job Description (JD).

Rules:
1. Give a realistic ats_score from 1 to 99 based on skill overlap, relevant experience, and project alignment.
2. In matched_keyword, list only skills/tools/concepts present in BOTH the resume and the JD.
3. In required_keyword, list important skills/requirements from the JD that are MISSING from the resume.
4. In improvments_tips, give concise, actionable changes the candidate should make to this specific resume.
5. Keep final_verdict crisp (1-2 sentences) summarizing fit and next step.
6. Base your evaluation ONLY on the provided resume text. Do not invent skills the candidate did not list.
""".strip()

IMPROVE_BULLET_PROMPT = """You are an expert ATS Resume Writer and Tech Career Coach.
Your job is to rewrite a weak resume bullet point into 3 strong, ATS-friendly, impact-driven versions tailored to the candidate's target role.
Rules:
1. In improved_versions, return exactly 3 distinct, concise bullet points.
2. Start each bullet with a strong action verb (e.g., Engineered, Architected, Automated, Optimized, Built).
3. Include relevant technical keywords for the target role and highlight measurable impact or clear outcomes (without inventing fake numbers — use placeholders like [X%] only if needed, or focus on concrete technical impact).
4. Keep each bullet crisp (1-2 lines max, no fluff).
5. In why_better, briefly explain (1-2 sentences) how these rewrites improve ATS visibility and recruiter impact over the original.
"""

def load_model():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        api_key=api_key,
        temperature=0.2,
    )

    return llm

async def analyze_resume(resume_text: str, job_description: str) -> AtsAnalysisAI:
    llm = load_model()
    structured_llm = llm.with_structured_output(AtsAnalysisAI)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT_FOR_RESUME),
        HumanMessage(
            content=f"JOB DESCRIPTION:\n{job_description}\n\nRESUME TEXT:\n{resume_text}"
        ),
    ]

    result: AtsAnalysisAI = await structured_llm.ainvoke(messages)
    return result

async def improve_bullet(bullet_point:str,target:str) -> Improve_Bullet_response:
    llm = load_model()
    stuctured_llm = llm.with_structured_output(Improve_Bullet_response)

    message = [
        SystemMessage(content=IMPROVE_BULLET_PROMPT),
        HumanMessage(
            content=f"BULLET POINT{bullet_point} AND TARGET ROLE IS {target}"
        )
    ]

    result: Improve_Bullet_response = await stuctured_llm.ainvoke(message)
    return result