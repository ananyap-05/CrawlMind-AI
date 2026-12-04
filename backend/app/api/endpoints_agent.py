"""
CrawlMind AI - AI Research Agent Endpoints
Handles autonomous subtopic decomposition, human plan reviews, and research gap detection.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.session import ResearchSession
from app.models.intelligence import ResearchSubtopic
from app.models.crawl import CrawlJob
from app.schemas.agent_schemas import (
    GeneratePlanRequest,
    PlanResponse,
    UpdatePlanRequest,
    SubtopicDTO,
    GapAnalysisResponse
)
from app.agent.planner import research_planner
from app.agent.gap_detector import gap_detector
from app.agent.safety_controller import safety_controller
from app.api.endpoints_crawl import ACTIVE_ENGINES

router = APIRouter()


@router.post("/sessions/{session_id}/agent/plan", response_model=PlanResponse)
def generate_research_plan(session_id: str, payload: GeneratePlanRequest, db: Session = Depends(get_db)):
    """Autonomously decomposes a research topic into structured academic subtopics."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    subtopics = research_planner.generate_plan(session_id, payload.title, payload.user_query)
    
    db_subtopics = db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).all()
    return PlanResponse(
        session_id=session_id,
        title=session.title,
        subtopics=[SubtopicDTO.from_orm(s) for s in db_subtopics]
    )


@router.get("/sessions/{session_id}/agent/plan", response_model=PlanResponse)
def get_research_plan(session_id: str, db: Session = Depends(get_db)):
    """Retrieves current research plan subtopics for a session."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    db_subtopics = db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).all()
    return PlanResponse(
        session_id=session_id,
        title=session.title,
        subtopics=[SubtopicDTO.from_orm(s) for s in db_subtopics]
    )


@router.put("/sessions/{session_id}/agent/plan", response_model=PlanResponse)
def update_research_plan(session_id: str, payload: UpdatePlanRequest, db: Session = Depends(get_db)):
    """Allows user to review, edit, or customize subtopics before crawling."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Replace with updated subtopics
    db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).delete()
    for item in payload.subtopics:
        sub = ResearchSubtopic(
            session_id=session_id,
            title=item.title,
            description=item.description,
            target_coverage=item.target_coverage or 1.0,
            current_coverage=0.0,
            status="pending"
        )
        db.add(sub)
    db.commit()

    db_subtopics = db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).all()
    return PlanResponse(
        session_id=session_id,
        title=session.title,
        subtopics=[SubtopicDTO.from_orm(s) for s in db_subtopics]
    )


@router.get("/sessions/{session_id}/agent/gaps", response_model=GapAnalysisResponse)
def analyze_research_gaps(session_id: str):
    """Evaluates collected evidence against subtopics and identifies missing research areas."""
    report = gap_detector.evaluate_session_coverage(session_id)
    return GapAnalysisResponse(**report)


@router.post("/sessions/{session_id}/agent/request-gap-crawl")
def request_gap_crawl(session_id: str, requested_urls: List[str], db: Session = Depends(get_db)):
    """
    Autonomous agent requests targeted crawling to resolve identified research gaps.
    Safety Controller validates against crawl budget and SSRF security before enqueuing.
    """
    valid, approved_urls, reason = safety_controller.validate_crawl_request(session_id, requested_urls)
    if not valid:
        raise HTTPException(status_code=400, detail=reason)

    # Find active crawl engine for this session
    job = (
        db.query(CrawlJob)
        .filter(CrawlJob.session_id == session_id)
        .order_by(CrawlJob.started_at.desc())
        .first()
    )
    if not job:
        raise HTTPException(status_code=404, detail="No active crawl job found for this session")

    engine = ACTIVE_ENGINES.get(job.id)
    if not engine:
        raise HTTPException(status_code=400, detail="Crawl engine is not currently running")

    enqueued = []
    for u in approved_urls:
        ok, res = engine.queue.add_url(raw_url=u, depth=1, priority=90)
        if ok:
            enqueued.append(u)

    return {
        "status": "success",
        "enqueued_urls": enqueued,
        "enqueued_count": len(enqueued),
        "message": f"Successfully injected {len(enqueued)} targeted URLs into priority queue to resolve research gaps."
    }
