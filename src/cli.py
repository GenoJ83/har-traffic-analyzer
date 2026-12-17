"""CLI entrypoint (`har-analyze`) for auditing HAR 1.2 captures in local shells and CI pipelines."""
from __future__ import annotations

import argparse
import json
import sys

from src import __version__
from src.engine.traffic_engine import HarTrafficEngine
from src.parsers.har_parser import HarParser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="har-analyze",
        description="HTTP Archive (HAR 1.2) latency waterfall analyzer, asset auditor & CI budget gate",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--input", "-i", type=str, help="Path to .har capture file")
    parser.add_argument("--slow-ms", type=float, default=500.0, help="Slow request threshold in ms (default: 500)")
    parser.add_argument("--format", choices=["summary", "waterfall", "json"], default="summary", help="Output format")
    parser.add_argument("--json", action="store_true", help="Shorthand for --format json")
    parser.add_argument("--fail-on-error", action="store_true", help="Exit 1 if HTTP 4xx/5xx or slow requests exceed budget")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.input:
        print(f"[har-traffic-analyzer] v{__version__} ready. Pass --input <capture.har> to analyze.")
        return 0

    entries = HarParser.parse_file(args.input)
    report = HarTrafficEngine.summarize(entries, slow_threshold_ms=args.slow_ms)
    fmt = "json" if args.json else args.format

    if fmt == "json":
        print(json.dumps(report, indent=2))
    elif fmt == "waterfall":
        print(HarTrafficEngine.render_waterfall(entries))
    else:
        print(f"HAR Traffic Report ({args.input})")
        print(f"  Requests : {report['total_requests']} (errors: {report['error_count']}, slow > {args.slow_ms:.0f}ms: {len(report['slow_requests'])})")
        print(f"  Latency  : p50={report['p50_ms']:.1f}ms  p95={report['p95_ms']:.1f}ms  p99={report['p99_ms']:.1f}ms")
        print(f"  Transfer : {report['total_bytes'] / 1024:.1f} KB")
        if report["audit_issues"]:
            print("  Findings :")
            for iss in report["audit_issues"]:
                print(f"    [{iss['severity']:7s}] {iss['rule']} {iss['detail']} -> {iss['url']}")

    if args.fail_on_error and (report["error_count"] > 0 or len(report["slow_requests"]) > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
