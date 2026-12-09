"""
scripts/fetch_real_benchmarks.py
Downloads unmodified official benchmark test cases from:
  1. CryptoAPI-Bench (CryptoGuardOSS/cryptoapi-bench, IEEE SecDev 2019)
  2. MASC (Secure-Platforms-Lab-W-M/MASC-Artifact, IEEE S&P 2022)
  3. OWASP Benchmark (OWASP-Benchmark/BenchmarkJava v1.2 & BenchmarkPython v0.1)
and records cryptographic SHA-256 digests and official ground-truth labels
in benchmarks/manifest.json.
"""

from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BENCH_DIR = ROOT_DIR / "benchmarks"

CB_BASE = "https://raw.githubusercontent.com/CryptoGuardOSS/cryptoapi-bench/master/src/main/java/org/cryptoapi/bench"
MASC_BASE = "https://raw.githubusercontent.com/Secure-Platforms-Lab-W-M/MASC-Artifact/main/minimal_flaws/src/main/java/com/minimals"
OWASP_JAVA_BASE = "https://raw.githubusercontent.com/OWASP-Benchmark/BenchmarkJava/master/src/main/java/org/owasp/benchmark/testcode"
OWASP_PY_BASE = "https://raw.githubusercontent.com/OWASP-Benchmark/BenchmarkPython/main/testcode"

CORPUS_SPECS = [
    # ── 1. CryptoAPI-Bench (12 official files: 9 vulnerable, 3 corrected safe controls) ──
    {
        "id": "CB-01",
        "suite": "CryptoAPI-Bench",
        "name": "InsecureAsymmetricCipherBBCase1.java (RSA-1024 Basic)",
        "rel_path": "cryptoapi_bench/InsecureAsymmetricCipherBBCase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/insecureasymmetriccrypto/InsecureAsymmetricCipherBBCase1.java",
    },
    {
        "id": "CB-02",
        "suite": "CryptoAPI-Bench",
        "name": "InsecureAsymmetricCipherABICase1.java (RSA-1024 Inter-Method)",
        "rel_path": "cryptoapi_bench/InsecureAsymmetricCipherABICase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/insecureasymmetriccrypto/InsecureAsymmetricCipherABICase1.java",
    },
    {
        "id": "CB-03",
        "suite": "CryptoAPI-Bench",
        "name": "InsecureAsymmetricCipherABPSCase1.java (RSA-1024 Path-Sensitive)",
        "rel_path": "cryptoapi_bench/InsecureAsymmetricCipherABPSCase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/insecureasymmetriccrypto/InsecureAsymmetricCipherABPSCase1.java",
    },
    {
        "id": "CB-04",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenCryptoBBCase1.java (DES/ECB Basic)",
        "rel_path": "cryptoapi_bench/BrokenCryptoBBCase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/brokencrypto/BrokenCryptoBBCase1.java",
    },
    {
        "id": "CB-05",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenCryptoBBCase2.java (Blowfish Basic)",
        "rel_path": "cryptoapi_bench/BrokenCryptoBBCase2.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/brokencrypto/BrokenCryptoBBCase2.java",
    },
    {
        "id": "CB-06",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenCryptoBBCase3.java (RC4 Basic)",
        "rel_path": "cryptoapi_bench/BrokenCryptoBBCase3.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/brokencrypto/BrokenCryptoBBCase3.java",
    },
    {
        "id": "CB-07",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenCryptoABICase1.java (DES Inter-Procedural Variable)",
        "rel_path": "cryptoapi_bench/BrokenCryptoABICase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/brokencrypto/BrokenCryptoABICase1.java",
    },
    {
        "id": "CB-08",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenHashBBCase1.java (SHA-1 Basic)",
        "rel_path": "cryptoapi_bench/BrokenHashBBCase1.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{CB_BASE}/brokenhash/BrokenHashBBCase1.java",
    },
    {
        "id": "CB-09",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenHashBBCase2.java (MD5 Basic)",
        "rel_path": "cryptoapi_bench/BrokenHashBBCase2.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{CB_BASE}/brokenhash/BrokenHashBBCase2.java",
    },
    {
        "id": "CB-10",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenCryptoCorrected.java (Safe Control — AES)",
        "rel_path": "cryptoapi_bench/BrokenCryptoCorrected.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/brokencrypto/BrokenCryptoCorrected.java",
    },
    {
        "id": "CB-11",
        "suite": "CryptoAPI-Bench",
        "name": "BrokenHashCorrected.java (Safe Control — SHA-256)",
        "rel_path": "cryptoapi_bench/BrokenHashCorrected.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{CB_BASE}/brokenhash/BrokenHashCorrected.java",
    },
    {
        "id": "CB-12",
        "suite": "CryptoAPI-Bench",
        "name": "EcbInSymmCryptoCorrected.java (Safe Control — AES-CBC)",
        "rel_path": "cryptoapi_bench/EcbInSymmCryptoCorrected.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{CB_BASE}/ecbcrypto/EcbInSymmCryptoCorrected.java",
    },
    # ── 2. MASC (7 official minimal_flaws files: 4 vulnerable/mutated, 3 classical safe controls) ──
    {
        "id": "MASC-01",
        "suite": "MASC",
        "name": "insecureBlowFish/BlowFish.java (Weak Blowfish Cipher)",
        "rel_path": "masc/Cipher_insecureBlowFish_BlowFish.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{MASC_BASE}/Cipher/insecureBlowFish/BlowFish.java",
    },
    {
        "id": "MASC-02",
        "suite": "MASC",
        "name": "messagedigest/baseCase/MessageDigestBase.java (MD5 Base)",
        "rel_path": "masc/messagedigest_baseCase_MessageDigestBase.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{MASC_BASE}/messagedigest/baseCase/MessageDigestBase.java",
    },
    {
        "id": "MASC-03",
        "suite": "MASC",
        "name": "aesGCMNoPaddingReplaceDES/CipherExample.java (String-Replace Mutation)",
        "rel_path": "masc/Cipher_aesGCMNoPaddingReplaceDES_CipherExample.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{MASC_BASE}/Cipher/aesGCMNoPaddingReplaceDES/CipherExample.java",
    },
    {
        "id": "MASC-04",
        "suite": "MASC",
        "name": "messagedigest/differentCase/MessageDigestComplex.java (Lowercase md5 Mutation)",
        "rel_path": "masc/messagedigest_differentCase_MessageDigestComplex.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{MASC_BASE}/messagedigest/differentCase/MessageDigestComplex.java",
    },
    {
        "id": "MASC-05",
        "suite": "MASC",
        "name": "aesGCMNoPadding/CipherExample.java (Safe Control — AES-GCM)",
        "rel_path": "masc/Cipher_aesGCMNoPadding_CipherExample.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{MASC_BASE}/Cipher/aesGCMNoPadding/CipherExample.java",
    },
    {
        "id": "MASC-06",
        "suite": "MASC",
        "name": "KeyToAlgoAES/CipherExample.java (Safe Control — AES KeyGen)",
        "rel_path": "masc/Cipher_KeyToAlgoAES_CipherExample.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{MASC_BASE}/Cipher/KeyToAlgoAES/CipherExample.java",
    },
    {
        "id": "MASC-07",
        "suite": "MASC",
        "name": "secureBlowFish/BlowFish.java (Classical MASC Safe Control — Blowfish-256)",
        "rel_path": "masc/Cipher_secureBlowFish_BlowFish.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{MASC_BASE}/Cipher/secureBlowFish/BlowFish.java",
    },
    # ── 3. OWASP Benchmark (14 official files: 7 vulnerable, 7 safe controls with comment noise) ──
    {
        "id": "OWASP-01",
        "suite": "OWASP",
        "name": "BenchmarkTest00005.java (CWE-327 DES/CBC True Positive)",
        "rel_path": "owasp/BenchmarkTest00005.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00005.java",
    },
    {
        "id": "OWASP-02",
        "suite": "OWASP",
        "name": "BenchmarkTest00019.java (CWE-327 DES KeyGen True Positive)",
        "rel_path": "owasp/BenchmarkTest00019.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00019.java",
    },
    {
        "id": "OWASP-03",
        "suite": "OWASP",
        "name": "BenchmarkTest00020.java (CWE-327 DES/CBC SunJCE True Positive)",
        "rel_path": "owasp/BenchmarkTest00020.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-327",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00020.java",
    },
    {
        "id": "OWASP-04",
        "suite": "OWASP",
        "name": "BenchmarkTest00046.java (CWE-328 MD5 True Positive)",
        "rel_path": "owasp/BenchmarkTest00046.java",
        "language": "java",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00046.java",
    },
    {
        "id": "OWASP-05",
        "suite": "OWASP",
        "name": "BenchmarkTest00054.py (CWE-328 Python hashlib.new('md5') True Positive)",
        "rel_path": "owasp/BenchmarkTest00054.py",
        "language": "python",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00054.py",
    },
    {
        "id": "OWASP-06",
        "suite": "OWASP",
        "name": "BenchmarkTest00057.py (CWE-328 Python hashlib.md5() True Positive)",
        "rel_path": "owasp/BenchmarkTest00057.py",
        "language": "python",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00057.py",
    },
    {
        "id": "OWASP-07",
        "suite": "OWASP",
        "name": "BenchmarkTest00058.py (CWE-328 Python hashlib.sha1() True Positive)",
        "rel_path": "owasp/BenchmarkTest00058.py",
        "language": "python",
        "expected_vulnerable": True,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00058.py",
    },
    {
        "id": "OWASP-08",
        "suite": "OWASP",
        "name": "BenchmarkTest00009.java (CWE-328 Safe Control — SHA-384)",
        "rel_path": "owasp/BenchmarkTest00009.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00009.java",
    },
    {
        "id": "OWASP-09",
        "suite": "OWASP",
        "name": "BenchmarkTest00022.java (CWE-328 Safe Control — SHA-256)",
        "rel_path": "owasp/BenchmarkTest00022.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00022.java",
    },
    {
        "id": "OWASP-10",
        "suite": "OWASP",
        "name": "BenchmarkTest00054.java (CWE-327 Safe AES-GCM + DES Comment Noise)",
        "rel_path": "owasp/BenchmarkTest00054.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00054.java",
    },
    {
        "id": "OWASP-11",
        "suite": "OWASP",
        "name": "BenchmarkTest00121.java (CWE-327 Safe AES-GCM + DES Comment Noise)",
        "rel_path": "owasp/BenchmarkTest00121.java",
        "language": "java",
        "expected_vulnerable": False,
        "cwe": "CWE-327",
        "url": f"{OWASP_JAVA_BASE}/BenchmarkTest00121.java",
    },
    {
        "id": "OWASP-12",
        "suite": "OWASP",
        "name": "BenchmarkTest00055.py (CWE-328 Safe Python hashlib.new('sha384'))",
        "rel_path": "owasp/BenchmarkTest00055.py",
        "language": "python",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00055.py",
    },
    {
        "id": "OWASP-13",
        "suite": "OWASP",
        "name": "BenchmarkTest00056.py (CWE-328 Safe Python hashlib.new('sha512'))",
        "rel_path": "owasp/BenchmarkTest00056.py",
        "language": "python",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00056.py",
    },
    {
        "id": "OWASP-14",
        "suite": "OWASP",
        "name": "BenchmarkTest00061.py (CWE-328 Safe Python hashlib.sha384())",
        "rel_path": "owasp/BenchmarkTest00061.py",
        "language": "python",
        "expected_vulnerable": False,
        "cwe": "CWE-328",
        "url": f"{OWASP_PY_BASE}/BenchmarkTest00061.py",
    },
]


def main() -> None:
    manifest_entries = []
    for item in CORPUS_SPECS:
        dest = BENCH_DIR / item["rel_path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(
            item["url"], headers={"User-Agent": "PQC-FYP-Evaluator"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_bytes = resp.read()
        dest.write_bytes(raw_bytes)
        sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
        entry = dict(item)
        entry["sha256"] = sha256_hex
        entry["bytes"] = len(raw_bytes)
        manifest_entries.append(entry)
        print(f"[OK] {item['id']:<8} -> {item['rel_path']} ({len(raw_bytes)} B)")

    manifest = {
        "title": "Official CryptoAPI-Bench, MASC & OWASP Benchmark Evaluation Corpus",
        "downloaded_at": datetime.now(timezone.utc).isoformat(),
        "total_files": len(manifest_entries),
        "suites": {
            "CryptoAPI-Bench": "https://github.com/CryptoGuardOSS/cryptoapi-bench",
            "MASC": "https://github.com/Secure-Platforms-Lab-W-M/MASC-Artifact",
            "OWASP-BenchmarkJava": "https://github.com/OWASP-Benchmark/BenchmarkJava",
            "OWASP-BenchmarkPython": "https://github.com/OWASP-Benchmark/BenchmarkPython",
        },
        "cases": manifest_entries,
    }
    manifest_path = BENCH_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\nSaved manifest with {len(manifest_entries)} official files to {manifest_path}")


if __name__ == "__main__":
    main()
