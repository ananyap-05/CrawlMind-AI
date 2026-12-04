"""
CrawlMind AI - Replaceable AI Provider & Heuristic NLP Engine
Supports Google Gemini, OpenAI, or an intelligent local heuristic fallback.
Guarantees 100% functionality even when offline or without external API keys.
"""

import json
import re
from typing import List, Dict, Any, Optional
import httpx
from app.config import settings


class LLMProvider:
    def __init__(self):
        self.gemini_key = settings.GEMINI_API_KEY
        self.openai_key = settings.OPENAI_API_KEY

    def is_api_configured(self) -> bool:
        return bool(self.gemini_key or self.openai_key)

    def generate_json_response(self, system_prompt: str, user_prompt: str) -> Optional[dict]:
        """Attempts LLM API call if configured, otherwise returns None to trigger local heuristic engine."""
        if self.gemini_key:
            try:
                return self._call_gemini(system_prompt, user_prompt)
            except Exception as e:
                print(f"[AI Provider] Gemini API error: {e}. Falling back to internal heuristic engine.")

        if self.openai_key:
            try:
                return self._call_openai(system_prompt, user_prompt)
            except Exception as e:
                print(f"[AI Provider] OpenAI API error: {e}. Falling back to internal heuristic engine.")

        return None

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> dict:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.gemini_key}"
        payload = {
            "contents": [
                {"role": "user", "parts": [{"text": f"{system_prompt}\n\nTask:\n{user_prompt}\n\nRespond ONLY with valid JSON."}]}
            ],
            "generationConfig": {"response_mime_type": "application/json"}
        }
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw_text)

    def _call_openai(self, system_prompt: str, user_prompt: str) -> dict:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": f"{system_prompt}\nRespond ONLY with valid JSON."},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"}
        }
        with httpx.Client(timeout=15.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return json.loads(data["choices"][0]["message"]["content"])


llm_provider = LLMProvider()
