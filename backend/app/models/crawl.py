"""
CrawlMind AI - Crawl Job, URL Queue, and Content Models
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


class CrawlJob(Base):
    __tablename__ = "crawl_jobs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String(36), ForeignKey("research_sessions.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), default="idle")  # idle, running, paused, stopped, completed, failed
    worker_count = Column(Integer, default=4)
    active_workers = Column(Integer, default=0)
    total_discovered = Column(Integer, default=0)
    total_crawled = Column(Integer, default=0)
    total_failed = Column(Integer, default=0)
    
    started_at = Column(DateTime, nullable=True)
    paused_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    session = relationship("ResearchSession", back_populates="jobs")
    urls = relationship("URLItem", back_populates="job", cascade="all, delete-orphan")
    history = relationship("CrawlHistory", back_populates="job", cascade="all, delete-orphan")


class URLItem(Base):
    __tablename__ = "urls"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("crawl_jobs.id", ondelete="CASCADE"), nullable=False)
    raw_url = Column(Text, nullable=False)
    normalized_url = Column(String(1024), nullable=False)
    domain = Column(String(255), nullable=False)
    depth = Column(Integer, default=0)
    priority = Column(Integer, default=50)  # 1 to 100, higher = crawled earlier
    status = Column(String(50), default="pending")  # pending, crawling, completed, failed
    worker_id = Column(String(50), nullable=True)
    retry_count = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    
    discovered_at = Column(DateTime, default=datetime.utcnow)
    claimed_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    job = relationship("CrawlJob", back_populates="urls")
    content = relationship("PageContent", back_populates="url_item", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("job_id", "normalized_url", name="uq_job_normalized_url"),
        Index("ix_urls_status_priority", "status", "priority"),
        Index("ix_urls_domain", "domain"),
    )


class PageContent(Base):
    __tablename__ = "page_contents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    url_id = Column(String(36), ForeignKey("urls.id", ondelete="CASCADE"), nullable=False, unique=True)
    url = Column(String(1024), nullable=False)
    title = Column(String(500), nullable=True)
    clean_text = Column(Text, nullable=False)
    content_hash = Column(String(64), nullable=False, index=True)  # SHA-256
    word_count = Column(Integer, default=0)
    response_time_ms = Column(Float, default=0.0)
    http_status = Column(Integer, default=200)
    crawled_at = Column(DateTime, default=datetime.utcnow)
    
    url_item = relationship("URLItem", back_populates="content")
    versions = relationship("PageVersion", back_populates="content", cascade="all, delete-orphan")
    claims = relationship("ExtractedClaim", back_populates="page_content", cascade="all, delete-orphan")
    assessment = relationship("SourceAssessment", back_populates="page_content", uselist=False, cascade="all, delete-orphan")


class PageVersion(Base):
    __tablename__ = "page_versions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    content_id = Column(String(36), ForeignKey("page_contents.id", ondelete="CASCADE"), nullable=False)
    version_hash = Column(String(64), nullable=False)
    diff_summary = Column(Text, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    content = relationship("PageContent", back_populates="versions")


class CrawlHistory(Base):
    __tablename__ = "crawl_history"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("crawl_jobs.id", ondelete="CASCADE"), nullable=False)
    url = Column(String(1024), nullable=False)
    worker_id = Column(String(50), nullable=False)
    response_time_ms = Column(Float, nullable=False)
    status_code = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    job = relationship("CrawlJob", back_populates="history")
