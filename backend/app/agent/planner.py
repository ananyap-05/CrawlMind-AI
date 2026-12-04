"""
CrawlMind AI - Research Plan Generator
Decomposes natural-language queries into structured subtopics, keywords, and seed queries.
"""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.session import ResearchSession
from app.models.intelligence import ResearchSubtopic
from app.services.llm_provider import llm_provider
from app.agent.heuristics import generate_heuristic_subtopics


class ResearchPlanner:
    def generate_plan(self, session_id: str, title: str, query: str) -> List[Dict[str, Any]]:
        """
        Creates an actionable research plan.
        Tries calling configured LLM; falls back to heuristic engine.
        Saves subtopics to database.
        """
        system_prompt = (
            "You are the central coordinator of CrawlMind AI, an autonomous research system.\n"
            "Decompose the user's research topic into 4 to 6 structured academic subtopics.\n"
            "Respond ONLY with a JSON object in this format:\n"
            "{\n"
            '  "subtopics": [\n'
            '    {\n'
            '      "title": "Subtopic Title",\n'
            '      "description": "Clear explanation of what needs to be discovered",\n'
            '      "target_coverage": 1.0,\n'
            '      "search_queries": ["query 1", "query 2"]\n'
            "    }\n"
            "  ]\n"
            "}"
        )
        user_prompt = f"Topic: {title}\nResearch Question: {query}"
        
        plan_data = llm_provider.generate_json_response(system_prompt, user_prompt)
        if plan_data and "subtopics" in plan_data and isinstance(plan_data["subtopics"], list):
            subtopics = plan_data["subtopics"]
        else:
            subtopics = generate_heuristic_subtopics(title, query)

        # Persist subtopics to database
        db = SessionLocal()
        try:
            # Clear any previous subtopics for this session
            db.query(ResearchSubtopic).filter(ResearchSubtopic.session_id == session_id).delete()
            
            persisted_subtopics = []
            for item in subtopics:
                subtopic = ResearchSubtopic(
                    session_id=session_id,
                    title=item["title"],
                    description=item.get("description", ""),
                    target_coverage=item.get("target_coverage", 1.0),
                    current_coverage=0.0,
                    status="pending"
                )
                db.add(subtopic)
                persisted_subtopics.append(subtopic)
                
            db.commit()
            return subtopics
        finally:
            db.close()


research_planner = ResearchPlanner()
