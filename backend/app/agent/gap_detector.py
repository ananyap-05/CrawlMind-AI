"""
CrawlMind AI - AI Research Gap Detector
Evaluates collected evidence against subtopics, calculates transparent coverage percentages,
and identifies missing research areas for targeted follow-up crawling.
"""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import ResearchSession
from app.models.intelligence import ResearchSubtopic
from app.models.crawl import CrawlJob, PageContent, URLItem
from app.agent.heuristics import extract_keywords, evaluate_text_relevance


class GapAnalysisReport:
    def __init__(
        self,
        subtopic_id: str,
        title: str,
        coverage_percent: float,
        evidence_count: int,
        status: str,
        gap_reason: str,
        recommended_queries: List[str]
    ):
        self.subtopic_id = subtopic_id
        self.title = title
        self.coverage_percent = coverage_percent
        self.evidence_count = evidence_count
        self.status = status
        self.gap_reason = gap_reason
        self.recommended_queries = recommended_queries

    def to_dict(self) -> Dict[str, Any]:
        return {
            "subtopic_id": self.subtopic_id,
            "title": self.title,
            "coverage_percent": self.coverage_percent,
            "evidence_count": self.evidence_count,
            "status": self.status,
            "gap_reason": self.gap_reason,
            "recommended_queries": self.recommended_queries
        }


class ResearchGapDetector:
    def evaluate_session_coverage(self, session_id: str, target_evidence_per_subtopic: int = 3) -> Dict[str, Any]:
        """
        Calculates research coverage for each subtopic:
        Coverage % = (Verified Supporting Pages / Target Sources) * 100
        Status: 'gap_detected' (<60%), 'researching' (60-89%), 'satisfied' (>=90%)
        """
        db = SessionLocal()
        try:
            subtopics = db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).all()
            if not subtopics:
                return {"overall_coverage_percent": 0.0, "gaps": [], "subtopics": []}

            # Retrieve all crawled pages for this session
            pages = (
                db.query(PageContent)
                .join(URLItem, PageContent.url_id == URLItem.id)
                .join(CrawlJob, URLItem.job_id == CrawlJob.id)
                .filter(CrawlJob.session_id == session_id)
                .all()
            )

            reports = []
            total_coverage_sum = 0.0

            for sub in subtopics:
                sub_keywords = extract_keywords(f"{sub.title} {sub.description or ''}")
                
                # Count pages that provide meaningful evidence for this subtopic
                matched_pages = []
                for p in pages:
                    score = evaluate_text_relevance(p.clean_text, sub_keywords)
                    if score >= 0.25 and p.word_count > 100:
                        matched_pages.append(p)

                evidence_count = len(matched_pages)
                coverage = min(1.0, evidence_count / target_evidence_per_subtopic)
                coverage_percent = round(coverage * 100.0, 1)
                total_coverage_sum += coverage_percent

                # Determine status and actionable gap description
                if coverage_percent < 50.0:
                    status = "gap_detected"
                    gap_reason = (
                        f"Insufficient evidence: Found {evidence_count} source(s), but {target_evidence_per_subtopic} "
                        f"are required to corroborate facts. Key missing dimensions: {', '.join(sub_keywords[:3])}."
                    )
                elif coverage_percent < 90.0:
                    status = "researching"
                    gap_reason = f"Moderate evidence ({evidence_count} sources). Additional sources recommended for depth."
                else:
                    status = "satisfied"
                    gap_reason = f"Adequate coverage achieved ({evidence_count} corroborating sources verified)."

                # Update DB state
                sub.current_coverage = coverage
                sub.status = status

                rec_queries = [f"{sub.title} research data", f"{sub.title} verified analysis"]
                reports.append(
                    GapAnalysisReport(
                        subtopic_id=sub.id,
                        title=sub.title,
                        coverage_percent=coverage_percent,
                        evidence_count=evidence_count,
                        status=status,
                        gap_reason=gap_reason,
                        recommended_queries=rec_queries
                    )
                )

            db.commit()
            overall_percent = round(total_coverage_sum / len(subtopics), 1) if subtopics else 0.0

            return {
                "overall_coverage_percent": overall_percent,
                "total_subtopics": len(subtopics),
                "gaps_count": sum(1 for r in reports if r.status == "gap_detected"),
                "subtopics": [r.to_dict() for r in reports]
            }
        finally:
            db.close()


gap_detector = ResearchGapDetector()
