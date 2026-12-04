"""
CrawlMind AI - Intelligence Endpoints
Exposes Source Credibility, Contradiction Detection, Knowledge Graph, and Evidence Verification.
"""

from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.session import ResearchSession
from app.agent.credibility import source_credibility_evaluator
from app.agent.contradiction import contradiction_detector
from app.agent.knowledge_graph import knowledge_graph_builder
from app.agent.verifier import evidence_verifier

router = APIRouter()


@router.get("/sessions/{session_id}/intelligence/credibility")
def get_credibility_assessment(session_id: str, db: Session = Depends(get_db)):
    """Evaluates transparent credibility indicators (higher, moderate, lower) for all sources."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return source_credibility_evaluator.evaluate_session_sources(session_id)


@router.get("/sessions/{session_id}/intelligence/contradictions")
def get_contradictions(session_id: str, db: Session = Depends(get_db)):
    """Identifies contradictory metric claims across distinct sources."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return contradiction_detector.detect_session_contradictions(session_id)


@router.get("/sessions/{session_id}/intelligence/graph")
def get_knowledge_graph(session_id: str, db: Session = Depends(get_db)):
    """Builds interactive concept network nodes and evidence-backed edges."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return knowledge_graph_builder.build_session_graph(session_id)


@router.get("/sessions/{session_id}/intelligence/evidence")
def get_verified_evidence(session_id: str, db: Session = Depends(get_db)):
    """Returns claims validated against stored webpage content and confirmed URLs."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return evidence_verifier.verify_session_evidence(session_id)


@router.get("/sessions/{session_id}/intelligence/full-analysis")
def get_full_intelligence_analysis(session_id: str, db: Session = Depends(get_db)):
    """Aggregates credibility, contradictions, graph, and evidence into one unified payload."""
    session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    credibility = source_credibility_evaluator.evaluate_session_sources(session_id)
    contradictions = contradiction_detector.detect_session_contradictions(session_id)
    graph = knowledge_graph_builder.build_session_graph(session_id)
    evidence = evidence_verifier.verify_session_evidence(session_id)

    return {
        "session_id": session_id,
        "title": session.title,
        "credibility_count": len(credibility),
        "credibility": credibility,
        "contradictions_count": len(contradictions),
        "contradictions": contradictions,
        "graph": graph,
        "verified_evidence_count": len(evidence),
        "evidence": evidence
    }
