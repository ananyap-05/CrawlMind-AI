"""
CrawlMind AI - Per-Domain Polite Rate Limiter
Prevents IP bans and server overloads by enforcing configurable delays between requests to the same domain.
Uses fine-grained locking so slow requests on Domain A do not block threads working on Domain B.
"""

import time
import threading
from typing import Dict
from app.config import settings


class DomainRateLimiter:
    def __init__(self, default_delay: float = settings.PER_DOMAIN_DELAY_SECONDS):
        self.default_delay = default_delay
        self._last_request_times: Dict[str, float] = {}
        self._domain_locks: Dict[str, threading.Lock] = {}
        self._registry_lock = threading.Lock()

    def _get_domain_lock(self, domain: str) -> threading.Lock:
        """Retrieves or creates a dedicated mutex lock for the specified domain."""
        with self._registry_lock:
            if domain not in self._domain_locks:
                self._domain_locks[domain] = threading.Lock()
            return self._domain_locks[domain]

    def wait_if_needed(self, domain: str, custom_delay: float | None = None) -> float:
        """
        Ensures polite intervals between successive requests to the same domain.
        Returns the duration (in seconds) the thread paused.
        """
        delay = custom_delay if custom_delay is not None else self.default_delay
        domain_lock = self._get_domain_lock(domain)
        
        waited_seconds = 0.0
        with domain_lock:
            now = time.time()
            last_time = self._last_request_times.get(domain, 0.0)
            elapsed = now - last_time
            
            if elapsed < delay:
                sleep_duration = delay - elapsed
                time.sleep(sleep_duration)
                waited_seconds = sleep_duration
                
            self._last_request_times[domain] = time.time()
            
        return waited_seconds

    def reset(self):
        """Resets all domain timestamps."""
        with self._registry_lock:
            self._last_request_times.clear()
            self._domain_locks.clear()
