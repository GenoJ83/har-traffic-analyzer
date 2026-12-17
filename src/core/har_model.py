"""HAR 1.2 domain model capturing request timings, MIME classification, and response headers."""
from __future__ import annotations

from urllib.parse import urlparse


class HarEntry:
    def __init__(
        self,
        url: str,
        status_code: int,
        response_size: int,
        duration_ms: float,
        method: str = "GET",
        mime_type: str = "",
        timings: dict[str, float] | None = None,
        response_headers: dict[str, str] | None = None,
    ) -> None:
        self.url = url
        self.status_code = int(status_code)
        self.response_size = max(0, int(response_size))
        self.duration_ms = max(0.0, float(duration_ms))
        self.method = method.upper()
        self.mime_type = mime_type.lower()
        self.timings = timings or {}
        self.response_headers = {k.lower(): v for k, v in (response_headers or {}).items()}

    def is_slow(self, threshold_ms: float = 500.0) -> bool:
        return self.duration_ms > threshold_ms

    @property
    def host(self) -> str:
        return urlparse(self.url).netloc or "unknown"

    @property
    def ttfb_ms(self) -> float:
        return max(0.0, float(self.timings.get("wait", self.duration_ms)))

    @property
    def asset_category(self) -> str:
        mt = self.mime_type
        if "javascript" in mt or self.url.endswith(".js"):
            return "script"
        if "css" in mt or self.url.endswith(".css"):
            return "stylesheet"
        if "image" in mt or any(self.url.endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".webp", ".svg")):
            return "image"
        if "json" in mt or "/api/" in self.url:
            return "api"
        if "html" in mt:
            return "document"
        return "other"

    @property
    def is_compressed(self) -> bool:
        enc = self.response_headers.get("content-encoding", "").lower()
        return any(alg in enc for alg in ("gzip", "br", "zstd", "deflate"))

    @property
    def cache_control(self) -> str:
        return self.response_headers.get("cache-control", "")
