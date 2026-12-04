"""
CrawlMind AI - Crawl Lifecycle and Session Endpoints
"""

from typing import List, Dict
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.session import get_db
from app.models.session import ResearchSession, CrawlBudget
from app.models.crawl import CrawlJob, URLItem, PageContent
from app.schemas.crawl_schemas import (
    CreateSessionRequest,
    SessionResponse,
    StartCrawlRequest,
    JobResponse,
    URLItemResponse,
    PageContentResponse,
    SystemStatsResponse
)
from app.crawler.engine import CrawlEngine
from app.api.websocket_hub import ws_manager

router = APIRouter()

# Global registry of active crawling engines
ACTIVE_ENGINES: Dict[str, CrawlEngine] = {}


@router.post("/sessions", response_model=SessionResponse)
def create_session(payload: CreateSessionRequest, db: Session = Depends(get_db)):
    """Creates a new research session with associated crawl budget limits."""
    session = ResearchSession(
        title=payload.title,
        user_query=payload.user_query,
        status="created"
    )
    db.add(session)
    db.flush()
    
    budget = CrawlBudget(
        session_id=session.id,
        max_pages=payload.max_pages or 25,
        max_depth=payload.max_depth or 2,
        max_workers=payload.max_workers or 4
    )
    db.add(budget)
    db.commit()
    db.refresh(session)
    return session


@router.get("/sessions", response_model=List[SessionResponse])
def list_sessions(db: Session = Depends(get_db)):
    """Lists all research sessions ordered by creation date."""
    return db.query(ResearchSession).order_by(ResearchSession.created_at.desc()).all()


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/sessions/{session_id}/crawl/start", response_model=JobResponse)
def start_crawl(session_id: str, payload: StartCrawlRequest, db: Session = Depends(get_db)):
    """Initializes and starts a multithreaded crawl job for a session."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    budget = session.budget
    workers = payload.worker_count or (budget.max_workers if budget else 4)
    max_pages = payload.max_pages or (budget.max_pages if budget else 25)
    max_depth = payload.max_depth if payload.max_depth is not None else (budget.max_depth if budget else 2)

    # Create job record in database
    job = CrawlJob(
        session_id=session_id,
        status="idle",
        worker_count=workers
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Initialize Engine
    engine = CrawlEngine(
        job_id=job.id,
        session_id=session_id,
        worker_count=workers,
        max_pages=max_pages,
        max_depth=max_depth,
        on_event=ws_manager.threadsafe_broadcast
    )
    
    # Enqueue seed URLs
    for url in payload.seed_urls:
        engine.queue.add_url(raw_url=url, depth=0, priority=100)
        
    ACTIVE_ENGINES[job.id] = engine
    
    # Launch worker thread pool
    engine.start()
    
    session.status = "running"
    db.commit()
    db.refresh(job)
    return job


@router.post("/jobs/{job_id}/pause")
def pause_job(job_id: str, db: Session = Depends(get_db)):
    """Pauses an active crawling job using thread synchronization events."""
    engine = ACTIVE_ENGINES.get(job_id)
    if not engine:
        raise HTTPException(status_code=404, detail="Active crawler engine not found for this job ID")
    engine.pause()
    return {"message": "Crawl job paused successfully", "job_id": job_id, "status": "paused"}


@router.post("/jobs/{job_id}/resume")
def resume_job(job_id: str, db: Session = Depends(get_db)):
    """Resumes a paused crawling job."""
    engine = ACTIVE_ENGINES.get(job_id)
    if not engine:
        # Check if job exists in DB to support recovery after server restart!
        job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        # Re-instantiate engine for recovery
        engine = CrawlEngine(
            job_id=job.id,
            session_id=job.session_id,
            worker_count=job.worker_count,
            on_event=ws_manager.threadsafe_broadcast
        )
        ACTIVE_ENGINES[job.id] = engine
        
    engine.resume()
    engine.start()
    return {"message": "Crawl job resumed successfully", "job_id": job_id, "status": "running"}


@router.post("/jobs/{job_id}/stop")
def stop_job(job_id: str):
    """Gracefully terminates worker threads for this crawl job."""
    engine = ACTIVE_ENGINES.get(job_id)
    if not engine:
        raise HTTPException(status_code=404, detail="Active crawler engine not found")
    engine.stop()
    return {"message": "Crawl job stopped", "job_id": job_id, "status": "stopped"}


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(CrawlJob).filter(CrawlJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/jobs/{job_id}/urls", response_model=List[URLItemResponse])
def get_job_urls(job_id: str, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(URLItem).filter(URLItem.job_id == job_id).order_by(URLItem.discovered_at.desc()).limit(limit).all()


@router.get("/jobs/{job_id}/content", response_model=List[PageContentResponse])
def get_job_content(job_id: str, limit: int = 50, db: Session = Depends(get_db)):
    pages = (
        db.query(PageContent)
        .join(URLItem, PageContent.url_id == URLItem.id)
        .filter(URLItem.job_id == job_id)
        .order_by(PageContent.crawled_at.desc())
        .limit(limit)
        .all()
    )
    results = []
    for p in pages:
        results.append(
            PageContentResponse(
                id=p.id,
                url=p.url,
                title=p.title,
                word_count=p.word_count,
                response_time_ms=p.response_time_ms,
                http_status=p.http_status,
                content_hash=p.content_hash,
                crawled_at=p.crawled_at,
                clean_text_snippet=p.clean_text[:250] + ("..." if len(p.clean_text) > 250 else "")
            )
        )
    return results


@router.get("/stats", response_model=SystemStatsResponse)
def get_system_stats(db: Session = Depends(get_db)):
    """Returns live backend metric counts for dashboard cards."""
    total_sessions = db.query(func.count(ResearchSession.id)).scalar() or 0
    total_urls = db.query(func.count(URLItem.id)).scalar() or 0
    total_crawled = db.query(func.count(PageContent.id)).scalar() or 0
    active_jobs = db.query(func.count(CrawlJob.id)).filter(CrawlJob.status == "running").scalar() or 0

    return SystemStatsResponse(
        total_sessions=total_sessions,
        total_discovered_urls=total_urls,
        total_crawled_pages=total_crawled,
        active_jobs=active_jobs
    )
