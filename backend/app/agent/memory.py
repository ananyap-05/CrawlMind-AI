"""
CrawlMind AI - Research Memory Engine
Enables multi-turn research workflows and follow-up question answering.
Reuses relevant past session findings and determines when fresh web crawling is necessary.
"""

from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import ResearchSession
from app.models.crawl import PageContent, URLItem, CrawlJob
from app.agent.heuristics import extract_keywords, evaluate_text_relevance


class ResearchMemoryManager:
    def answer_followup_query(self, followup_query: str, current_session_id: str | None = None) -> Dict[str, Any]:
        """
        Searches across all past research sessions for relevant passages to answer a follow-up query:
        1. Identifies semantic keyword matches across stored PageContent.
        2. Ranks candidate passages by relevance.
        3. Separates known cached facts from knowledge gaps that require fresh crawling.
        """
        query_keywords = extract_keywords(followup_query)
        if not query_keywords:
            return {"error": "Query is too brief or contains only stopwords."}

        db = SessionLocal()
        try:
            # Query pages across sessions
            all_pages = db.query(PageContent).all()

            scored_passages = []
            for p in all_pages:
                score = evaluate_text_relevance(p.clean_text, query_keywords)
                if score > 0.15:
                    # Extract best matching paragraph
                    paragraphs = [par.strip() for par in p.clean_text.split("\n\n") if len(par.strip()) > 50]
                    best_par = ""
                    best_par_score = 0.0
                    for par in paragraphs:
                        ps = evaluate_text_relevance(par, query_keywords)
                        if ps > best_par_score:
                            best_par_score = ps
                            best_par = par

                    scored_passages.append({
                        "url": p.url,
                        "title": p.title,
                        "relevance_score": round(score, 2),
                        "passage": best_par or (p.clean_text[:300] + "..."),
                        "word_count": p.word_count,
                        "crawled_at": p.crawled_at.isoformat() if p.crawled_at else None
                    })

            scored_passages.sort(key=lambda x: x["relevance_score"], reverse=True)
            top_passages = scored_passages[:5]

            # Determine whether fresh crawling is needed
            has_sufficient_cached_data = len(top_passages) >= 2 and top_passages[0]["relevance_score"] >= 0.45
            
            recommendation = (
                "Sufficient relevant knowledge found in Research Memory. Existing sources answer this follow-up without re-crawling."
                if has_sufficient_cached_data
                else "Research Memory has partial or low coverage for this topic. Fresh multithreaded crawling is recommended to collect updated evidence."
            )

            suggested_search_seeds = [
                f"{followup_query} official overview",
                f"{followup_query} research report"
            ]

            return {
                "query": followup_query,
                "has_sufficient_cached_data": has_sufficient_cached_data,
                "recommendation": recommendation,
                "cached_passages_count": len(top_passages),
                "cached_passages": top_passages,
                "suggested_fresh_queries": suggested_search_seeds if not has_sufficient_cached_data else []
            }
        finally:
            db.close()


research_memory_manager = ResearchMemoryManager()
