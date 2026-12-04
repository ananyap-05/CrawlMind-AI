"""
CrawlMind AI - Advanced Endpoints
Website Change Intelligence, Research Memory, and Verified Report Generator.
"""

from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.agent.change_monitor import website_change_monitor
from app.agent.memory import research_memory_manager
from app.services.report_generator import report_generator

router = APIRouter()


class MemoryQueryRequest(BaseModel):
    query: str
    session_id: str | None = None


class MonitorCheckRequest(BaseModel):
    content_id: str


@router.post("/monitor/check")
def check_website_changes(payload: MonitorCheckRequest):
    """Recrawls a stored page, calculates text diffs, and logs version changes."""
    result = website_change_monitor.check_url_for_changes(payload.content_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/monitor/{content_id}/versions")
def get_website_versions(content_id: str):
    """Retrieves version history and diff summaries for a monitored page."""
    return website_change_monitor.get_version_history(content_id)


@router.post("/memory/query")
def query_research_memory(payload: MemoryQueryRequest):
    """Queries cross-session research memory to answer follow-up questions without repeat crawls."""
    return research_memory_manager.answer_followup_query(payload.query, payload.session_id)


@router.post("/sessions/{session_id}/report/generate")
def generate_report(session_id: str):
    """Generates an evidence-backed executive research report."""
    result = report_generator.generate_session_report(session_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/sessions/{session_id}/report")
def get_report(session_id: str):
    """Retrieves the latest generated report for a session."""
    report = report_generator.get_latest_report(session_id)
    if not report:
        raise HTTPException(status_code=404, detail="No report generated yet for this session")
    return report


@router.get("/sessions/{session_id}/report/html", response_class=Response)
def get_report_html(session_id: str):
    """Returns a standalone, styled HTML printable report ready for browser PDF export."""
    report = report_generator.get_latest_report(session_id)
    if not report:
        # Generate on the fly
        report = report_generator.generate_session_report(session_id)
        if "error" in report:
            raise HTTPException(status_code=404, detail="Unable to generate report")

    # Convert simple markdown headers/lists to clean HTML
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{report['title']}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.6; color: #1e293b; max-width: 860px; margin: 40px auto; padding: 0 20px; }}
  h1 {{ font-size: 26px; border-bottom: 2px solid #8b5cf6; padding-bottom: 8px; color: #0f172a; }}
  h2 {{ font-size: 20px; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-top: 30px; color: #1e1b4b; }}
  h3 {{ font-size: 16px; margin-top: 20px; color: #334155; }}
  p, li {{ font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 8px 12px; text-align: left; }}
  th {{ background: #f1f5f9; }}
  a {{ color: #7c3aed; text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: bold; background: #ede9fe; color: #6d28d9; }}
  @media print {{ body {{ margin: 0; padding: 0; }} }}
</style>
</head>
<body>
  <div style="float: right; text-align: right; font-size: 11px; color: #64748b;">
    <span class="badge">CrawlMind AI Verified</span><br>
    Generated: {report.get('generated_at', 'Recent')}
  </div>
  <pre style="white-space: pre-wrap; font-family: inherit;">{report['full_markdown']}</pre>
  <script>
    // Auto-trigger print dialog if requested
    if (window.location.search.includes('print=true')) {{
      window.print();
    }}
  </script>
</body>
</html>"""
    return Response(content=html_content, media_type="text/html")
