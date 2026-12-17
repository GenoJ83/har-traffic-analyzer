# HAR Traffic Analyzer

[![CI](https://github.com/GenoJ83/har-traffic-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/GenoJ83/har-traffic-analyzer/actions)
[![Release](https://img.shields.io/badge/release-v1.1.0-brightgreen)](https://github.com/GenoJ83/har-traffic-analyzer/releases/tag/v1.1.0)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%20|%203.11%20|%203.12-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A **zero-dependency HTTP Archive (HAR 1.2) performance analyzer** and CI latency budget gate. Inspect browser or synthetic `.har` captures directly from the terminal with **ASCII latency waterfalls**, **`p50`/`p95`/`p99` timing percentiles**, **asset-category rollups**, and automated audits for **HTTP errors**, **uncompressed text payloads**, and **missing cache headers**.

---

## Table of Contents

- [Architecture & Dataflow](#architecture--dataflow)
- [Key Capabilities](#key-capabilities)
- [Installation](#installation)
- [CLI Reference & Quickstart](#cli-reference--quickstart)
- [Captured Waterfall & Audit Output](#captured-waterfall--audit-output)
- [Built-In Performance Audit Rules](#built-in-performance-audit-rules)
- [Project Structure](#project-structure)
- [Testing & CI Quality Gates](#testing--ci-quality-gates)
- [Contributing & Security](#contributing--security)

---

## Architecture & Dataflow

```mermaid
flowchart LR
    HAR["Browser / Playwright .har (HAR 1.2 JSON)"] --> Parser["HarParser (src/parsers/har_parser.py)"]
    Parser --> Model["HarEntry (Timings, MIME Category, Headers)"]
    Model --> Engine["HarTrafficEngine (src/engine/traffic_engine.py)"]
    Engine --> Metrics["p50 / p95 / p99 Latency & Category Breakdown"]
    Engine --> Audit["Audit Rules (HAR001–HAR004)"]
    Engine --> Waterfall["ASCII Latency Waterfall Renderer"]
    Metrics & Audit & Waterfall --> CLI["har-analyze CLI (--format summary|waterfall|json --fail-on-error)"]
```

---

## Key Capabilities

- **Full HAR 1.2 Parsing**: Extracts request methods, hosts, status codes, transfer/content sizes, fine-grained timing phases (`dns`, `connect`, `wait`/TTFB, `receive`), MIME asset categories (`document`, `script`, `stylesheet`, `image`, `api`, `other`), and case-insensitive response headers (`Content-Encoding`, `Cache-Control`).
- **Latency Distribution & Category Rollups**: Computes exact `p50`, `p95`, and `p99` request durations plus per-asset-type request counts, transfer bytes, and cumulative load time.
- **Terminal Latency Waterfall**: Ranks the slowest requests visually in any terminal without requiring a browser GUI.
- **CI Performance Budget Gate**: Combine `--slow-ms <ms>` with `--fail-on-error` to exit with code `1` whenever HTTP `4xx`/`5xx` failures or slow-request budget violations appear in automated E2E browser captures.
- **Zero Runtime Dependencies**: Pure Python standard library (`json`, `urllib.parse`, `argparse`, `collections`).

---

## Installation

```bash
git clone https://github.com/GenoJ83/har-traffic-analyzer.git
cd har-traffic-analyzer

pip install -e ".[dev]"
```

---

## CLI Reference & Quickstart

```bash
# 1. Human-readable summary + audit findings
python -m src.cli --input examples/sample_capture.har

# 2. Render sorted ASCII latency waterfall
python -m src.cli --input examples/sample_capture.har --format waterfall

# 3. Export structured JSON report
python -m src.cli --input examples/sample_capture.har --json

# 4. Enforce CI performance budget (exits 1 on 4xx/5xx or requests > 500ms)
python -m src.cli --input examples/sample_capture.har --slow-ms 500 --fail-on-error
```

### CLI Options

| Flag | Default | Description |
|---|---|---|
| `--input`, `-i` | *(optional)* | Path to a HAR 1.2 `.har` file |
| `--slow-ms` | `500.0` | Slow-request warning/budget threshold in milliseconds |
| `--format` | `summary` | Output renderer: `summary`, `waterfall`, or `json` |
| `--json` | `False` | Shorthand for `--format json` |
| `--fail-on-error` | `False` | Exit with code `1` if HTTP `4xx`/`5xx` errors or slow requests exist |
| `--version` | — | Display installed CLI version |

---

## Captured Waterfall & Audit Output

### Waterfall (`--format waterfall` on `examples/sample_capture.har`)

```text
STATUS TIME(ms) SIZE(KB) WATERFALL                            URL
------------------------------------------------------------------------------------------
200       742.5    240.0 #################################### https://cdn.example.com/static/bundle.js
502       310.0      0.5 ###############                      https://api.example.com/api/v1/telemetry
200       124.2      6.0 ######                               https://api.example.com/api/v1/feed
200        85.4     18.0 ####                                 https://app.example.com/
```

---

## Built-In Performance Audit Rules

| Rule ID | Severity | Trigger Condition | Why It Matters |
|---|---|---|---|
| `HAR001` | `ERROR` | Response HTTP status ≥ `400` | Broken API endpoints or missing static assets degrade UX |
| `HAR002` | `WARNING` | `duration_ms > --slow-ms` | Identifies tail-latency bottlenecks blocking page interactivity |
| `HAR003` | `WARNING` | Script/CSS/API/HTML payload ≥ `10 KB` without `gzip`/`br`/`zstd` | Enabling Brotli/Gzip typically cuts text transfer size by 65–80% |
| `HAR004` | `INFO` | Static asset missing `Cache-Control` header | Causes avoidable re-downloads on repeat navigation |

---

## Project Structure

```text
har-traffic-analyzer/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   └── workflows/ci.yml         # Python 3.10–3.12 matrix (Ruff, Mypy, Pytest + Coverage)
├── examples/
│   └── sample_capture.har       # Realistic 4-entry HAR 1.2 fixture
├── src/
│   ├── cli.py                   # `har-analyze` CLI entrypoint
│   ├── core/har_model.py        # HarEntry domain model (timings, MIME, compression, cache)
│   ├── parsers/har_parser.py    # HAR 1.2 JSON file & string parser
│   └── engine/traffic_engine.py # Percentiles, category rollups, audit rules & ASCII waterfall
├── tests/
│   └── test_e2e_har_cli.py      # Fixture parsing, audit rules, waterfall & CLI exit-code tests
└── pyproject.toml
```

---

## Testing & CI Quality Gates

```bash
ruff check src/core/har_model.py src/parsers/har_parser.py src/engine/traffic_engine.py src/cli.py tests/test_e2e_har_cli.py
mypy src/core/har_model.py src/parsers/har_parser.py src/engine/traffic_engine.py src/cli.py
PYTHONPATH=. pytest --cov=src/core --cov=src/parsers --cov=src/engine --cov-report=term-missing tests/
```

---

## Contributing & Security

- Contribution guide: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security policy: [SECURITY.md](SECURITY.md)
- License: [MIT License](LICENSE)
