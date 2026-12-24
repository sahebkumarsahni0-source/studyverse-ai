"""Internet Search Adapters: Google Programmable Search & Bing Web Search."""
from __future__ import annotations

from urllib.parse import urlencode, urlparse

from .base import BaseProviderAdapter, ProviderResponse


def is_safe_public_url(url: str) -> bool:
    try:
        parsed = urlparse(url or "")
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return False
        host = parsed.hostname.lower()
        if host in ("localhost", "127.0.0.1", "0.0.0.0") or host.startswith(("10.", "192.168.", "169.254.")):
            return False
        return True
    except Exception:
        return False


class GoogleProgrammableSearchAdapter(BaseProviderAdapter):
    provider_slug = "google-cse"
    provider_name = "Google Programmable Search"
    category_slug = "internet_search"
    required_secrets = ("api_key",)
    config_schema = {"search_engine_id": "", "base_url": "https://www.googleapis.com/customsearch/v1"}

    def search(self, query: str, *, num: int = 5) -> ProviderResponse:
        cx = (self.config.get("search_engine_id") or "").strip()
        if not cx:
            return ProviderResponse(
                ok=False,
                provider_slug=self.provider_slug,
                category_slug=self.category_slug,
                error_code="MISSING_CONFIG",
                error_message="Missing search_engine_id (cx) configuration.",
            )
        base = self.config.get("base_url") or self.config_schema["base_url"]
        params = urlencode({"key": self.secrets.get("api_key", ""), "cx": cx, "q": query, "num": min(max(1, num), 10)})
        res = self._execute_with_retry("GET", f"{base}?{params}", {}, None)
        if not res.ok:
            return res
        results = []
        for item in res.data.get("items") or []:
            link = item.get("link", "")
            if is_safe_public_url(link):
                results.append({
                    "title": item.get("title", ""),
                    "url": link,
                    "snippet": item.get("snippet", ""),
                    "auto_verified": False,
                })
        res.data = {"results": results, "requires_source_verification": True}
        return res


class BingSearchAdapter(BaseProviderAdapter):
    provider_slug = "bing-search"
    provider_name = "Bing Web Search API"
    category_slug = "internet_search"
    required_secrets = ("api_key",)
    config_schema = {"base_url": "https://api.bing.microsoft.com/v7.0/search"}

    def search(self, query: str, *, num: int = 5) -> ProviderResponse:
        base = self.config.get("base_url") or self.config_schema["base_url"]
        params = urlencode({"q": query, "count": min(max(1, num), 10)})
        headers = {"Ocp-Apim-Subscription-Key": self.secrets.get("api_key", "")}
        res = self._execute_with_retry("GET", f"{base}?{params}", headers, None)
        if not res.ok:
            return res
        results = []
        for item in (res.data.get("webPages") or {}).get("value") or []:
            link = item.get("url", "")
            if is_safe_public_url(link):
                results.append({
                    "title": item.get("name", ""),
                    "url": link,
                    "snippet": item.get("snippet", ""),
                    "auto_verified": False,
                })
        res.data = {"results": results, "requires_source_verification": True}
        return res
