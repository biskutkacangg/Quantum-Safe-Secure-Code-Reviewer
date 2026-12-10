"""
scripts/prepare_benchmark_datasets.py
Prepares cloned OWASP BenchmarkJava (975 crypto/hash/weakrand cases) and
CryptoAPI-Bench (181+ Java cases) under datasets/owasp_benchmark/ and
datasets/cryptoapi_bench/ for pqc_agent.evaluator.load_full_benchmark_datasets().
"""

from __future__ import annotations

import csv
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from pqc_agent.evaluator import load_full_benchmark_datasets

DATASETS_DIR = ROOT_DIR / "datasets"
OWASP_SRC = DATASETS_DIR / "owasp_benchmark_src"
OWASP_DST = DATASETS_DIR / "owasp_benchmark"
CB_SRC = DATASETS_DIR / "cryptoapi_bench_src"
CB_DST = DATASETS_DIR / "cryptoapi_bench"

OWASP_CRYPTO_CATEGORIES = {"crypto", "hash", "weakrand"}


def prepare_owasp() -> int:
    """Copy expectedresults-*.csv and matching crypto/hash/weakrand test files."""
    if not OWASP_SRC.exists():
        raise FileNotFoundError(f"Missing OWASP source clone at {OWASP_SRC}")

    csv_files = sorted(OWASP_SRC.glob("expectedresults*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No expectedresults*.csv found in {OWASP_SRC}")
    csv_src = csv_files[0]

    # Index all testcode Java/Python sources in OWASP_SRC
    src_index: dict[str, Path] = {}
    for ext in ("*.java", "*.py"):
        for path in OWASP_SRC.rglob(ext):
            src_index.setdefault(path.stem, path)

    if OWASP_DST.exists():
        shutil.rmtree(OWASP_DST)
    OWASP_DST.mkdir(parents=True, exist_ok=True)
    shutil.copy2(csv_src, OWASP_DST / csv_src.name)

    testcode_dst = OWASP_DST / "testcode"
    testcode_dst.mkdir(parents=True, exist_ok=True)

    copied = 0
    with csv_src.open("r", encoding="utf-8", errors="replace") as fh:
        for row in csv.reader(fh):
            if not row or row[0].startswith("#") or len(row) < 4:
                continue
            test_name, category = row[0].strip(), row[1].strip()
            if category not in OWASP_CRYPTO_CATEGORIES:
                continue
            src_file = src_index.get(test_name)
            if src_file is None:
                continue
            shutil.copy2(src_file, testcode_dst / src_file.name)
            copied += 1

    print(f"[OK] Prepared OWASP Benchmark: {copied} crypto/hash/weakrand cases -> {OWASP_DST}")
    return copied


def prepare_cryptoapi_bench() -> int:
    """Copy CryptoAPI-Bench Java source files into datasets/cryptoapi_bench/."""
    if not CB_SRC.exists():
        raise FileNotFoundError(f"Missing CryptoAPI-Bench source clone at {CB_SRC}")

    java_root = CB_SRC / "src" / "main" / "java"
    if not java_root.exists():
        java_root = CB_SRC

    if CB_DST.exists():
        shutil.rmtree(CB_DST)
    CB_DST.mkdir(parents=True, exist_ok=True)

    copied = 0
    for jf in sorted(java_root.rglob("*.java")):
        if "test" in jf.parts:
            continue
        rel = jf.relative_to(java_root)
        dest = CB_DST / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(jf, dest)
        copied += 1

    print(f"[OK] Prepared CryptoAPI-Bench: {copied} Java cases -> {CB_DST}")
    return copied


def main() -> None:
    prepare_owasp()
    prepare_cryptoapi_bench()

    status = load_full_benchmark_datasets(DATASETS_DIR)
    print(
        f"[VERIFY] status={status['status']} | "
        f"OWASP={status['owasp_found']}/{status['owasp_expected']} | "
        f"CryptoAPI-Bench={status['cryptoapi_found']}/{status['cryptoapi_expected']}"
    )
    if not status["full_dataset_available"]:
        for detail in status["missing_details"]:
            print(f"[ERROR] {detail}")
        sys.exit(1)


if __name__ == "__main__":
    main()
