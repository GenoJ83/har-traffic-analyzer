"""HAR performance analyzer: latency percentiles, caching/compression audits, and ASCII waterfall renderer."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List

from src.core.har_model import HarEntry


def _percentile(values: List[float], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = (pct / 100.0) * (len(s) - 1)
    lo = int(idx)
    hi = min(len(s) - 1, lo + 1)
    return s[lo] + (idx - lo) * (s[hi] - s[lo])


class HarTrafficEngine:
    @staticmethod
    def summarize(entries: List[HarEntry], slow_threshold_ms: float = 500.0) -> Dict[str, Any]:
        slow_urls = [e.url for e in entries if e.is_slow(slow_threshold_ms)]
        total_time = round(sum(e.duration_ms for e in entries), 2)
        total_bytes = sum(e.response_size for e in entries)
        durations = [e.duration_ms for e in entries]
        failed = [e for e in entries if e.status_code >= 400]

        by_category: Dict[str, Dict[str, Any]] = {}
        grouped: dict[str, list[HarEntry]] = defaultdict(list)
        for e in entries:
            grouped[e.asset_category].append(e)
        for cat, items in sorted(grouped.items()):
            by_category[cat] = {
                "count": len(items),
                "total_bytes": sum(x.response_size for x in items),
                "total_time_ms": round(sum(x.duration_ms for x in items), 2),
            }

        audit_issues: list[dict[str, Any]] = []
        for e in entries:
            if e.status_code >= 400:
                audit_issues.append({"rule": "HAR001", "severity": "ERROR", "url": e.url, "detail": f"HTTP {e.status_code} failure"})
            if e.is_slow(slow_threshold_ms):
                audit_issues.append({"rule": "HAR002", "severity": "WARNING", "url": e.url, "detail": f"Slow request ({e.duration_ms:.1f}ms > {slow_threshold_ms:.0f}ms)"})
            if e.asset_category in ("script", "stylesheet", "api", "document") and e.response_size >= 10_240 and not e.is_compressed:
                audit_issues.append({"rule": "HAR003", "severity": "WARNING", "url": e.url, "detail": f"Uncompressed text payload ({e.response_size} bytes)"})
            if e.asset_category in ("script", "stylesheet", "image") and not e.cache_control:
                audit_issues.append({"rule": "HAR004", "severity": "INFO", "url": e.url, "detail": "Static asset missing Cache-Control header"})

        return {
            "total_requests": len(entries),
            "error_count": len(failed),
            "total_time_ms": total_time,
            "total_bytes": total_bytes,
            "p50_ms": round(_percentile(durations, 50.0), 2),
            "p95_ms": round(_percentile(durations, 95.0), 2),
            "p99_ms": round(_percentile(durations, 99.0), 2),
            "slow_requests": slow_urls,
            "by_category": by_category,
            "audit_issues": audit_issues,
        }

    @staticmethod
    def render_waterfall(entries: List[HarEntry], width: int = 36) -> str:
        if not entries:
            return "(no entries)"
        max_ms = max(e.duration_ms for e in entries) or 1.0
        lines = [f"{'STATUS':6s} {'TIME(ms)':>8s} {'SIZE(KB)':>8s} {'WATERFALL':{width}s} URL"]
        lines.append("-" * (30 + width + 24))
        for e in sorted(entries, key=lambda x: x.duration_ms, reverse=True):
            bar_len = max(1, int(round((e.duration_ms / max_ms) * width)))
            bar = "#" * bar_len
            short_url = e.url if len(e.url) <= 48 else "..." + e.url[-45:]
            lines.append(f"{e.status_code:<6d} {e.duration_ms:8.1f} {e.response_size / 1024:8.1f} {bar:{width}s} {short_url}")
        return "\n".join(lines)
