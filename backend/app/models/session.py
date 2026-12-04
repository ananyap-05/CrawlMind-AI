"""
CrawlMind AI - Session & Budget Models
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.session import Base


class ResearchSession(Base):
    __tablename__ = "research_sessions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    user_query = Column(Text, nullable=False)
    status = Column(String(50), default="created")  # created, planning, running, paused, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    budget = relationship("CrawlBudget", back_populates="session", uselist=False, cascade="all, delete-orphan")
    jobs = relationship("CrawlJob", back_populates="session", cascade="all, delete-orphan")
    subtopics = relationship("ResearchSubtopic", back_populates="session", cascade="all, delete-orphan")


class CrawlBudget(Base):
    __tablename__ = "crawl_budgets"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Limits
    max_pages = Column(Integer, default=25)
    max_depth = Column(Integer, default=2)
    max_workers = Column(Integer, default=4)
    max_duration_seconds = Column(Integer, default=600)  # 10 minutes default
    max_ai_requests = Column(Integer, default=30)
    
    # Usage counters
    pages_crawled = Column(Integer, default=0)
    duration_elapsed_seconds = Column(Float, default=0.0)
    ai_requests_used = Column(Integer, default=0)
    
    session = relationship("ResearchSession", back_populates="budget")
