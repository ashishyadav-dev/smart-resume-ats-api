from pydantic import BaseModel, Field
from typing import Annotated,List
from enum import Enum

class AtsAnalysisAI(BaseModel):
    ats_score:Annotated[int,Field(...,ge=0,le=100,description="Score for the CV given by Ai")]
    matched_keyword:Annotated[List[str],Field(...,description="Keywords that matches with the JD requirements")]
    missing_keywords:Annotated[List[str],Field(...,description="missing_keywords according to the JD")]
    improvments_tips:Annotated[str,Field(...,description="Tips to improve the resume")]
    final_verdict:Annotated[List[str],Field(...,description="Final ai verdict on the uploaded resume")]

class AnalyzeResponse(AtsAnalysisAI):
    filename:str
    word_count:int

class Improve_Bullet_request(BaseModel):
    bullet:Annotated[str,Field(...,description="Bullet point the user wanted to be improved",min_length=10)]
    target_role:Annotated[str,Field(...,description="Target role for which the bullet point is being improved")]

class Improve_Bullet_response(BaseModel):
    improved_bullet:Annotated[str,Field(...,description="Improved bullet point for the target role")]
    why_better:Annotated[str,Field(...,description="Explanation of why the improved bullet point is better than the original one")]

class RoleKeywordsResponse(BaseModel):
    job_role: str
    must_have_keywords: List[str]
    bonus_keywords: List[str]

class JobRole(str, Enum):
    backend_developer = "backend-developer"
    ai_engineer = "ai-engineer"
    data_analyst = "data-analyst"
    frontend_developer = "frontend-developer"