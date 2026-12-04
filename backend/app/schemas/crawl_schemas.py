"""
CrawlMind AI - Pydantic Request & Response Schemas
"""

from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    title: str = Field(..., example="Solid-State Battery Research")
    user_query: str = Field(..., example="Commercial viability and environmental impact of solid-state EV batteries")
    max_pages: Optional[int] = Field(25, ge=1, le=100)
    max_depth: Optional[int] = Field(2, ge=0, le=5)
    max_workers: Optional[int] = Field(4, ge=1, le=16)
    starting_urls: Optional[List[str]] = Field(default_factory=list)


class BudgetResponse(BaseModel):
    max_pages: int
    max_depth: int
    max_workers: int
    pages_crawled: int

    class Config:
        from_attributes = True


class SessionResponse(BaseModel):
    id: str
    title: str
    user_query: str
    status: str
    created_at: datetime
    budget: Optional[BudgetResponse] = None

    class Config:
        from_attributes = True


class StartCrawlRequest(BaseModel):
    worker_count: Optional[int] = Field(4, ge=1, le=16)
    max_pages: Optional[int] = Field(25, ge=1, le=100)
    max_depth: Optional[int] = Field(2, ge=0, le=5)
    seed_urls: List[str] = Field(default_factory=list)


class JobResponse(BaseModel):
    id: str
    session_id: str
    status: str
    worker_count: int
    active_workers: int
    total_discovered: int
    total_crawled: int
    total_failed: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class URLItemResponse(BaseModel):
    id: str
    raw_url: str
    normalized_url: str
    domain: str
    depth: int
    priority: int
    status: str
    worker_id: Optional[str] = None
    retry_count: int
    error_message: Optional[str] = None
    discovered_at: datetime

    class Config:
        from_attributes = True


class PageContentResponse(BaseModel):
    id: str
    url: str
    title: Optional[str] = None
    word_count: int
    response_time_ms: float
    http_status: int
    content_hash: str
    crawled_at: datetime
    clean_text_snippet: Optional[str] = None

    class Config:
        from_attributes = True


class SystemStatsResponse(BaseModel):
    total_sessions: int
    total_discovered_urls: int
    total_crawled_pages: int
    active_jobs: int
