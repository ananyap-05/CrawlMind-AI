"""
CrawlMind AI - Website Change Intelligence Engine
Monitors target webpages, captures versions, detects added/removed/modified text,
and generates automated change summaries with version history.
"""

import difflib
import hashlib
from datetime import datetime
from typing import Dict, Any, List, Optional
import httpx
from sqlalchemy.orm import Session
from app.config import settings
from app.db.session import SessionLocal
from app.models.crawl import PageContent, PageVersion, URLItem
from app.extraction.parser import extract_content_and_links
from app.core.security import is_safe_url


class WebsiteChangeMonitor:
    def check_url_for_changes(self, content_id: str) -> Dict[str, Any]:
        """
        Recrawls a previously stored page, calculates text diffs against stored version,
        and saves a new PageVersion record if changes are detected.
        """
        db = SessionLocal()
        try:
            page = db.query(PageContent).filter(PageContent.id == content_id).first()
            if not page:
                return {"error": "PageContent not found"}

            safe, reason = is_safe_url(page.url)
            if not safe:
                return {"error": f"Security restriction: {reason}"}

            # Fetch fresh version
            headers = {"User-Agent": settings.USER_AGENT}
            with httpx.Client(timeout=10.0, follow_redirects=True, headers=headers) as client:
                resp = client.get(page.url)
                if resp.status_code != 200:
                    return {"error": f"Recrawl returned HTTP status {resp.status_code}"}
                fresh_extracted = extract_content_and_links(page.url, resp.text, resp.status_code)

            old_text = page.clean_text
            new_text = fresh_extracted.clean_text
            old_hash = page.content_hash
            new_hash = fresh_extracted.content_hash

            if old_hash == new_hash:
                return {
                    "has_changed": False,
                    "message": "Content is identical to current stored version.",
                    "checked_at": datetime.utcnow().isoformat(),
                    "old_hash": old_hash,
                    "new_hash": new_hash
                }

            # Calculate detailed text differences
            old_lines = old_text.splitlines()
            new_lines = new_text.splitlines()
            diff = list(difflib.unified_diff(old_lines, new_lines, lineterm=""))

            added_lines = [l[1:].strip() for l in diff if l.startswith("+") and not l.startswith("+++")]
            removed_lines = [l[1:].strip() for l in diff if l.startswith("-") and not l.startswith("---")]

            summary_points = []
            if added_lines:
                summary_points.append(f"Added {len(added_lines)} new statements/sections.")
            if removed_lines:
                summary_points.append(f"Removed {len(removed_lines)} previous statements.")

            summary_text = f"Content updated: {' '.join(summary_points)}"

            # Save old state to PageVersion history
            version = PageVersion(
                content_id=page.id,
                version_hash=old_hash,
                diff_summary=summary_text,
                recorded_at=datetime.utcnow()
            )
            db.add(version)

            # Update PageContent to latest
            page.clean_text = new_text
            page.content_hash = new_hash
            page.title = fresh_extracted.title
            page.word_count = fresh_extracted.word_count
            page.crawled_at = datetime.utcnow()
            db.commit()

            return {
                "has_changed": True,
                "summary": summary_text,
                "added_count": len(added_lines),
                "removed_count": len(removed_lines),
                "added_sample": added_lines[:5],
                "removed_sample": removed_lines[:5],
                "old_hash": old_hash,
                "new_hash": new_hash,
                "updated_at": page.crawled_at.isoformat()
            }
        finally:
            db.close()

    def get_version_history(self, content_id: str) -> List[Dict[str, Any]]:
        """Returns all recorded historical versions and diff summaries for a page."""
        db = SessionLocal()
        try:
            versions = (
                db.query(PageVersion)
                .filter(PageVersion.content_id == content_id)
                .order_by(PageVersion.recorded_at.desc())
                .all()
            )
            return [
                {
                    "id": v.id,
                    "version_hash": v.version_hash,
                    "diff_summary": v.diff_summary,
                    "recorded_at": v.recorded_at.isoformat() if v.recorded_at else None
                }
                for v in versions
            ]
        finally:
            db.close()


website_change_monitor = WebsiteChangeMonitor()
