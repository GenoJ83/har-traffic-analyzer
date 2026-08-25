from typing import List, Dict, Any
from src.core.har_model import HarEntry

class HarTrafficEngine:
    @staticmethod
    def summarize(entries: List[HarEntry]) -> Dict[str, Any]:
        slow_urls = [e.url for e in entries if e.is_slow()]
        total_time = sum(e.duration_ms for e in entries)
        total_bytes = sum(e.response_size for e in entries)
        return {"total_requests": len(entries), "total_time_ms": total_time, "total_bytes": total_bytes, "slow_requests": slow_urls}
