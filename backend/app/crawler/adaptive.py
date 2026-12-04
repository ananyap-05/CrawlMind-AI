"""
CrawlMind AI - Adaptive Multithreading Controller
Monitors real-time latency, error rates, and queue depth to dynamically adjust worker thread allocation.
"""

import time
import threading
from collections import deque
from app.config import settings


class AdaptiveController:
    def __init__(
        self,
        min_workers: int = settings.MIN_WORKERS,
        max_workers: int = settings.MAX_WORKERS,
        window_size: int = 20
    ):
        self.min_workers = min_workers
        self.max_workers = max_workers
        self.current_workers = settings.DEFAULT_WORKERS
        
        self._lock = threading.Lock()
        self._latencies = deque(maxlen=window_size)
        self._status_codes = deque(maxlen=window_size)
        
        # Throughput tracking (timestamp of each completed page)
        self._completion_timestamps = deque(maxlen=100)

    def record_metrics(self, response_time_ms: float, status_code: int):
        """Records the latency and status code of a completed HTTP request."""
        with self._lock:
            self._latencies.append(response_time_ms)
            self._status_codes.append(status_code)
            self._completion_timestamps.append(time.time())

    def get_recommended_workers(self, pending_queue_size: int) -> int:
        """
        Calculates optimal worker count based on:
        - Latency degradation: If avg latency > 2500ms, decrease workers
        - Server throttling: If 429 or 5xx rate > 20%, decrease workers
        - Workload demand: If queue is large and latency is low (<500ms), increase workers
        """
        with self._lock:
            if not self._latencies:
                return self.current_workers
                
            avg_latency = sum(self._latencies) / len(self._latencies)
            error_count = sum(1 for c in self._status_codes if c == 429 or c >= 500)
            error_rate = error_count / len(self._status_codes)
            
            target_workers = self.current_workers
            
            # Step down if server is stressed
            if error_rate > 0.20 or avg_latency > 3000.0:
                target_workers = max(self.min_workers, target_workers - 1)
            # Step up if server is healthy and queue has backlog
            elif avg_latency < 600.0 and error_rate == 0.0 and pending_queue_size > target_workers * 2:
                target_workers = min(self.max_workers, target_workers + 1)
                
            self.current_workers = target_workers
            return self.current_workers

    def get_telemetry(self, active_worker_count: int, pending_queue_size: int) -> dict:
        """Calculates live telemetry metrics including pages-per-minute."""
        with self._lock:
            now = time.time()
            # Clean timestamps older than 60 seconds
            while self._completion_timestamps and self._completion_timestamps[0] < now - 60.0:
                self._completion_timestamps.popleft()
                
            pages_per_minute = len(self._completion_timestamps)
            avg_latency = (sum(self._latencies) / len(self._latencies)) if self._latencies else 0.0
            
            return {
                "active_workers": active_worker_count,
                "idle_workers": max(0, self.current_workers - active_worker_count),
                "allocated_workers": self.current_workers,
                "avg_response_time_ms": round(avg_latency, 2),
                "pages_per_minute": pages_per_minute,
                "pending_queue_size": pending_queue_size,
            }