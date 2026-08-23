import json
from typing import List
from src.core.har_model import HarEntry

class HarParser:
    @staticmethod
    def parse_entries(har_json: str) -> List[HarEntry]:
        data = json.loads(har_json)
        entries = []
        for item in data.get("log", {}).get("entries", []):
            req_url = item.get("request", {}).get("url", "")
            resp_status = item.get("response", {}).get("status", 200)
            size = item.get("response", {}).get("bodySize", 0)
            time_ms = item.get("time", 0.0)
            entries.append(HarEntry(req_url, resp_status, size, time_ms))
        return entries
