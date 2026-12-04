"""
CrawlMind AI - OS Concurrency & Thread-Safety Tests
Validates mutual exclusion, atomic URL claims, and race condition prevention.
"""

import threading
import uuid
from app.db.session import engine, Base, SessionLocal
from app.models.session import ResearchSession, CrawlBudget
from app.models.crawl import CrawlJob
from app.crawler.queue_manager import PersistentPriorityQueue


def setup_module():
    Base.metadata.create_all(bind=engine)


def test_concurrent_url_claiming():
    """
    Spawns 8 threads competing to claim 20 URLs simultaneously.
    Verifies that NO two threads ever claim the same URL (Mutual Exclusion).
    """
    db = SessionLocal()
    session = ResearchSession(title="Concurrency Test Session", user_query="Test multithreaded queue")
    db.add(session)
    db.commit()
    
    job = CrawlJob(session_id=session.id, status="running")
    db.add(job)
    db.commit()
    job_id = job.id
    db.close()

    queue = PersistentPriorityQueue(job_id=job_id)
    
    # Add 20 test URLs
    for i in range(20):
        queue.add_url(f"https://example.com/item-{i}", priority=50 + i)
        
    assert queue.get_queue_size() == 20
    
    claimed_urls = []
    claim_lock = threading.Lock()
    
    def worker_routine(worker_num: int):
        worker_id = f"TestWorker-{worker_num}"
        while True:
            item = queue.claim_next_url(worker_id)
            if not item:
                break
            with claim_lock:
                claimed_urls.append(item["url"])

    threads = []
    for w in range(8):
        t = threading.Thread(target=worker_routine, args=(w,))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()

    # All 20 items must be claimed
    assert len(claimed_urls) == 20
    # Every claimed URL must be unique (Zero duplicates = Race Condition Prevented!)
    assert len(set(claimed_urls)) == 20
    assert queue.is_empty()
