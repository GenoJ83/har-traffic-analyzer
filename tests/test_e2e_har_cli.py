"""End-to-end tests for HAR 1.2 parsing, performance auditing, waterfall rendering, and CLI exit gates."""
from __future__ import annotations

import json
import subprocess
import sys

from src.engine.traffic_engine import HarTrafficEngine
from src.parsers.har_parser import HarParser


def test_parses_sample_har_and_audits_compression_cache_and_errors():
    entries = HarParser.parse_file("examples/sample_capture.har")
    assert len(entries) == 4
    rep = HarTrafficEngine.summarize(entries, slow_threshold_ms=500.0)
    assert rep["error_count"] == 1
    assert len(rep["slow_requests"]) == 1
    rules = {i["rule"] for i in rep["audit_issues"]}
    assert {"HAR001", "HAR002", "HAR003", "HAR004"}.issubset(rules)

    wf = HarTrafficEngine.render_waterfall(entries)
    assert "bundle.js" in wf
    assert "502" in wf


def test_har_cli_json_waterfall_and_fail_gate():
    p_json = subprocess.run(
        [sys.executable, "-m", "src.cli", "--input", "examples/sample_capture.har", "--json"],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(p_json.stdout)
    assert data["total_requests"] == 4
    assert data["p95_ms"] > 500.0

    p_wf = subprocess.run(
        [sys.executable, "-m", "src.cli", "--input", "examples/sample_capture.har", "--format", "waterfall"],
        capture_output=True, text=True, check=True,
    )
    assert "WATERFALL" in p_wf.stdout

    p_fail = subprocess.run(
        [sys.executable, "-m", "src.cli", "--input", "examples/sample_capture.har", "--fail-on-error"],
        capture_output=True, text=True,
    )
    assert p_fail.returncode == 1
