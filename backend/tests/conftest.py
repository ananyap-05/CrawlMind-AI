"""
CrawlMind AI - Pytest Configuration & Test Fixtures
"""

import os
from app.config import settings

# Force test environment mode for automated test suites
settings.ENVIRONMENT = "test"
