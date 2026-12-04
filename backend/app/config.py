"""
CrawlMind AI - Configuration & Settings
Defines environment variables, defaults, and security configurations.
"""

from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "CrawlMind AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str = "sqlite:///./crawlmind.db"
    
    # Concurrency & Crawling Limits
    DEFAULT_WORKERS: int = 4
    MIN_WORKERS: int = 1
    MAX_WORKERS: int = 16
    DEFAULT_MAX_PAGES: int = 25
    DEFAULT_MAX_DEPTH: int = 2
    REQUEST_TIMEOUT_SECONDS: float = 10.0
    PER_DOMAIN_DELAY_SECONDS: float = 0.5
    MAX_RETRIES: int = 2
    
    # Security & SSRF Protection
    ALLOWED_SCHEMES: List[str] = ["http", "https"]
    BLOCKED_DOMAINS: List[str] = ["localhost", "127.0.0.1", "0.0.0.0"]
    VERIFY_DNS: bool = True
    USER_AGENT: str = "CrawlMindAI-AcademicBot/1.0 (+https://github.com/academic/crawlmind)"
    
    # AI & Intelligence (Optional API Keys, defaults to local heuristics if not provided)
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
