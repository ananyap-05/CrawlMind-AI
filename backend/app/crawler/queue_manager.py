"""
CrawlMind AI - Thread-Safe Persistent URL Priority Queue
Demonstrates Operating Systems synchronization concepts:
- Mutual exclusion locks (threading.Lock)
- Priority scheduling (higher priority & lower crawl depth processed first)
- Atomic state transitions (pending -> crawling -> completed / failed)
- Crash recovery (re-hydrating the queue from the relational database)
"""

import heapq
import threading
from datetime import datetime
from typing import Optional, Set, Tuple
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.crawl import URLItem, CrawlJob
from app.core.security import normalize_url, get_domain, is_safe_url


class PersistentPriorityQueue:
    def __init__(self, job_id: str):
        self.job_id = job_id
        self._lock = threading.Lock()
        
        # Priority heap entries: (-priority, depth, counter, url_id, normalized_url, domain)
        # Python heapq is a min-heap, so we negate priority (-100 comes before -50)
        self._heap = []
        self._counter = 0  # Tie-breaker for identical priority & depth
        
        # In-memory deduplication set
        self._seen_urls: Set[str] = set()
        
        # Load any existing state from DB for this job
        self._hydrate_from_db()

    def _hydrate_from_db(self):
        """Loads all existing URLs for this job to restore state after backend restart or pause."""
        with self._lock:
            db = SessionLocal()
            try:
                urls = db.query(URLItem).filter(URLItem.job_id == self.job_id).all()
                for item in urls:
                    self._seen_urls.add(item.normalized_url)
                    # If it was pending (or stuck in 'crawling' when crash occurred), re-queue it
                    if item.status in ("pending", "crawling"):
                        item.status = "pending"
                        item.worker_id = None
                        self._counter += 1
                        heapq.heappush(
                            self._heap,
                            (-item.priority, item.depth, self._counter, item.id, item.normalized_url, item.domain)
                        )
                db.commit()
            finally:
                db.close()

    def add_url(self, raw_url: str, depth: int = 0, priority: int = 50) -> Tuple[bool, str]:
        """
        Thread-safely adds a new URL to the queue:
        1. Normalizes the URL
        2. Validates against SSRF security rules
        3. Checks for duplicates in the visited set
        4. Atomically persists to the database and enqueues in the priority heap
        """
        normalized = normalize_url(raw_url)
        if not normalized:
            return False, "Invalid or empty URL."
            
        safe, reason = is_safe_url(normalized)
        if not safe:
            return False, f"URL Rejected by Security: {reason}"
            
        domain = get_domain(normalized)
        
        with self._lock:
            if normalized in self._seen_urls:
                return False, "Duplicate URL already processed or in queue."
                
            self._seen_urls.add(normalized)
            
            db = SessionLocal()
            try:
                url_item = URLItem(
                    job_id=self.job_id,
                    raw_url=raw_url,
                    normalized_url=normalized,
                    domain=domain,
                    depth=depth,
                    priority=priority,
                    status="pending",
                    discovered_at=datetime.utcnow()
                )
                db.add(url_item)
                
                # Update job discovered count
                job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
                if job:
                    job.total_discovered += 1
                    
                db.commit()
                db.refresh(url_item)
                
                self._counter += 1
                heapq.heappush(
                    self._heap,
                    (-priority, depth, self._counter, url_item.id, normalized, domain)
                )
                return True, url_item.id
            except Exception as e:
                db.rollback()
                self._seen_urls.discard(normalized)
                return False, f"Database persistence error: {e}"
            finally:
                db.close()

    def claim_next_url(self, worker_id: str) -> Optional[dict]:
        """
        Atomically claims the highest priority URL for a worker thread.
        Sets status to 'crawling' in DB to prevent any other thread from claiming it.
        """
        with self._lock:
            if not self._heap:
                return None
                
            neg_prio, depth, _, url_id, normalized_url, domain = heapq.heappop(self._heap)
            priority = -neg_prio
            
            # Update DB state atomically
            db = SessionLocal()
            try:
                url_item = db.query(URLItem).filter(URLItem.id == url_id).first()
                if not url_item:
                    return None
                    
                url_item.status = "crawling"
                url_item.worker_id = worker_id
                url_item.claimed_at = datetime.utcnow()
                db.commit()
                
                return {
                    "id": url_id,
                    "url": normalized_url,
                    "domain": domain,
                    "depth": depth,
                    "priority": priority,
                }
            except Exception:
                db.rollback()
                return None
            finally:
                db.close()

    def mark_completed(self, url_id: str):
        """Marks a URL as successfully crawled in the database."""
        with self._lock:
            db = SessionLocal()
            try:
                url_item = db.query(URLItem).filter(URLItem.id == url_id).first()
                if url_item:
                    url_item.status = "completed"
                    url_item.completed_at = datetime.utcnow()
                    
                job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
                if job:
                    job.total_crawled += 1
                    
                db.commit()
            finally:
                db.close()

    def mark_failed(self, url_id: str, error_message: str):
        """Marks a URL as failed with an error log."""
        with self._lock:
            db = SessionLocal()
            try:
                url_item = db.query(URLItem).filter(URLItem.id == url_id).first()
                if url_item:
                    url_item.status = "failed"
                    url_item.error_message = error_message[:1000]
                    url_item.completed_at = datetime.utcnow()
                    
                job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
                if job:
                    job.total_failed += 1
                    
                db.commit()
            finally:
                db.close()

    def get_queue_size(self) -> int:
        with self._lock:
            return len(self._heap)

    def is_empty(self) -> bool:
        with self._lock:
            return len(self._heap) == 0
