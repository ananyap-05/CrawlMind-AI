"""
CrawlMind AI - Interactive Knowledge Graph Generator
Extracts entities, concepts, and evidence-backed relationships from crawled content.
Generates nodes and edges ready for interactive network visualization (Vis.js / React-Flow).
"""

import re
from typing import Dict, Any, List, Set
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.crawl import PageContent, URLItem, CrawlJob
from app.models.intelligence import KnowledgeEntity, KnowledgeRelationship


class KnowledgeGraphBuilder:
    def extract_entities(self, text: str, max_entities: int = 15) -> List[str]:
        """Extracts prominent capitalized technical concepts and multi-word terms."""
        # Find capitalized technical noun phrases (e.g., "Solid Electrolyte", "Lithium Iron Phosphate")
        phrases = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b", text)
        stopwords = {"The", "This", "That", "When", "What", "From", "With", "According", "For", "However", "In", "On", "Of"}
        
        valid = []
        for p in phrases:
            if p not in stopwords and len(p) > 3 and not p.isdigit():
                if p not in valid:
                    valid.append(p)
                    if len(valid) >= max_entities:
                        break
        return valid

    def build_session_graph(self, session_id: str) -> Dict[str, Any]:
        """
        Extracts entities and relationships from all crawled documents in this session.
        Returns graph payload: { "nodes": [...], "edges": [...] }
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

            if not pages:
                return {"nodes": [], "edges": []}

            entity_set: Set[str] = set()
            relationships = []
            
            # Common relation types to look for in text
            relation_rules = [
                (r"\b(?:enables|improves|accelerates|boosts)\b", "accelerates"),
                (r"\b(?:replaces|supersedes|substitutes)\b", "replaces"),
                (r"\b(?:requires|depends on|utilizes|uses)\b", "utilizes"),
                (r"\b(?:limits|restricts|hinders|impedes)\b", "limits"),
                (r"\b(?:causes|leads to|results in)\b", "causes"),
            ]

            for p in pages:
                page_entities = self.extract_entities(p.clean_text, max_entities=8)
                for e in page_entities:
                    entity_set.add(e)

                # Find relationships between co-occurring entities in the same sentence
                sentences = re.split(r"(?<=[.!?])\s+", p.clean_text)
                for s in sentences:
                    present = [e for e in page_entities if e.lower() in s.lower()]
                    if len(present) >= 2:
                        src, tgt = present[0], present[1]
                        if src != tgt:
                            # Match relation label
                            matched_label = "relates_to"
                            for pat, label in relation_rules:
                                if re.search(pat, s, re.IGNORECASE):
                                    matched_label = label
                                    break

                            relationships.append({
                                "source": src,
                                "target": tgt,
                                "label": matched_label,
                                "evidence": s[:200],
                                "source_url": p.url
                            })

            # Format nodes
            nodes = []
            node_id_map = {}
            for idx, name in enumerate(sorted(entity_set)):
                nid = f"n{idx+1}"
                node_id_map[name] = nid
                nodes.append({
                    "id": nid,
                    "label": name,
                    "group": "technology" if any(k in name.lower() for k in ["battery", "system", "engine", "quantum"]) else "concept",
                    "value": 15
                })

            # Format edges (deduplicate)
            edges = []
            seen_edges = set()
            for r in relationships[:30]:  # Cap at 30 edges for clear readability
                src_id = node_id_map.get(r["source"])
                tgt_id = node_id_map.get(r["target"])
                if src_id and tgt_id and (src_id, tgt_id) not in seen_edges:
                    seen_edges.add((src_id, tgt_id))
                    edges.append({
                        "id": f"e{len(edges)+1}",
                        "from": src_id,
                        "to": tgt_id,
                        "label": r["label"],
                        "evidence": r["evidence"],
                        "source_url": r["source_url"]
                    })

            return {"nodes": nodes, "edges": edges}
        finally:
            db.close()


knowledge_graph_builder = KnowledgeGraphBuilder()
