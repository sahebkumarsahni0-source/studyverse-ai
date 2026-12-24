"""Centralized Provider Adapter Base Contract & Normalized Error/Retry Handling."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class ProviderResponse:
    ok: bool
    provider_slug: str
    category_slug: str
    data: dict[str, Any] = field(default_factory=dict)
    usage: dict[str, Any] = field(default_factory=dict)
    latency_ms: int = 0
    is_mock: bool = False
    error_code: str = ""
    error_message: str = ""
    status_code: int | None = None


TransportFn = Callable[[str, str, dict[str, str], dict[str, Any] | None, int], tuple[int, dict[str, Any]]]


def default_http_json_transport(
    method: str,
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any] | None,
    timeout_seconds: int = 15,
) -> tuple[int, dict[str, Any]]:
    """Real stdlib HTTP JSON transport used when live credentials are configured."""
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req_headers = {"Content-Type": "application/json", **headers}
    req = urllib.request.Request(url=url, data=body, headers=req_headers, method=method.upper())
    with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return resp.status, (json.loads(raw) if raw else {})


class BaseProviderAdapter:
    """Common interface for all STUDYVERSE AI third-party provider adapters."""

    provider_slug: str = ""
    provider_name: str = ""
    category_slug: str = ""
    required_secrets: tuple[str, ...] = ("api_key",)
    config_schema: dict[str, Any] = {}
    allows_auto_fallback: bool = True

    def __init__(
        self,
        *,
        secrets: dict[str, str] | None = None,
        config: dict[str, Any] | None = None,
        timeout_seconds: int = 15,
        max_retries: int = 2,
        transport: TransportFn | None = None,
    ) -> None:
        self.secrets = secrets or {}
        self.config = config or {}
        self.timeout_seconds = max(1, int(timeout_seconds))
        self.max_retries = max(0, int(max_retries))
        self.transport = transport or default_http_json_transport

    def validate_credentials(self) -> tuple[bool, str]:
        missing = [k for k in self.required_secrets if not (self.secrets.get(k) or "").strip()]
        if missing:
            return False, f"Missing required credentials: {', '.join(missing)}"
        return True, "ok"

    def normalize_error(self, exc: Exception) -> tuple[str, str]:
        if isinstance(exc, urllib.error.HTTPError):
            if exc.code in (401, 403):
                return "AUTH_FAILED", f"Authentication failed (HTTP {exc.code})."
            if exc.code == 429:
                return "RATE_LIMITED", "Provider rate limit exceeded (HTTP 429)."
            if exc.code >= 500:
                return "PROVIDER_UNAVAILABLE", f"Provider server error (HTTP {exc.code})."
            return "REQUEST_FAILED", f"HTTP error {exc.code}."
        if isinstance(exc, TimeoutError):
            return "TIMEOUT", "Provider request timed out."
        if isinstance(exc, json.JSONDecodeError):
            return "INVALID_RESPONSE", "Provider returned non-JSON response."
        if isinstance(exc, ValueError):
            return "VALIDATION_ERROR", str(exc)
        return "NETWORK_ERROR", str(exc)

    def _execute_with_retry(
        self,
        method: str,
        url: str,
        headers: dict[str, str],
        payload: dict[str, Any] | None = None,
    ) -> ProviderResponse:
        ok, err_msg = self.validate_credentials()
        if not ok:
            return ProviderResponse(
                ok=False,
                provider_slug=self.provider_slug,
                category_slug=self.category_slug,
                error_code="MISSING_CREDENTIALS",
                error_message=err_msg,
            )

        start = time.monotonic()
        last_code, last_msg = "NETWORK_ERROR", "Unknown error"
        for attempt in range(self.max_retries + 1):
            try:
                status_code, body = self.transport(method, url, headers, payload, self.timeout_seconds)
                latency_ms = int((time.monotonic() - start) * 1000)
                if 200 <= status_code < 300:
                    return ProviderResponse(
                        ok=True,
                        provider_slug=self.provider_slug,
                        category_slug=self.category_slug,
                        data=body,
                        latency_ms=latency_ms,
                        status_code=status_code,
                    )
                if status_code in (401, 403):
                    return ProviderResponse(
                        ok=False,
                        provider_slug=self.provider_slug,
                        category_slug=self.category_slug,
                        error_code="AUTH_FAILED",
                        error_message=f"Authentication failed (HTTP {status_code}).",
                        latency_ms=latency_ms,
                        status_code=status_code,
                    )
                if status_code == 429:
                    last_code, last_msg = "RATE_LIMITED", "Rate limited (HTTP 429)."
                else:
                    last_code, last_msg = "PROVIDER_ERROR", f"Provider returned HTTP {status_code}."
            except Exception as exc:
                last_code, last_msg = self.normalize_error(exc)
                if last_code in ("AUTH_FAILED", "VALIDATION_ERROR"):
                    break
            if attempt < self.max_retries:
                time.sleep(0.01 * (attempt + 1))

        return ProviderResponse(
            ok=False,
            provider_slug=self.provider_slug,
            category_slug=self.category_slug,
            error_code=last_code,
            error_message=last_msg,
            latency_ms=int((time.monotonic() - start) * 1000),
        )

    def test_connection(self) -> ProviderResponse:
        ok, err_msg = self.validate_credentials()
        if not ok:
            return ProviderResponse(
                ok=False,
                provider_slug=self.provider_slug,
                category_slug=self.category_slug,
                error_code="MISSING_CREDENTIALS",
                error_message=err_msg,
            )
        return ProviderResponse(
            ok=True,
            provider_slug=self.provider_slug,
            category_slug=self.category_slug,
            data={"status": "credentials_present_live_probe_ready"},
        )
