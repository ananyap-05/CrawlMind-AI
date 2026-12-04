"""
CrawlMind AI - Intelligence & Knowledge Models
Subtopics, Credibility Assessments, Claims, Contradictions, and Knowledge Graph
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.db.session import Base


class ResearchSubtopic(Base):
    __tablename__ = "research_subtopics"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_coverage = Column(Float, default=1.0)  # desired evidence density
    current_coverage = Column(Float, default=0.0)  # 0.0 to 1.0 (0% to 100%)
    status = Column(String(50), default="pending")  # pending, researching, satisfied, gap_detected
    
    session = relationship("ResearchSession", back_populates="subtopics")
    claims = relationship("ExtractedClaim", back_populates="subtopic")


class SourceAssessment(Base):
    __tablename__ = "source_assessments"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content_id = Column(String(36), ForeignKey("page_contents.id", ondelete="CASCADE"), nullable=False, unique=True)
    credibility_tier = Column(String(50), default="moderate")  # higher, moderate, lower
    score = Column(Float, default=0.5)  # 0.0 to 1.0
    reasoning = Column(Text, nullable=True)
    has_citations = Column(Boolean, default=False)
    has_author = Column(Boolean, default=False)
    is_opinion = Column(Boolean, default=False)
    evaluated_at = Column(DateTime, default=datetime.utcnow)
    
    page_content = relationship("PageContent", back_populates="assessment")


class ExtractedClaim(Base):
    __tablename__ = "extracted_claims"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content_id = Column(String(36), ForeignKey("page_contents.id", ondelete="CASCADE"), nullable=False)
    subtopic_id = Column(String(36), ForeignKey("research_subtopics.id", ondelete="SET NULL"), nullable=True)
    claim_text = Column(Text, nullable=False)
    evidence_snippet = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.8)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    page_content = relationship("PageContent", back_populates="claims")
    subtopic = relationship("ResearchSubtopic", back_populates="claims")


class Contradiction(Base):
    __tablename__ = "contradictions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    claim_a_id = Column(String(36), ForeignKey("extracted_claims.id", ondelete="CASCADE"), nullable=False)
    claim_b_id = Column(String(36), ForeignKey("extracted_claims.id", ondelete="CASCADE"), nullable=False)
    conflict_summary = Column(Text, nullable=False)
    context_difference = Column(Text, nullable=True)
    confidence = Column(Float, default=0.85)
    flagged_at = Column(DateTime, default=datetime.utcnow)


class KnowledgeEntity(Base):
    __tablename__ = "knowledge_entities"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    category = Column(String(100), default="concept")  # concept, technology, organization, metric
    mention_count = Column(Integer, default=1)


class KnowledgeRelationship(Base):
    __tablename__ = "knowledge_relationships"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    source_entity_id = Column(String(36), ForeignKey("knowledge_entities.id", ondelete="CASCADE"), nullable=False)
    target_entity_id = Column(String(36), ForeignKey("knowledge_entities.id", ondelete="CASCADE"), nullable=False)
    relation_label = Column(String(100), nullable=False)  # e.g., "accelerates", "enables", "conflicts_with"
    evidence_snippet = Column(Text, nullable=True)


class AIReport(Base):
    __tablename__ = "ai_reports"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    executive_summary = Column(Text, nullable=False)
    full_markdown = Column(Text, nullable=False)
    verified_citations_json = Column(Text, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)
