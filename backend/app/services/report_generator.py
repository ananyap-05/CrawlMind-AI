"""
CrawlMind AI - Research Report Generator
Synthesizes verified evidence, subtopic analyses, source credibility ratings,
and cross-source contradictions into an executive report with Markdown & PDF/HTML exports.
"""

import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import ResearchSession
from app.models.intelligence import ResearchSubtopic, SourceAssessment, Contradiction, AIReport
from app.models.crawl import PageContent, URLItem, CrawlJob
from app.agent.credibility import source_credibility_evaluator
from app.agent.contradiction import contradiction_detector
from app.agent.gap_detector import gap_detector


class ResearchReportGenerator:
    def generate_session_report(self, session_id: str) -> Dict[str, Any]:
        """Generates an evidence-backed comprehensive research report for a session."""
        db = SessionLocal()
        try:
            session = db.query(ResearchSession).filter(ResearchSession.id == session_id).first()
            if not session:
                return {"error": "Session not found"}

            subtopics = db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).all()
            
            pages = (
                db.query(PageContent)
                .join(URLItem, PageContent.url_id == URLItem.id)
                .join(CrawlJob, URLItem.job_id == CrawlJob.id)
                .filter(CrawlJob.session_id == session_id)
                .all()
            )

            # Retrieve credibility, contradictions, and gaps
            credibility_data = source_credibility_evaluator.evaluate_session_sources(session_id)
            contradictions = contradiction_detector.detect_session_contradictions(session_id)
            gaps_info = gap_detector.evaluate_session_coverage(session_id)

            # Build Executive Summary
            exec_summary = (
                f"This research report compiles findings on '{session.title}', investigating: {session.user_query}. "
                f"The multithreaded crawling engine collected and analyzed {len(pages)} unique web documents. "
                f"Overall research coverage stands at {gaps_info['overall_coverage_percent']}%, with "
                f"{len(subtopics) - gaps_info['gaps_count']} of {len(subtopics)} subtopics satisfying evidence density criteria."
            )

            # Build Full Markdown
            md_lines = [
                f"# Research Report: {session.title}",
                f"**Generated:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}  ",
                f"**Platform:** CrawlMind AI Autonomous Research & Multithreaded Engine  ",
                f"**Research Objective:** {session.user_query}  ",
                "",
                "---",
                "",
                "## 1. Executive Summary",
                exec_summary,
                "",
                "---",
                "",
                "## 2. Subtopic Coverage & Detailed Evidence",
            ]

            for sub in subtopics:
                md_lines.append(f"### {sub.title}")
                md_lines.append(f"**Coverage:** {round(sub.current_coverage * 100, 1)}% | **Status:** {sub.status.upper()}")
                if sub.description:
                    md_lines.append(f"*{sub.description}*")
                md_lines.append("")

                # Match sample pages discussing this subtopic
                matched_pages = [p for p in pages if any(w in p.clean_text.lower() for w in sub.title.lower().split()[:3])]
                if matched_pages:
                    md_lines.append("**Key Evidence Passages:**")
                    for mp in matched_pages[:2]:
                        snippet = mp.clean_text[:280].replace("\n", " ").strip()
                        md_lines.append(f"- \"{snippet}...\" — Source: [{mp.title or mp.url}]({mp.url})")
                else:
                    md_lines.append("*No corroborating sources found. Flagged as research gap.*")
                md_lines.append("")

            # Section 3: Contradiction Analysis
            md_lines.append("---")
            md_lines.append("## 3. Cross-Source Contradictions & Discrepancies")
            if contradictions:
                for c in contradictions:
                    md_lines.append(f"#### Topic: {c['topic']}")
                    md_lines.append(f"- **Claim A:** \"{c['source_a']['claim']}\" (Source: [{c['source_a']['title']}]({c['source_a']['url']}))")
                    md_lines.append(f"- **Claim B:** \"{c['source_b']['claim']}\" (Source: [{c['source_b']['title']}]({c['source_b']['url']}))")
                    md_lines.append(f"- **Analysis:** {c['context_difference']}")
                    md_lines.append("")
            else:
                md_lines.append("No direct metric contradictions detected across the collected sources.")
                md_lines.append("")

            # Section 4: Source Credibility Ratings
            md_lines.append("---")
            md_lines.append("## 4. Source Credibility Assessment")
            md_lines.append("| Source / Title | URL | Confidence Tier | Score | Indicators |")
            md_lines.append("| :--- | :--- | :--- | :--- | :--- |")
            for s in credibility_data:
                tier_badge = f"**{s['credibility_tier'].upper()}**"
                title_clean = (s['title'] or 'Webpage')[:35].replace("|", "-")
                md_lines.append(f"| {title_clean} | [{s['url'][:30]}...]({s['url']}) | {tier_badge} | {s['score']} | {s['reasoning'][:60]}... |")
            md_lines.append("")

            # Section 5: Research Gaps & Honest Limitations
            md_lines.append("---")
            md_lines.append("## 5. Research Gaps & Limitations")
            md_lines.append(
                "CrawlMind AI does not claim universal web access or infallible truth. "
                "The findings reflect only publicly accessible, non-gated pages retrieved within the configured crawl budget. "
                "The following areas remain insufficiently covered:"
            )
            for g in gaps_info["subtopics"]:
                if g["status"] == "gap_detected":
                    md_lines.append(f"- **{g['title']}:** {g['gap_reason']}")
            md_lines.append("")

            # Section 6: Verified References
            md_lines.append("---")
            md_lines.append("## 6. Verified Bibliographic References")
            for idx, p in enumerate(pages):
                md_lines.append(f"{idx+1}. **{p.title or 'Web Source'}** — [{p.url}]({p.url}) (Crawled: {p.crawled_at.strftime('%Y-%m-%d') if p.crawled_at else 'Recent'})")

            full_markdown = "\n".join(md_lines)

            # Persist report
            report = AIReport(
                session_id=session_id,
                title=f"Report: {session.title}",
                executive_summary=exec_summary,
                full_markdown=full_markdown,
                verified_citations_json=json.dumps([{"url": p.url, "title": p.title} for p in pages]),
                generated_at=datetime.utcnow()
            )
            db.add(report)
            db.commit()
            db.refresh(report)

            return {
                "report_id": report.id,
                "session_id": session_id,
                "title": session.title,
                "executive_summary": exec_summary,
                "full_markdown": full_markdown,
                "pages_analyzed": len(pages),
                "generated_at": report.generated_at.isoformat()
            }
        finally:
            db.close()

    def get_latest_report(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Fetches the latest generated report for a session."""
        db = SessionLocal()
        try:
            report = (
                db.query(AIReport)
                .filter(AIReport.session_id == session_id)
                .order_by(AIReport.generated_at.desc())
                .first()
            )
            if not report:
                return None
            return {
                "report_id": report.id,
                "session_id": report.session_id,
                "title": report.title,
                "executive_summary": report.executive_summary,
                "full_markdown": report.full_markdown,
                "generated_at": report.generated_at.isoformat() if report.generated_at else None
            }
        finally:
            db.close()


report_generator = ResearchReportGenerator()
