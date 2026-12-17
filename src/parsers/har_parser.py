"""Standards-compliant HAR 1.2 JSON file and string parser."""
from __future__ import annotations

import json
import pathlib
from typing import List

from src.core.har_model import HarEntry


class HarParser:
    @staticmethod
    def parse_entries(har_json: str) -> List[HarEntry]:
        data = json.loads(har_json)
        entries: List[HarEntry] = []
        for item in data.get("log", {}).get("entries", []):
            req = item.get("request", {})
            resp = item.get("response", {})
            content = resp.get("content", {})
            headers = {
                str(h.get("name", "")).lower(): str(h.get("value", ""))
                for h in resp.get("headers", [])
                if isinstance(h, dict) and h.get("name")
            }
            body_size = resp.get("bodySize", 0)
            if not body_size or body_size < 0:
                body_size = content.get("size", 0) or 0
            entries.append(HarEntry(
                url=req.get("url", ""),
                status_code=resp.get("status", 200),
                response_size=int(body_size),
                duration_ms=float(item.get("time", 0.0) or 0.0),
                method=req.get("method", "GET"),
                mime_type=content.get("mimeType", headers.get("content-type", "")),
                timings=item.get("timings", {}),
                response_headers=headers,
            ))
        return entries

    @classmethod
    def parse_file(cls, path: str | pathlib.Path) -> List[HarEntry]:
        return cls.parse_entries(pathlib.Path(path).read_text(encoding="utf-8"))
