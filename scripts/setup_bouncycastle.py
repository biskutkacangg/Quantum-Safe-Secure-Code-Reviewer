"""
scripts/setup_bouncycastle.py
Downloads Bouncy Castle Provider (bcprov-jdk18on-1.80.jar) from Maven Central
into vendor/ for Java PQC (BCPQC / ML-KEM / ML-DSA) compilation & verification.
"""

from __future__ import annotations

import urllib.request
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
JAR_URL = "https://repo1.maven.org/maven2/org/bouncycastle/bcprov-jdk18on/1.80/bcprov-jdk18on-1.80.jar"
JAR_PATH = ROOT_DIR / "vendor" / "bcprov-jdk18on-1.80.jar"


def ensure_bouncycastle_jar() -> Path:
    JAR_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not JAR_PATH.exists() or JAR_PATH.stat().st_size < 1_000_000:
        print(f"Downloading {JAR_URL} -> {JAR_PATH} ...")
        req = urllib.request.Request(JAR_URL, headers={"User-Agent": "PQC-FYP-Setup"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            JAR_PATH.write_bytes(resp.read())
    if not zipfile.is_zipfile(JAR_PATH):
        raise RuntimeError(f"Downloaded file at {JAR_PATH} is not a valid JAR/ZIP archive")
    print(f"[OK] Bouncy Castle JAR ready: {JAR_PATH} ({JAR_PATH.stat().st_size} bytes)")
    return JAR_PATH


if __name__ == "__main__":
    ensure_bouncycastle_jar()
