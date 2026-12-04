"""
CrawlMind AI - API Router Aggregator
"""

from fastapi import APIRouter
from app.api import endpoints_crawl, endpoints_agent, endpoints_intelligence, endpoints_advanced

api_router = APIRouter()
api_router.include_router(endpoints_crawl.router, tags=["Crawling & Sessions"])
api_router.include_router(endpoints_agent.router, tags=["AI Research Agent"])
api_router.include_router(endpoints_intelligence.router, tags=["Research Intelligence"])
api_router.include_router(endpoints_advanced.router, tags=["Advanced AI Features"])
