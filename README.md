# HAR Traffic Analyzer

[![CI](https://github.com/GenoJ83/har-traffic-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/GenoJ83/har-traffic-analyzer/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Zero-dependency **HTTP Archive (HAR 1.2)** analyzer that renders terminal latency waterfalls, computes `p50`/`p95`/`p99` timings, audits HTTP errors, uncompressed text payloads, and missing `Cache-Control` headers, and acts as a CI performance budget gate.

## Quickstart

```bash
pip install -e .

# Summary & audit report
python -m src.cli --input examples/sample_capture.har

# Terminal latency waterfall
python -m src.cli --input examples/sample_capture.har --format waterfall

# CI gate (exits 1 if HTTP 4xx/5xx or requests exceed --slow-ms)
python -m src.cli --input examples/sample_capture.har --slow-ms 500 --fail-on-error
```

## Captured Terminal Waterfall (`examples/sample_capture.har`)

```text
STATUS TIME(ms) SIZE(KB) WATERFALL                            URL
------------------------------------------------------------------------------------------
200       742.5    240.0 #################################### https://cdn.example.com/static/bundle.js
502       310.0      0.5 ###############                      https://api.example.com/api/v1/telemetry
200       124.2      6.0 ######                               https://api.example.com/api/v1/feed
200        85.4     18.0 ####                                 https://app.example.com/
```

## Built-In Audit Rules

| Rule | Severity | Condition |
|---|---|---|
| `HAR001` | ERROR | HTTP `4xx` / `5xx` error response |
| `HAR002` | WARNING | Request duration exceeds `--slow-ms` budget |
| `HAR003` | WARNING | Uncompressed script/CSS/API/HTML payload ≥ 10 KB |
| `HAR004` | INFO | Static asset missing `Cache-Control` header |

## Running Tests & Quality Gates

```bash
ruff check src/core/har_model.py src/parsers/har_parser.py src/engine/traffic_engine.py src/cli.py tests/test_e2e_har_cli.py
mypy src/core/har_model.py src/parsers/har_parser.py src/engine/traffic_engine.py src/cli.py
pytest --cov=src/core --cov=src/parsers --cov=src/engine --cov-report=term-missing tests/
```
