from pydantic import BaseModel
from typing import List


class AIOpportunityResult(BaseModel):
    description: str
    ai_capability: str
    automation_potential: str
    human_involvement: str
    business_benefit: str
    risk: str
    role_impact: str
    skill_impact: List[str]


class ActivityAnalysisResult(BaseModel):
    activity_name: str
    description: str
    ai_opportunity: AIOpportunityResult


class AIAnalysisResult(BaseModel):
    process_name: str
    summary: str
    activities: List[ActivityAnalysisResult]


class ProcessAnalysisResult(BaseModel):
    process_id: int
    process_name: str
    summary: str
    opportunities: list