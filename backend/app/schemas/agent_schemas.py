"""
CrawlMind AI - AI Agent Request & Response Schemas
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class SubtopicDTO(BaseModel):
    id: Optional[str] = None
    title: str
    description: Optional[str] = None
    target_coverage: Optional[float] = 1.0
    current_coverage: Optional[float] = 0.0
    status: Optional[str] = "pending"

    class Config:
        from_attributes = True


class GeneratePlanRequest(BaseModel):
    title: str = Field(..., example="Solid-State Batteries")
    user_query: str = Field(..., example="Commercial viability and environmental impact")


class PlanResponse(BaseModel):
    session_id: str
    title: str
    subtopics: List[SubtopicDTO]


class UpdatePlanRequest(BaseModel):
    subtopics: List[SubtopicDTO]


class GapSubtopicReport(BaseModel):
    subtopic_id: str
    title: str
    coverage_percent: float
    evidence_count: int
    status: str
    gap_reason: str
    recommended_queries: List[str]


class GapAnalysisResponse(BaseModel):
    overall_coverage_percent: float
    total_subtopics: int
    gaps_count: int
    subtopics: List[GapSubtopicReport]
