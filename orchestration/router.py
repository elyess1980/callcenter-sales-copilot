import json
import os
import random
import time

from groq import Groq


def _is_rate_limit(exc: Exception) -> bool:
    text = f"{type(exc).__name__} {exc}".lower()
    return "429" in text or "rate limit" in text or "rate_limit" in text


class ModelRouter:
    """Groq client: primary then fallback model, 429 backoff with jitter, JSON schema output."""

    def __init__(self):
        self._client = None
        self.primary = os.getenv("GROQ_PRIMARY_MODEL", os.getenv("PRIMARY_MODEL", "openai/gpt-oss-120b"))
        self.fallback = os.getenv("GROQ_FALLBACK_MODEL", os.getenv("FALLBACK_MODEL", "openai/gpt-oss-20b"))
        self.judge = os.getenv("JUDGE_MODEL", self.fallback)
        self.max_retries = int(os.getenv("LLM_MAX_RETRIES", "3"))
        self.last_usage = {}

    @property
    def client(self):
        if self._client is None:
            self._client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        return self._client

    @staticmethod
    def _backoff(attempt: int) -> None:
        time.sleep(min(8.0, 0.5 * (2 ** attempt)) + random.uniform(0.0, 0.4))

    def _create(self, model: str, messages, temperature: float, response_format):
        kwargs = {"model": model, "messages": messages, "temperature": temperature}
        if response_format is not None:
            kwargs["response_format"] = response_format
        last_error = None
        for attempt in range(self.max_retries):
            try:
                resp = self.client.chat.completions.create(**kwargs)
                usage = getattr(resp, "usage", None)
                self.last_usage = {
                    "model": model,
                    "prompt_tokens": getattr(usage, "prompt_tokens", 0) if usage else 0,
                    "completion_tokens": getattr(usage, "completion_tokens", 0) if usage else 0,
                }
                return resp.choices[0].message.content or ""
            except Exception as exc:  # noqa: BLE001 - provider errors are classified below
                last_error = exc
                if _is_rate_limit(exc):
                    self._backoff(attempt)
                    continue
                raise
        raise last_error

    def chat(self, messages, model=None, response_format=None, temperature=0.2):
        primary = model or self.primary
        try:
            return self._create(primary, messages, temperature, response_format)
        except Exception as first_error:  # noqa: BLE001
            if response_format is not None:
                try:
                    return self._create(primary, messages, temperature, None)
                except Exception:  # noqa: BLE001
                    pass
            try:
                return self._create(self.fallback, messages, temperature, None)
            except Exception:  # noqa: BLE001
                raise first_error

    def structured(self, messages, schema=None, model=None):
        response_format = None
        if schema:
            response_format = {
                "type": "json_schema",
                "json_schema": {"name": "decision", "strict": True, "schema": schema},
            }
        text = self.chat(messages, model=model, response_format=response_format, temperature=0.0)
        try:
            return json.loads(text)
        except Exception:  # noqa: BLE001
            start, end = text.find("{"), text.rfind("}")
            if start != -1 and end > start:
                try:
                    return json.loads(text[start:end + 1])
                except Exception:  # noqa: BLE001
                    pass
        return {}
