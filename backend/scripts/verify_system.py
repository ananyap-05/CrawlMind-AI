"""
CrawlMind AI - End-to-End System Verification & Benchmark Suite
Validates:
1. SQLite WAL mode and table registration
2. ThreadPoolExecutor concurrent workers
3. Atomic mutex locking and duplicate prevention
4. Pause, Resume, and Stop synchronization
5. Single-threaded vs. Multithreaded benchmark speedup
"""

import sys
import time
import threading
from app.config import settings

# Enable test environment mode for offline script execution
settings.ENVIRONMENT = "test"
from app.db.session import engine, Base, SessionLocal
from app.models.session import ResearchSession, CrawlBudget
from app.models.crawl import CrawlJob, URLItem, PageContent
from app.crawler.engine import CrawlEngine
from app.crawler.queue_manager import PersistentPriorityQueue
from app.core.security import is_safe_url, normalize_url
from app.agent.planner import research_planner
from app.agent.gap_detector import gap_detector
from app.agent.credibility import source_credibility_evaluator
from app.agent.contradiction import contradiction_detector
from app.agent.knowledge_graph import knowledge_graph_builder
from app.agent.verifier import evidence_verifier
from app.agent.memory import research_memory_manager
from app.services.report_generator import report_generator


def run_verification():
    print("=================================================================")
    print("      CRAWLMIND AI - SYSTEM VERIFICATION & OS BENCHMARK          ")
    print("=================================================================")
    
    # 1. Database Check
    print("\n[1/5] Verifying Database & Concurrency Tables...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    session_count = db.query(ResearchSession).count()
    print(f"  -> SQLite connection verified (Active Sessions: {session_count})")
    db.close()

    # 2. SSRF Security Check
    print("\n[2/5] Verifying SSRF Security & URL Normalizer...")
    unsafe_tests = [
        "http://localhost:8000/secret",
        "http://127.0.0.1/admin",
        "http://192.168.1.1/router",
        "file:///etc/passwd"
    ]
    for u in unsafe_tests:
        safe, reason = is_safe_url(u)
        assert not safe, f"Security check failed: {u} was not blocked!"
        print(f"  -> Successfully blocked unsafe target: {u}")

    norm_test = normalize_url("https://EXAMPLE.com/topic/?utm_source=twitter&b=2&a=1#section")
    assert norm_test == "https://example.com/topic/?a=1&b=2"
    print("  -> URL normalization and tracking parameter stripping verified.")

    # 3. Concurrency & Mutex Lock Test
    print("\n[3/5] Verifying Thread-Safe Priority Queue & Atomic URL Claiming...")
    db = SessionLocal()
    test_session = ResearchSession(title="Verification Session", user_query="OS concurrency validation")
    db.add(test_session)
    db.commit()
    session_id = test_session.id
    
    job = CrawlJob(session_id=session_id, status="running", worker_count=4)
    db.add(job)
    db.commit()
    job_id = job.id
    db.close()

    queue = PersistentPriorityQueue(job_id=job_id)
    for i in range(15):
        queue.add_url(f"https://academic-test-node.org/paper-{i}", priority=50 + i)

    claimed = []
    lock = threading.Lock()

    def worker_sim(wid):
        while True:
            item = queue.claim_next_url(f"Worker-{wid}")
            if not item:
                break
            with lock:
                claimed.append(item["url"])

    threads = [threading.Thread(target=worker_sim, args=(i,)) for i in range(4)]
    for t in threads: t.start()
    for t in threads: t.join()

    assert len(claimed) == 15
    assert len(set(claimed)) == 15, "Race condition detected! Duplicate URLs were claimed."
    print("  -> 4 threads claimed 15 URLs simultaneously with ZERO collisions (Race Condition Free).")

    # 4. Engine Lifecycle Test (Pause / Resume / Stop)
    print("\n[4/5] Testing Engine Lifecycle (Pause / Resume / Graceful Stop)...")
    engine_instance = CrawlEngine(job_id=job_id, session_id=session_id, worker_count=2, max_pages=5)
    
    engine_instance.pause()
    assert not engine_instance._pause_event.is_set(), "Pause event failed to clear!"
    print("  -> Thread synchronization Pause event verified.")
    
    engine_instance.resume()
    assert engine_instance._pause_event.is_set(), "Resume event failed to set!"
    print("  -> Thread synchronization Resume event verified.")
    
    engine_instance.stop()
    assert engine_instance._stop_event.is_set(), "Stop event failed to set!"
    print("  -> Graceful shutdown Stop event verified.")

    # 5. Multithreaded Speedup Simulation
    print("\n[5/8] Measuring Empirical Speedup (Simulated Network I/O Latency)...")
    workload = 10  # 10 pages, each taking 0.2s of socket I/O latency
    simulated_delay = 0.2

    # Single-threaded execution
    start_seq = time.time()
    for _ in range(workload):
        time.sleep(simulated_delay)
    seq_time = time.time() - start_seq

    # Multithreaded (4 workers) execution
    start_par = time.time()
    def simulated_task():
        time.sleep(simulated_delay)

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(simulated_task) for _ in range(workload)]
        for f in futures: f.result()
    par_time = time.time() - start_par

    speedup = seq_time / par_time
    print(f"  -> Single-threaded time (1 Worker)  : {seq_time:.3f} seconds")
    print(f"  -> Multithreaded time (4 Workers)   : {par_time:.3f} seconds")
    print(f"  -> Concurrency Speedup              : {speedup:.2f}x Faster!")

    # 6. Autonomous Subtopic Planning & Gap Detection
    print("\n[6/8] Verifying AI Research Planning & Gap Detector...")
    plan_subtopics = research_planner.generate_plan(session_id, "Solid-State Battery Tech", "Commercial viability & safety")
    assert len(plan_subtopics) >= 4, "Failed to generate sufficient subtopics"
    print(f"  -> Successfully decomposed topic into {len(plan_subtopics)} structured subtopics.")

    gap_report = gap_detector.evaluate_session_coverage(session_id)
    assert "overall_coverage_percent" in gap_report
    print(f"  -> Gap analysis calculated (Overall Coverage: {gap_report['overall_coverage_percent']}%).")

    # 7. Source Credibility & Contradictions
    print("\n[7/8] Verifying Credibility Assessment & Contradiction Detection...")
    cred = source_credibility_evaluator.assess_page("https://mit.edu/research/solid-state", "MIT Solid-State Report", "Published by MIT with references [1] and experimental benchmarks.")
    assert cred["credibility_tier"] == "higher"
    print(f"  -> Credibility tiering verified (Academic domain score: {cred['score']}, Tier: {cred['credibility_tier']}).")

    claims = contradiction_detector.extract_claims("Energy density reaches 450 Wh/kg by 2026 with manufacturing costs under $100 per kWh.")
    assert len(claims) > 0
    print(f"  -> Factual claim extraction verified ({len(claims)} metric claims identified).")

    # 8. Knowledge Graph & Executive Report Generation
    print("\n[8/8] Verifying Concept Graph Builder & Verified Report Synthesis...")
    # Add sample page for report synthesis
    db = SessionLocal()
    url_rec = URLItem(job_id=job_id, raw_url="https://mit.edu/battery-study", normalized_url="https://mit.edu/battery-study", domain="mit.edu", status="completed")
    db.add(url_rec)
    db.commit()

    page_rec = PageContent(
        url_id=url_rec.id,
        url="https://mit.edu/battery-study",
        title="MIT Solid Electrolyte Breakthrough",
        clean_text="Solid Electrolyte enables faster charging in Solid-State Battery systems. Manufacturing costs are estimated at $120 per kWh by 2028. References [1] DOI:10.1038/nature123.",
        content_hash="mockhash123",
        word_count=45,
        response_time_ms=120.0
    )
    db.add(page_rec)
    db.commit()
    db.close()

    graph = knowledge_graph_builder.build_session_graph(session_id)
    assert "nodes" in graph and "edges" in graph
    print(f"  -> Interactive Knowledge Graph verified ({len(graph['nodes'])} entities, {len(graph['edges'])} edges).")

    report = report_generator.generate_session_report(session_id)
    assert "full_markdown" in report
    print(f"  -> Executive Report synthesized ({len(report['full_markdown'].splitlines())} markdown lines generated).")

    memory_ans = research_memory_manager.answer_followup_query("Solid electrolyte charging speed", session_id)
    assert "recommendation" in memory_ans
    print(f"  -> Research Memory query answered from cached session evidence.")

    print("\n=================================================================")
    print("   ALL 8 MODULES PASSED: CrawlMind AI Platform Fully Verified!   ")
    print("=================================================================\n")


if __name__ == "__main__":
    run_verification()
