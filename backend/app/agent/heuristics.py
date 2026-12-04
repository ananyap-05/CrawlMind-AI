"""
CrawlMind AI - Autonomous Heuristic NLP Engine
Provides intelligent subtopic planning, query expansion, and semantic evidence matching
even when external cloud LLM APIs are offline or unconfigured.
"""

import re
from typing import List, Dict, Any


def extract_keywords(text: str) -> List[str]:
    """Extracts distinctive semantic keywords from text, ignoring stopwords."""
    stopwords = {
        "the", "and", "is", "in", "to", "of", "for", "with", "a", "an", "on", "that", "this",
        "by", "from", "at", "as", "are", "be", "was", "or", "it", "not", "what", "how", "why"
    }
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    return [w for w in words if w not in stopwords]


def generate_heuristic_subtopics(title: str, query: str) -> List[Dict[str, Any]]:
    """
    Decomposes any research objective into 5 structured academic research subtopics:
    1. Core Technical Foundations
    2. Economic & Commercial Viability
    3. Performance Benchmarks & Engineering Metrics
    4. Safety, Environmental & Regulatory Considerations
    5. Future Roadmap & Unresolved Challenges
    """
    keywords = extract_keywords(f"{title} {query}")
    main_subject = title.strip()
    key_tag = " ".join(keywords[:3]).title() if keywords else main_subject

    return [
        {
            "title": f"1. Technical Architecture & Foundations of {main_subject}",
            "description": f"Core principles, foundational engineering components, and operating mechanisms behind {main_subject}.",
            "target_coverage": 1.0,
            "search_queries": [
                f"{main_subject} technical architecture working principle",
                f"{main_subject} underlying technology overview"
            ],
            "keywords": keywords[:3] + ["architecture", "principle", "foundations", "design"]
        },
        {
            "title": f"2. Commercial Feasibility & Market Adoption",
            "description": f"Cost structures, manufacturing scalability, industry adoption rates, and economic viability of {main_subject}.",
            "target_coverage": 1.0,
            "search_queries": [
                f"{main_subject} manufacturing cost economics",
                f"{main_subject} commercial adoption market forecast"
            ],
            "keywords": ["cost", "commercial", "market", "manufacturing", "economics", "production", "adoption"]
        },
        {
            "title": f"3. Performance Benchmarks & Comparative Metrics",
            "description": f"Quantitative throughput, efficiency, energy density, or benchmark comparisons against existing alternatives.",
            "target_coverage": 1.0,
            "search_queries": [
                f"{main_subject} performance benchmarks vs traditional",
                f"{main_subject} efficiency metrics experimental results"
            ],
            "keywords": ["performance", "benchmark", "efficiency", "metrics", "comparison", "speed", "density", "test"]
        },
        {
            "title": f"4. Safety, Environmental Impact & Regulatory Standards",
            "description": f"Lifecycle emissions, failure modes, safety protocols, compliance requirements, and risk factors.",
            "target_coverage": 1.0,
            "search_queries": [
                f"{main_subject} safety risks failure modes",
                f"{main_subject} environmental lifecycle impact regulation"
            ],
            "keywords": ["safety", "risk", "hazard", "environmental", "emissions", "regulation", "standards", "compliance"]
        },
        {
            "title": f"5. Technological Bottlenecks & Future Roadmap",
            "description": f"Current limitations, open research questions, academic breakthroughs, and next-generation roadmaps.",
            "target_coverage": 1.0,
            "search_queries": [
                f"{main_subject} challenges limitations bottlenecks",
                f"{main_subject} future research directions roadmap"
            ],
            "keywords": ["challenges", "limitations", "bottlenecks", "future", "roadmap", "breakthroughs", "unresolved"]
        }
    ]


def evaluate_text_relevance(text: str, keywords: List[str]) -> float:
    """
    Computes a semantic relevance score between extracted webpage text and subtopic keywords.
    Returns a normalized float between 0.0 and 1.0.
    """
    if not text or not keywords:
        return 0.0
        
    text_lower = text.lower()
    matches = 0
    for kw in keywords:
        if kw.lower() in text_lower:
            matches += 1
            
    # Calculate density score
    ratio = matches / len(keywords)
    return min(1.0, ratio * 1.2)
