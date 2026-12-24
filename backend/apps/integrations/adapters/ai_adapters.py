"""AI Model (LLM) & Embedding Provider Adapters: Google Gemini & OpenAI."""
from __future__ import annotations

import json
from typing import Any, Iterator

from .base import BaseProviderAdapter, ProviderResponse


class GeminiAdapter(BaseProviderAdapter):
    provider_slug = "google-gemini"
    provider_name = "Google Gemini"
    category_slug = "ai_llm"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "gemini-2.0-flash", "base_url": "https://generativelanguage.googleapis.com/v1beta"}

    def _endpoint(self, model_name: str, action: str = "generateContent") -> str:
        base = (self.config.get("base_url") or self.config_schema["base_url"]).rstrip("/")
        return f"{base}/models/{model_name}:{action}?key={self.secrets.get('api_key', '')}"

    def generate_text(
        self,
        prompt: str,
        *,
        messages: list[dict[str, str]] | None = None,
        json_output: bool = False,
        max_tokens: int = 1024,
    ) -> ProviderResponse:
        model = self.config.get("model_name") or self.config_schema["model_name"]
        contents = []
        for m in messages or []:
            role = "model" if m.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})
        if prompt:
            contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {"maxOutputTokens": max_tokens},
        }
        if json_output:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        res = self._execute_with_retry("POST", self._endpoint(model), {}, payload)
        if not res.ok:
            return res
        candidates = res.data.get("candidates") or []
        text = ""
        if candidates:
            parts = (candidates[0].get("content") or {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts)
        meta = res.data.get("usageMetadata") or {}
        res.usage = {
            "prompt_tokens": meta.get("promptTokenCount", 0),
            "completion_tokens": meta.get("candidatesTokenCount", 0),
        }
        parsed_json = None
        if json_output and text:
            try:
                parsed_json = json.loads(text)
            except json.JSONDecodeError:
                res.ok = False
                res.error_code = "INVALID_JSON_OUTPUT"
                res.error_message = "Model did not return valid JSON."
                return res
        res.data = {"text": text, "json": parsed_json, "model": model}
        return res

    def stream_chunks(self, prompt: str) -> Iterator[str]:
        res = self.generate_text(prompt)
        if res.ok and res.data.get("text"):
            for word in res.data["text"].split(" "):
                yield word + " "


class OpenAIAdapter(BaseProviderAdapter):
    provider_slug = "openai"
    provider_name = "OpenAI"
    category_slug = "ai_llm"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "gpt-4o-mini", "base_url": "https://api.openai.com/v1"}

    def generate_text(
        self,
        prompt: str,
        *,
        messages: list[dict[str, str]] | None = None,
        json_output: bool = False,
        max_tokens: int = 1024,
    ) -> ProviderResponse:
        model = self.config.get("model_name") or self.config_schema["model_name"]
        base = (self.config.get("base_url") or self.config_schema["base_url"]).rstrip("/")
        msgs = list(messages or [])
        if prompt:
            msgs.append({"role": "user", "content": prompt})
        payload: dict[str, Any] = {"model": model, "messages": msgs, "max_tokens": max_tokens}
        if json_output:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.secrets.get('api_key', '')}"}
        res = self._execute_with_retry("POST", f"{base}/chat/completions", headers, payload)
        if not res.ok:
            return res
        choices = res.data.get("choices") or []
        text = ((choices[0].get("message") or {}).get("content") or "") if choices else ""
        usage = res.data.get("usage") or {}
        res.usage = {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        }
        parsed_json = None
        if json_output and text:
            try:
                parsed_json = json.loads(text)
            except json.JSONDecodeError:
                res.ok = False
                res.error_code = "INVALID_JSON_OUTPUT"
                res.error_message = "Model did not return valid JSON."
                return res
        res.data = {"text": text, "json": parsed_json, "model": model}
        return res


class GeminiEmbeddingAdapter(BaseProviderAdapter):
    provider_slug = "google-gemini-embed"
    provider_name = "Google Gemini Embeddings"
    category_slug = "ai_embedding"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "text-embedding-004", "expected_dim": 768}

    def embed_texts(self, texts: list[str], *, expected_dim: int | None = None) -> ProviderResponse:
        model = self.config.get("model_name") or self.config_schema["model_name"]
        dim = expected_dim or int(self.config.get("expected_dim") or 768)
        base = (self.config.get("base_url") or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
        url = f"{base}/models/{model}:batchEmbedContents?key={self.secrets.get('api_key', '')}"
        payload = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": t}]}} for t in texts]}
        res = self._execute_with_retry("POST", url, {}, payload)
        if not res.ok:
            return res
        vectors = [e.get("values", []) for e in (res.data.get("embeddings") or [])]
        for vec in vectors:
            if len(vec) != dim:
                return ProviderResponse(
                    ok=False,
                    provider_slug=self.provider_slug,
                    category_slug=self.category_slug,
                    error_code="DIMENSION_MISMATCH",
                    error_message=f"Expected embedding dimension {dim}, got {len(vec)}.",
                )
        res.data = {"vectors": vectors, "dimensions": dim, "model": model}
        return res


class OpenAIEmbeddingAdapter(BaseProviderAdapter):
    provider_slug = "openai-embed"
    provider_name = "OpenAI Embeddings"
    category_slug = "ai_embedding"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "text-embedding-3-small", "expected_dim": 1536}

    def embed_texts(self, texts: list[str], *, expected_dim: int | None = None) -> ProviderResponse:
        model = self.config.get("model_name") or self.config_schema["model_name"]
        dim = expected_dim or int(self.config.get("expected_dim") or 1536)
        base = (self.config.get("base_url") or "https://api.openai.com/v1").rstrip("/")
        headers = {"Authorization": f"Bearer {self.secrets.get('api_key', '')}"}
        res = self._execute_with_retry("POST", f"{base}/embeddings", headers, {"model": model, "input": texts})
        if not res.ok:
            return res
        vectors = [row.get("embedding", []) for row in (res.data.get("data") or [])]
        for vec in vectors:
            if len(vec) != dim:
                return ProviderResponse(
                    ok=False,
                    provider_slug=self.provider_slug,
                    category_slug=self.category_slug,
                    error_code="DIMENSION_MISMATCH",
                    error_message=f"Expected embedding dimension {dim}, got {len(vec)}.",
                )
        res.data = {"vectors": vectors, "dimensions": dim, "model": model}
        return res


class ClaudeAdapter(BaseProviderAdapter):
    provider_slug = "anthropic-claude"
    provider_name = "Anthropic Claude"
    category_slug = "ai_llm"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "claude-3-5-sonnet-latest", "base_url": "https://api.anthropic.com/v1"}

    def generate_text(
        self,
        prompt: str,
        *,
        messages: list[dict[str, str]] | None = None,
        json_output: bool = False,
        max_tokens: int = 1024,
    ) -> ProviderResponse:
        model = self.config.get("model_name") or self.config_schema["model_name"]
        base = (self.config.get("base_url") or self.config_schema["base_url"]).rstrip("/")
        msgs = list(messages or [])
        if prompt:
            msgs.append({"role": "user", "content": prompt})
        payload: dict[str, Any] = {"model": model, "max_tokens": max_tokens, "messages": msgs}
        headers = {
            "x-api-key": self.secrets.get("api_key", ""),
            "anthropic-version": "2023-06-01",
        }
        res = self._execute_with_retry("POST", f"{base}/messages", headers, payload)
        if not res.ok:
            return res
        blocks = res.data.get("content") or []
        text = "".join(b.get("text", "") for b in blocks if isinstance(b, dict))
        usage = res.data.get("usage") or {}
        res.usage = {
            "prompt_tokens": usage.get("input_tokens", 0),
            "completion_tokens": usage.get("output_tokens", 0),
        }
        parsed_json = None
        if json_output and text:
            try:
                parsed_json = json.loads(text)
            except json.JSONDecodeError:
                res.ok = False
                res.error_code = "INVALID_JSON_OUTPUT"
                res.error_message = "Model did not return valid JSON."
                return res
        res.data = {"text": text, "json": parsed_json, "model": model}
        return res


class GenericOpenAICompatibleAdapter(OpenAIAdapter):
    """Supports ANY OpenAI-compatible API: Groq, DeepSeek, Mistral, Together, OpenRouter, Ollama, etc."""
    provider_slug = "custom-openai-compatible"
    provider_name = "Custom / OpenAI-Compatible API"
    category_slug = "ai_llm"
    required_secrets = ("api_key",)
    config_schema = {"model_name": "", "base_url": "https://api.example.com/v1"}
