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
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()
    use_stackit = provider == "stackit" or (
        not provider and not os.getenv("LLM_API_KEY") and bool(os.getenv("STACKIT_API_TOKEN"))
    )
    if use_stackit:
        base_url = os.getenv("STACKIT_BASE_URL", "https://api.openai-compat.model-serving.eu01.onstackit.cloud/v1")
        api_key = os.getenv("STACKIT_API_TOKEN", "")
        model = os.getenv("STACKIT_MODEL", "")
        if not api_key or not model:
            raise RuntimeError("Set STACKIT_API_TOKEN and STACKIT_MODEL in .env for STACKIT AI Model Serving.")
    else:
        base_url = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1")
        api_key = os.getenv("LLM_API_KEY", "")
        model = os.getenv("LLM_MODEL", "openrouter/free")
        if not api_key:
            raise RuntimeError("Set LLM_API_KEY in .env (use 'ollama' for local Ollama).")
    min_delay = max(0.0, float(os.getenv("LLM_MIN_DELAY_SECONDS", "3.2")))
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
                    if "openrouter.ai" in base_url:
                        print("[Rate Limit] Requests still blocked. You may have reached OpenRouter's free daily cap (often 50 requests/day). Try Ollama Preset B or another provider in .env.")
                    else:
                        print("[Rate Limit] Requests still blocked. Check your model's quota or try another provider in .env.")
                raise
            delay = 4 * (2 ** attempt)
            tier = "Free tier" if "openrouter.ai" in base_url else "Model serving"
            print(f"[Rate Limit] {tier} busy, retrying in {delay}s...")
            time.sleep(delay)
