"""
CrawlMind AI - Multithreaded Crawling Engine
Core Operating Systems module:
- ThreadPoolExecutor concurrent workers
- Atomic URL claiming & mutual exclusion
- Thread synchronization events (pause, resume, graceful stop)
- Real-time telemetry broadcasting
- Crash-resilient state transitions
"""

import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Callable, Optional, Set
import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import SessionLocal
from app.models.crawl import CrawlJob, PageContent, CrawlHistory
from app.models.session import CrawlBudget
from app.crawler.queue_manager import PersistentPriorityQueue
from app.crawler.rate_limiter import DomainRateLimiter
from app.crawler.adaptive import AdaptiveController
from app.extraction.parser import extract_content_and_links


class CrawlEngine:
    def __init__(
        self,
        job_id: str,
        session_id: str,
        worker_count: int = settings.DEFAULT_WORKERS,
        max_pages: int = settings.DEFAULT_MAX_PAGES,
        max_depth: int = settings.DEFAULT_MAX_DEPTH,
        on_event: Optional[Callable[[dict], None]] = None
    ):
        self.job_id = job_id
        self.session_id = session_id
        self.worker_count = worker_count
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.on_event = on_event  # Callback for WebSocket telemetry
        
        # OS Synchronization Primitives
        self._pause_event = threading.Event()
        self._pause_event.set()  # Not paused by default
        self._stop_event = threading.Event()
        self._state_lock = threading.Lock()
        
        # Modules
        self.queue = PersistentPriorityQueue(job_id=self.job_id)
        self.rate_limiter = DomainRateLimiter(default_delay=settings.PER_DOMAIN_DELAY_SECONDS)
        self.adaptive = AdaptiveController(min_workers=1, max_workers=settings.MAX_WORKERS)
        self.adaptive.current_workers = self.worker_count
        
        # In-memory exact duplicate content hash set
        self._content_hashes: Set[str] = set()
        self._active_worker_count = 0
        self._total_crawled_count = 0
        self._executor: Optional[ThreadPoolExecutor] = None
        self._is_running = False

    def start(self):
        """Launches the worker thread pool in a background controller thread."""
        with self._state_lock:
            if self._is_running:
                return
            self._is_running = True
            self._stop_event.clear()
            self._pause_event.set()
            
        controller_thread = threading.Thread(target=self._run_thread_pool, daemon=True)
        controller_thread.start()

    def pause(self):
        """Pauses worker threads by clearing the synchronization event."""
        with self._state_lock:
            self._pause_event.clear()
            self._update_job_status("paused")
            self._broadcast_event("job_paused", {"job_id": self.job_id})

    def resume(self):
        """Resumes paused workers by signaling the synchronization event."""
        with self._state_lock:
            self._pause_event.set()
            self._update_job_status("running")
            self._broadcast_event("job_resumed", {"job_id": self.job_id})

    def stop(self):
        """Signals graceful termination to all worker threads."""
        with self._state_lock:
            self._stop_event.set()
            self._pause_event.set()  # Unblock paused threads so they can exit
            self._is_running = False
            self._update_job_status("stopped")
            self._broadcast_event("job_stopped", {"job_id": self.job_id})

    def _update_job_status(self, status: str):
        db = SessionLocal()
        try:
            job = db.query(CrawlJob).filter(CrawlJob.id == self.job_id).first()
            if job:
                job.status = status
                if status == "running" and not job.started_at:
                    job.started_at = datetime.utcnow()
                elif status == "paused":
                    job.paused_at = datetime.utcnow()
                elif status in ("completed", "stopped", "failed"):
                    job.completed_at = datetime.utcnow()
            db.commit()
        finally:
            db.close()

    def _broadcast_event(self, event_type: str, data: dict):
        if self.on_event:
            try:
                self.on_event({"type": event_type, "data": data, "timestamp": datetime.utcnow().isoformat()})
            except Exception:
                pass

    def _run_thread_pool(self):
        """Main orchestrator allocating workers and checking stopping conditions."""
        self._update_job_status("running")
        self._broadcast_event("job_started", {"job_id": self.job_id, "workers": self.worker_count})
        
        # Load existing content hashes from DB for duplicate protection
        db = SessionLocal()
        try:
            existing = db.query(PageContent.content_hash).all()
            for h in existing:
                self._content_hashes.add(h[0])
        finally:
            db.close()

        self._executor = ThreadPoolExecutor(max_workers=self.worker_count, thread_name_prefix="CrawlWorker")
        futures = []

        try:
            # Spawn initial worker tasks
            for i in range(self.worker_count):
                worker_id = f"Worker-{i+1:02d}"
                f = self._executor.submit(self._worker_loop, worker_id)
                futures.append(f)

            # Wait for all workers to finish
            for f in as_completed(futures):
                try:
                    f.result()
                except Exception as e:
                    print(f"[Worker Error] {e}")

            # Once threads exit, finalize status
            final_status = "completed" if not self._stop_event.is_set() else "stopped"
            self._update_job_status(final_status)
            self._broadcast_event("job_finished", {"job_id": self.job_id, "status": final_status})

        finally:
            self._executor.shutdown(wait=False)
            self._is_running = False

    def _worker_loop(self, worker_id: str):
        """Individual worker thread routine."""
        headers = {"User-Agent": settings.USER_AGENT}
        
        with httpx.Client(timeout=settings.REQUEST_TIMEOUT_SECONDS, follow_redirects=True, headers=headers) as client:
            while not self._stop_event.is_set():
                # OS Synchronization: If paused, wait here until resume event is set
                self._pause_event.wait()
                
                # Check crawl budget limits
                if self._total_crawled_count >= self.max_pages:
                    break
                    
                # Atomic URL claim from priority queue
                url_data = self.queue.claim_next_url(worker_id)
                if not url_data:
                    # Queue is currently empty; wait briefly to see if other workers discover new links
                    time.sleep(0.5)
                    if self.queue.is_empty() and self._active_worker_count == 0:
                        # All workers are idle and queue is empty: research mission finished
                        break
                    continue

                # Worker is actively crawling
                with self._state_lock:
                    self._active_worker_count += 1
                    
                self._broadcast_event("worker_busy", {
                    "worker_id": worker_id,
                    "url": url_data["url"],
                    "domain": url_data["domain"]
                })

                try:
                    # Politeness: Per-domain rate limit
                    self.rate_limiter.wait_if_needed(url_data["domain"])
                    
                    start_time = time.time()
                    response = client.get(url_data["url"])
                    elapsed_ms = (time.time() - start_time) * 1000.0
                    
                    status_code = response.status_code
                    self.adaptive.record_metrics(elapsed_ms, status_code)
                    
                    if status_code >= 400:
                        self.queue.mark_failed(url_data["id"], f"HTTP {status_code}")
                        self._broadcast_event("url_failed", {
                            "worker_id": worker_id,
                            "url": url_data["url"],
                            "error": f"HTTP {status_code}"
                        })
                        continue

                    # Extract content, metadata, and outbound links
                    extracted = extract_content_and_links(
                        url=url_data["url"],
                        html=response.text,
                        http_status=status_code,
                        response_time_ms=elapsed_ms
                    )

                    # Deduplication check: Detect if content is identical to an already visited page
                    with self._state_lock:
                        is_duplicate = extracted.content_hash in self._content_hashes
                        if not is_duplicate:
                            self._content_hashes.add(extracted.content_hash)

                    if is_duplicate:
                        self.queue.mark_completed(url_data["id"])
                        self._broadcast_event("url_skipped_duplicate", {
                            "worker_id": worker_id,
                            "url": url_data["url"]
                        })
                        continue

                    # Save extracted page to database
                    self._save_page_content(url_data["id"], extracted)
                    self.queue.mark_completed(url_data["id"])
                    
                    with self._state_lock:
                        self._total_crawled_count += 1
                        
                    # Discover and enqueue child links within depth limit
                    current_depth = url_data["depth"]
                    if current_depth < self.max_depth and self._total_crawled_count < self.max_pages:
                        child_priority = max(10, url_data["priority"] - 10)
                        for link in extracted.discovered_links[:5]:  # Enqueue top 5 links per page
                            self.queue.add_url(raw_url=link, depth=current_depth + 1, priority=child_priority)

                    # Emit success event and telemetry
                    telemetry = self.adaptive.get_telemetry(
                        active_worker_count=self._active_worker_count,
                        pending_queue_size=self.queue.get_queue_size()
                    )
                    
                    self._broadcast_event("url_completed", {
                        "worker_id": worker_id,
                        "url": url_data["url"],
                        "title": extracted.title,
                        "word_count": extracted.word_count,
                        "response_time_ms": round(elapsed_ms, 2),
                        "total_crawled": self._total_crawled_count,
                        "telemetry": telemetry
                    })

                except Exception as e:
                    self.queue.mark_failed(url_data["id"], str(e))
                    self._broadcast_event("url_failed", {
                        "worker_id": worker_id,
                        "url": url_data["url"],
                        "error": str(e)
                    })
                finally:
                    with self._state_lock:
                        self._active_worker_count -= 1
                    self._broadcast_event("worker_idle", {"worker_id": worker_id})

    def _save_page_content(self, url_id: str, extracted):
        db = SessionLocal()
        try:
            content = PageContent(
                url_id=url_id,
                url=extracted.url,
                title=extracted.title,
                clean_text=extracted.clean_text,
                content_hash=extracted.content_hash,
                word_count=extracted.word_count,
                response_time_ms=extracted.response_time_ms,
                http_status=extracted.http_status,
                crawled_at=datetime.utcnow()
            )
            db.add(content)
            
            # Record history entry
            history = CrawlHistory(
                job_id=self.job_id,
                url=extracted.url,
                worker_id="ThreadPool",
                response_time_ms=extracted.response_time_ms,
                status_code=extracted.http_status,
                timestamp=datetime.utcnow()
            )
            db.add(history)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"[DB Save Error] {e}")
        finally:
            db.close()
