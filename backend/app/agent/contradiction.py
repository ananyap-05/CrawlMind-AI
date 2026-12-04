"""
CrawlMind AI - Cross-Source Contradiction Detection Engine
Identifies conflicting claims across distinct sources, presents both statements
with clickable references, and explains contextual differences without bias.
"""

import re
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.crawl import PageContent, URLItem, CrawlJob
from app.models.intelligence import ExtractedClaim, Contradiction


class ContradictionDetector:
    def extract_claims(self, text: str, max_claims: int = 6) -> List[str]:
        """
        Extracts salient factual statements containing numerical metrics, dates,
        percentages, or empirical comparisons.
        """
        sentences = re.split(r"(?<=[.!?])\s+", text)
        factual_patterns = [
            r"\b\d+(\.\d+)?\s*(%|percent|kwh|wh/kg|dollars|\$|gw|mw|celsius|km|miles)\b",
            r"\b(forecast|projected|expected|costs?|density|efficiency|reaches|by 20\d\d)\b",
            r"\b(superior to|lower than|exceeds|record of|breakthrough)\b"
        ]

        claims = []
        for s in sentences:
            s_clean = s.strip()
            if 40 < len(s_clean) < 250:
                if any(re.search(pat, s_clean, re.IGNORECASE) for pat in factual_patterns):
                    if s_clean not in claims:
                        claims.append(s_clean)
                        if len(claims) >= max_claims:
                            break
        return claims

    def detect_session_contradictions(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Scans all crawled pages in a research session:
        1. Extracts claims and saves them to DB.
        2. Compares claims across different domain sources.
        3. Flags metric or timeline discrepancies.
        """
        db = SessionLocal()
        try:
            pages = (
                db.query(PageContent)
                .join(URLItem, PageContent.url_id == URLItem.id)
                .join(CrawlJob, URLItem.job_id == CrawlJob.id)
                .filter(CrawlJob.session_id == session_id)
                .all()
            )

            if len(pages) < 2:
                return []

            # Extract and persist claims for each page
            all_page_claims: List[Tuple[PageContent, List[ExtractedClaim]]] = []
            for p in pages:
                raw_claims = self.extract_claims(p.clean_text)
                db_claims = []
                for rc in raw_claims:
                    claim = ExtractedClaim(
                        content_id=p.id,
                        claim_text=rc,
                        evidence_snippet=rc,
                        confidence_score=0.85
                    )
                    db.add(claim)
                    db_claims.append(claim)
                all_page_claims.append((p, db_claims))
            db.commit()

            # Cross-compare claims between distinct pages
            contradictions_found = []
            
            # Metric keywords to identify common topic comparison
            comparison_topics = [
                ("cost", "pricing and economic projections"),
                ("density", "energy or performance density metrics"),
                ("20", "timeline and commercial delivery schedules"),
                ("efficiency", "operating efficiency measurements"),
                ("safety", "safety risk profiles and hazard limits")
            ]

            for i in range(len(all_page_claims)):
                page_a, claims_a = all_page_claims[i]
                for j in range(i + 1, len(all_page_claims)):
                    page_b, claims_b = all_page_claims[j]
                    if page_a.url == page_b.url:
                        continue

                    for ca in claims_a:
                        for cb in claims_b:
                            # Check if both claims discuss the same metric topic
                            for keyword, topic_desc in comparison_topics:
                                if keyword in ca.claim_text.lower() and keyword in cb.claim_text.lower():
                                    # Extract numbers if present to check for numeric variance
                                    nums_a = re.findall(r"\b\d+(\.\d+)?\b", ca.claim_text)
                                    nums_b = re.findall(r"\b\d+(\.\d+)?\b", cb.claim_text)

                                    if nums_a and nums_b and nums_a[0] != nums_b[0]:
                                        summary = f"Discrepancy identified regarding {topic_desc}."
                                        context = (
                                            f"Source A reports '{nums_a[0]}' whereas Source B reports '{nums_b[0]}'. "
                                            "Differences may reflect laboratory prototypes vs real-world industrial conditions, "
                                            "or differing baseline dates."
                                        )

                                        # Record contradiction
                                        conflict = Contradiction(
                                            session_id=session_id,
                                            claim_a_id=ca.id,
                                            claim_b_id=cb.id,
                                            conflict_summary=summary,
                                            context_difference=context,
                                            confidence=0.82
                                        )
                                        db.add(conflict)

                                        contradictions_found.append({
                                            "topic": topic_desc.title(),
                                            "source_a": {"url": page_a.url, "title": page_a.title, "claim": ca.claim_text},
                                            "source_b": {"url": page_b.url, "title": page_b.title, "claim": cb.claim_text},
                                            "conflict_summary": summary,
                                            "context_difference": context
                                        })
                                        break  # Move to next claim pair
            db.commit()
            return contradictions_found
        finally:
            db.close()


contradiction_detector = ContradictionDetector()
