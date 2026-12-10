"""
scripts/run_benchmarks.py
Reproducible benchmark harness for Item 3 (Deck metrics: Precision, Recall, F1,
per-file latency, hallucination rate) and Item 10 (Full OWASP 975 & CryptoAPI-Bench
181 dataset check).

Usage:
    python scripts/run_benchmarks.py
    python scripts/run_benchmarks.py --unsandboxed-host-compile
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from pqc_agent.evaluator import format_evaluation_txt, run_evaluation_suite


def main() -> None:
    parser = argparse.ArgumentParser(description="Run PQC Empirical Benchmark Suite")
    parser.add_argument(
        "--unsandboxed-host-compile",
        action="store_true",
        help="Explicitly run unsandboxed host compilation instead of default Docker sandbox.",
    )
    parser.add_argument(
        "--use-llm",
        action="store_true",
        help="Run live Gemini LLM synthesis during benchmark evaluation.",
    )
    parser.add_argument(
        "--json-out",
        type=str,
        default="",
        help="Optional path to save full JSON benchmark report.",
    )
    args = parser.parse_args()

    mode = "local_host_explicit" if args.unsandboxed_host_compile else None
    report = run_evaluation_suite(sandbox_mode=mode, use_llm=args.use_llm)
    print(format_evaluation_txt(report))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Saved JSON report to {args.json_out}")


if __name__ == "__main__":
    main()
