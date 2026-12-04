"""
CrawlMind AI - Source Credibility Assessment Engine
Transparently evaluates publisher identity, citations, opinion markers,
and assigns Higher / Moderate / Lower confidence tiers with detailed reasoning.
"""

import re
from urllib.parse import urlparse
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.crawl import PageContent, URLItem, CrawlJob
from app.models.intelligence import SourceAssessment

# Domain reputation heuristics
HIGH_CREDIBILITY_DOMAINS = {
    "wikipedia.org", "mit.edu", "stanford.edu", "harvard.edu", "nature.com",
    "science.org", "ieee.org", "acm.org", "arxiv.org", "nih.gov", "nasa.gov",
    "who.int", "reuters.com", "bbc.com", "apnews.com"
}

OPINION_MARKERS = [
    r"\bin my opinion\b", r"\bwe believe\b", r"\bi feel\b", r"\bsponsored\b",
    r"\baffiliate link\b", r"\bbuy now\b", r"\bspecial discount\b", r"\branking the best\b"
]

CITATION_MARKERS = [
    r"\[\d+\]", r"\bdoi:\b", r"\bet al\.\b", r"\breferences\b", r"\bbibliography\b",
    r"\bpublished in\b", r"\bpeer-reviewed\b"
]


class SourceCredibilityEvaluator:
    def assess_page(self, url: str, title: str, text: str) -> Dict[str, Any]:
        """
        Evaluates a source using transparent indicators:
        - Domain classification (.edu, .gov, peer-reviewed, tech press)
        - Citation & reference presence
        - Opinion / commercial promotional bias
        - Length and academic vocabulary
        """
        parsed = urlparse(url)
        domain = parsed.netloc.lower().split(":")[0]
        while domain.count(".") > 1:
            domain = domain.split(".", 1)[1]  # normalize subdomain

        score = 0.5  # Baseline moderate score
        reasons = []

        # 1. Domain Reputation Check
        has_academic_tld = any(url.endswith(tld) or f".{tld}/" in url for tld in ["edu", "gov", "ac.uk", "org"])
        is_known_high = any(d in url for d in HIGH_CREDIBILITY_DOMAINS)

        if is_known_high or has_academic_tld:
            score += 0.25
            reasons.append("Recognized academic, scientific, or institutional publisher domain.")
        else:
            reasons.append("General web publisher or commercial domain.")

        # 2. Citations & References Check
        has_citations = any(re.search(pat, text, re.IGNORECASE) for pat in CITATION_MARKERS)
        if has_citations:
            score += 0.2
            reasons.append("Contains formal citations, bibliographic references, or DOI identifiers.")
        else:
            reasons.append("No explicit formal citations or bibliographic links detected.")

        # 3. Opinion & Promotional Check
        is_opinion = any(re.search(pat, text, re.IGNORECASE) for pat in OPINION_MARKERS)
        if is_opinion:
            score -= 0.2
            reasons.append("Detected promotional phrasing, affiliate markers, or subjective opinion language.")
        else:
            reasons.append("Expository and factual presentation without overt promotional bias.")

        # 4. Content Depth Check
        word_count = len(text.split())
        if word_count > 600:
            score += 0.1
            reasons.append(f"Substantial article depth ({word_count} words).")
        elif word_count < 200:
            score -= 0.15
            reasons.append("Short content excerpt with limited explanatory depth.")

        # Final Tier Assignment (Clamp between 0.1 and 0.95)
        final_score = max(0.1, min(0.95, round(score, 2)))
        if final_score >= 0.70:
            tier = "higher"
        elif final_score >= 0.40:
            tier = "moderate"
        else:
            tier = "lower"

        return {
            "credibility_tier": tier,
            "score": final_score,
            "reasoning": " ".join(reasons),
            "has_citations": has_citations,
            "is_opinion": is_opinion,
            "has_author": "by " in text[:500].lower() or "author" in text[:500].lower()
        }

    def evaluate_session_sources(self, session_id: str) -> List[Dict[str, Any]]:
        """Evaluates all crawled pages for a research session and stores results in DB."""
        db = SessionLocal()
        try:
            pages = (
                db.query(PageContent)
                .join(URLItem, PageContent.url_id == URLItem.id)
                .join(CrawlJob, URLItem.job_id == CrawlJob.id)
                .filter(CrawlJob.session_id == session_id)
                .all()
            )

            results = []
            for page in pages:
                assessment_data = self.assess_page(page.url, page.title or "", page.clean_text)
                
                # Check if assessment already exists
                existing = db.query(SourceAssessment).filter(SourceAssessment.content_id == page.id).first()
                if not existing:
                    assessment = SourceAssessment(
                        content_id=page.id,
                        credibility_tier=assessment_data["credibility_tier"],
                        score=assessment_data["score"],
                        reasoning=assessment_data["reasoning"],
                        has_citations=assessment_data["has_citations"],
                        is_opinion=assessment_data["is_opinion"],
                        has_author=assessment_data["has_author"]
                    )
                    db.add(assessment)
                else:
                    existing.credibility_tier = assessment_data["credibility_tier"]
                    existing.score = assessment_data["score"]
                    existing.reasoning = assessment_data["reasoning"]

                results.append({
                    "content_id": page.id,
                    "url": page.url,
                    "title": page.title,
                    "word_count": page.word_count,
                    "crawled_at": page.crawled_at.isoformat() if page.crawled_at else None,
                    **assessment_data
                })

            db.commit()
            return results
        finally:
            db.close()


source_credibility_evaluator = SourceCredibilityEvaluator()
