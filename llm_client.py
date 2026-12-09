"""OpenAI-compatible client with pacing and transient-error retries."""

import os
import time

from dotenv import load_dotenv
from openai import APIStatusError, OpenAI, RateLimitError

load_dotenv()
_last_request_at = None


def chat_completion(messages, tools):
    """Return one chat completion, spacing requests and retrying busy providers."""
    global _last_request_at
    base_url = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
    api_key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "openrouter/free")
    min_delay = max(0.0, float(os.getenv("LLM_MIN_DELAY_SECONDS", "3.2")))
    if not api_key:
        raise RuntimeError("Set LLM_API_KEY in .env (use 'ollama' for local Ollama).")
    headers = {}
    if "openrouter.ai" in base_url:
        headers = {"HTTP-Referer": "https://github.com/security-agent-lab", "X-Title": "Security-Agent-Lab"}
    client = OpenAI(base_url=base_url, api_key=api_key, default_headers=headers, max_retries=0)
    for attempt in range(5):  # Initial request plus at most four retries.
        if _last_request_at is not None:
            wait = min_delay - (time.monotonic() - _last_request_at)
            if wait > 0:
                time.sleep(wait)
        _last_request_at = time.monotonic()
        try:
            return client.chat.completions.create(model=model, messages=messages, tools=tools)
        except (RateLimitError, APIStatusError) as exc:
            if exc.status_code not in (429, 502, 503):
                raise
            if attempt == 4:
                if exc.status_code == 429:
                    print("[Rate Limit] Requests still blocked. You may have reached OpenRouter's free daily cap (often 50 requests/day). Try Ollama Preset B or another provider in .env.")
                raise
            delay = 4 * (2 ** attempt)
            print(f"[Rate Limit] Free tier busy, retrying in {delay}s...")
            time.sleep(delay)
