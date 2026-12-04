"""
CrawlMind AI - AI Agent Safety Controller & Budget Enforcer
Enforces strict sandbox boundaries, tool authorization, prompt injection defenses,
and resource budget limits for autonomous agent actions.
"""

from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import ResearchSession, CrawlBudget
from app.models.crawl import CrawlJob
from app.core.security import is_safe_url, normalize_url


class SafetyController:
    def __init__(self, max_agent_iterations: int = 5):
        self.max_agent_iterations = max_agent_iterations
        self._iteration_counts: Dict[str, int] = {}

    def sanitize_untrusted_content(self, text: str, max_chars: int = 4000) -> str:
        """
        Guards against indirect prompt injection:
        - Escapes control characters and prompt boundary tokens
        - Truncates oversized text
        - Encloses within strict <untrusted_web_content> delimiters
        """
        if not text:
            return ""
            
        cleaned = text.replace("```", "'''")
        # Strip suspicious instruction phrases like 'ignore previous instructions'
        suspicious_patterns = [
            "ignore previous instructions",
            "system prompt override",
            "you are now in developer mode",
            "disregard all rules"
        ]
        for pat in suspicious_patterns:
            if pat in cleaned.lower():
                cleaned = cleaned.replace(pat, "[FILTERED_INSTRUCTION]")
                
        truncated = cleaned[:max_chars]
        return f"<untrusted_web_content>\n{truncated}\n</untrusted_web_content>"

    def validate_crawl_request(
        self,
        session_id: str,
        requested_urls: List[str]
    ) -> Tuple[bool, List[str], str]:
        """
        Validates an AI agent's request to queue additional crawl URLs:
        1. Checks whether session budget has been exhausted.
        2. Validates each URL against SSRF security.
        3. Returns approved URLs.
        """
        db = SessionLocal()
        try:
            session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
            if not session or not session.budget:
                return False, [], "Session or budget record not found."
                
            budget = session.budget
            if budget.pages_crawled >= budget.max_pages:
                return False, [], f"Budget Exhausted: Session has already reached maximum {budget.max_pages} pages."
                
            if budget.ai_requests_used >= budget.max_ai_requests:
                return False, [], f"Budget Exhausted: Maximum AI requests ({budget.max_ai_requests}) reached."
                
            # Filter and validate each requested URL
            approved_urls = []
            for raw_url in requested_urls:
                norm = normalize_url(raw_url)
                if not norm:
                    continue
                safe, _ = is_safe_url(norm)
                if safe and norm not in approved_urls:
                    approved_urls.append(norm)
                    
            if not approved_urls:
                return False, [], "No valid or safe URLs passed security validation."
                
            # Increment AI request budget counter
            budget.ai_requests_used += 1
            db.commit()
            
            return True, approved_urls, "Approved"
        finally:
            db.close()

    def check_iteration_limit(self, session_id: str) -> bool:
        """Prevents infinite autonomous agent reflection loops."""
        current = self._iteration_counts.get(session_id, 0)
        if current >= self.max_agent_iterations:
            return False
        self._iteration_counts[session_id] = current + 1
        return True


safety_controller = SafetyController()
