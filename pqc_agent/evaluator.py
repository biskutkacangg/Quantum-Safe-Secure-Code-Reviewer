# ============================================================
# pqc_agent/evaluator.py
# Stage 3 Verification (Docker Sandbox, Error-Trace AI Repair,
# Dependency Validation, NIST PDP) & Stage 5 Empirical Benchmarks
# ============================================================
"""
Implements:
  1. Stage 3 Compiler Gate (Item 6): Delegates compilation to
     `pqc_agent.sandbox.run_sandbox_compile()` defaulting to `docker`
     sandbox (refuses silent host fallback; marks environment blockers).
  2. Stage 3 Error-Trace Self-Healing Loop (Item 2): Feeds real compiler
     error traces back to Stage 2 Gemini AI (`STAGE3_AI_REPAIR_PROMPT`)
     after deterministic syntax cleanup pre-steps (max 3 attempts), logging
     every attempt, error trace, and decision.
  3. Dependency & Runtime Import Validation (Item 4): Validates Python imports
     via `importlib.util.find_spec` + subprocess import check and Java
     Bouncy Castle JAR presence/class resolution.
  4. Stage 5 Benchmark & Deck Instrumentation (Items 3 & 10):
     - Checks for full OWASP (975) & CryptoAPI-Bench (181) datasets without
       conflating the 33-file in-repo regression subset.
     - Dynamically measures Precision, Recall, F1 (Py AST vs Java DFA),
       per-file latency (`ms`), hallucination rate (`%`), FPR, CSR, and PCR.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage

from pqc_agent.prompts import STAGE3_AI_REPAIR_PROMPT, SYSTEM_PROMPT
from pqc_agent.sandbox import (
    DEFAULT_BC_JAR,
    get_sandbox_mode,
    probe_docker_sandbox,
    run_sandbox_compile,
)
from pqc_agent.tools import (
    _extract_json_payload,
    _extract_llm_text,
    code_scanner_tool,
    pqc_patch_generator_tool,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
POLICY_CONFIG_PATH = ROOT_DIR / "pqc_config.yaml"
BENCHMARK_MANIFEST_PATH = ROOT_DIR / "benchmarks" / "manifest.json"
FULL_DATASETS_DIR = ROOT_DIR / "datasets"

NIST_APPROVED_TARGETS: dict[str, str] = {
    "ML-KEM-768": "FIPS 203",
    "ML-KEM-1024": "FIPS 203",
    "ML-KEM-512": "FIPS 203",
    "KYBER512": "FIPS 203",
    "KYBER-512": "FIPS 203",
    "PQCRYPTO.KEM.KYBER512": "FIPS 203",
    "X25519_ML-KEM-768": "FIPS 203 (Hybrid)",
    "ML-DSA-65": "FIPS 204",
    "ML-DSA-87": "FIPS 204",
    "ED25519_ML-DSA-65": "FIPS 204 (Hybrid)",
    "SLH-DSA": "FIPS 205",
    "AES-256-GCM": "NIST SP 800-38D",
    "SHA-3-256": "FIPS 202",
    "SHA3-256": "FIPS 202",
    "SHA-3-256 OR SHA-512": "FIPS 202 / FIPS 180-4",
    "SHA-512": "FIPS 180-4",
}

KNOWN_VALID_IMPORT_ROOTS: frozenset[str] = frozenset(
    {
        "pqcrypto",
        "oqs",
        "cryptography",
        "hashlib",
        "os",
        "secrets",
        "hmac",
        "typing",
        "java",
        "javax",
        "org.bouncycastle",
    }
)


def _load_pqc_policy_config() -> dict[str, Any]:
    """Load policy settings from pqc_config.yaml safely without hard failure."""
    defaults: dict[str, Any] = {
        "fail_on_severity": "CRITICAL",
        "max_allowed_findings": 0,
        "targets": {
            "key_encapsulation": "ML-KEM-768",
            "digital_signature": "ML-DSA-65",
            "symmetric_ciphers": "AES-256-GCM",
            "hash_functions": "SHA-3-256",
        },
        "hybrid_enabled": True,
    }
    if not POLICY_CONFIG_PATH.exists():
        return defaults

    try:
        import yaml  # type: ignore

        raw = yaml.safe_load(POLICY_CONFIG_PATH.read_text(encoding="utf-8")) or {}
        policy = raw.get("policy", {})
        targets = policy.get("targets", {})
        return {
            "fail_on_severity": policy.get("fail_on_severity", "CRITICAL"),
            "max_allowed_findings": policy.get("max_allowed_findings", 0),
            "targets": targets or defaults["targets"],
            "hybrid_enabled": bool(policy.get("hybrid_mode", {}).get("enabled", True)),
        }
    except Exception:
        return defaults


def validate_patch_dependencies(
    patch: dict[str, Any], language: str = "python"
) -> dict[str, Any]:
    """
    Item 4 Dependency & Runtime Import Verification:
      - Python: parses imports via `ast`, checks `find_spec`, and runs a quick
        runtime `import <pkg>` smoke check for installed third-party packages.
      - Java: checks Bouncy Castle JAR (`vendor/bcprov-jdk18on-1.80.jar`) and
        verifies `BouncyCastlePQCProvider` / `BouncyCastleProvider` inside it.
    """
    code = (patch.get("patched_code") or "").strip()
    lang = (language or "python").lower().strip()

    if lang == "python":
        imports_detected: list[str] = []
        installed_imports: list[str] = []
        missing_imports: list[str] = []
        runtime_verified = False

        try:
            tree = ast.parse(code)
            seen: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        if top not in seen:
                            seen.add(top)
                            imports_detected.append(alias.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    if top not in seen:
                        seen.add(top)
                        imports_detected.append(node.module)
        except SyntaxError:
            pass

        stdlib_names = getattr(sys, "stdlib_module_names", frozenset())
        all_present = True
        for mod in imports_detected:
            top = mod.split(".")[0]
            spec = importlib.util.find_spec(top)
            if spec is not None:
                installed_imports.append(mod)
                if top not in stdlib_names:
                    try:
                        proc = subprocess.run(
                            [sys.executable, "-c", f"import {mod}"],
                            capture_output=True,
                            text=True,
                            timeout=5,
                        )
                        if proc.returncode == 0:
                            runtime_verified = True
                        else:
                            all_present = False
                            missing_imports.append(f"{mod} (import error)")
                    except Exception:
                        all_present = False
                else:
                    runtime_verified = True
            else:
                all_present = False
                missing_imports.append(mod)

        return {
            "language": "python",
            "imports_detected": imports_detected,
            "installed_imports": installed_imports,
            "missing_imports": missing_imports,
            "runtime_import_verified": bool(imports_detected) and all_present and runtime_verified,
            "dependency_status": (
                "RUNTIME_READY"
                if (imports_detected and all_present)
                else f"MISSING_RUNTIME_PKG: {', '.join(missing_imports) or 'no_imports'}"
            ),
        }

    # Java dependency check (Bouncy Castle BCPQC / BC)
    bc_imports = re.findall(r"import\s+(org\.bouncycastle\.[A-Za-z0-9_.*]+)\s*;", code)
    jar_exists = DEFAULT_BC_JAR.exists()
    bc_classes_present = False
    if jar_exists:
        try:
            with zipfile.ZipFile(DEFAULT_BC_JAR) as zf:
                names = set(zf.namelist())
                bc_classes_present = (
                    "org/bouncycastle/pqc/jcajce/provider/BouncyCastlePQCProvider.class" in names
                    and "org/bouncycastle/jce/provider/BouncyCastleProvider.class" in names
                )
        except Exception:
            bc_classes_present = False

    return {
        "language": "java",
        "imports_detected": bc_imports or ["jdk.jca"],
        "bc_jar_present": jar_exists,
        "bc_classes_verified": bc_classes_present,
        "missing_imports": [] if (not bc_imports or bc_classes_present) else bc_imports,
        "runtime_import_verified": bc_jar_present_ok(bc_imports, jar_exists, bc_classes_present),
        "dependency_status": (
            "BCPQC_JAR_READY"
            if (jar_exists and bc_classes_present)
            else "MISSING_BCPQC_JAR (Run scripts/setup_bouncycastle.py)"
        ),
    }


def bc_jar_present_ok(bc_imports: list[str], jar_exists: bool, bc_classes_present: bool) -> bool:
    if not bc_imports:
        return True
    return jar_exists and bc_classes_present


def verify_patch_compilation(
    patch: dict[str, Any],
    language: str = "python",
    sandbox_mode: str | None = None,
) -> dict[str, Any]:
    """
    Stage 3 Compiler Gate: Compiles proposed PQC patch via `sandbox.run_sandbox_compile`.
    Defaults strictly to Docker container sandbox (`PQC_SANDBOX_MODE=docker`).
    """
    code = (patch.get("patched_code") or "").strip()
    res = run_sandbox_compile(
        code=code,
        language=language,
        sandbox_mode=sandbox_mode,
        bc_jar=DEFAULT_BC_JAR,
    )
    res["compile_attempts"] = 1
    return res


def verify_target_integration(
    patch: dict[str, Any],
    target_source_code: str,
    language: str = "python",
    sandbox_mode: str | None = None,
) -> dict[str, Any]:
    """
    In-context compilation check merging patch code into the target file,
    delegated to `run_sandbox_compile` (respecting default Docker sandbox mode).
    """
    patch_code = (patch.get("patched_code") or "").strip()
    if not patch_code:
        return {
            "compile_passed": False,
            "sandbox_blocked": False,
            "compile_method": "empty_check",
            "compile_message": "Empty patch.",
        }

    lang = (language or "python").lower().strip()
    if lang == "python":
        merged = target_source_code.rstrip() + "\n\n\n" + patch_code + "\n"
        return run_sandbox_compile(merged, language="python", sandbox_mode=sandbox_mode)

    target_no_pkg = re.sub(
        r"^\s*package\s+[A-Za-z0-9_.]+\s*;\s*$",
        "",
        target_source_code,
        flags=re.MULTILINE,
    )
    patch_imports: list[str] = []
    patch_body_lines: list[str] = []
    for ln in patch_code.splitlines():
        if re.match(r"^\s*import\s+[A-Za-z0-9_.*]+\s*;\s*$", ln):
            if ln.strip() not in target_no_pkg:
                patch_imports.append(ln.strip())
        else:
            patch_body_lines.append(
                re.sub(r"\bpublic\s+class\s+(PQC\w+)", r"class \1", ln)
            )
    merged_java = (
        "\n".join(patch_imports)
        + "\n"
        + target_no_pkg.rstrip()
        + "\n\n"
        + "\n".join(patch_body_lines)
        + "\n"
    )
    return run_sandbox_compile(
        merged_java, language="java", sandbox_mode=sandbox_mode, bc_jar=DEFAULT_BC_JAR
    )


def _sanitize_patch_for_retry(code: str, language: str, attempt: int) -> str:
    """Deterministic cleanup pre-step before or alongside AI error-trace repair."""
    cleaned = code.strip()
    cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*\n?", "", cleaned)
    cleaned = re.sub(r"\n?```\s*$", "", cleaned)
    cleaned = textwrap.dedent(cleaned).strip()

    if attempt >= 2 and (language or "").lower() == "java":
        fixed_lines: list[str] = []
        for ln in cleaned.splitlines():
            if ln.lstrip().startswith("#"):
                indent = ln[: len(ln) - len(ln.lstrip())]
                fixed_lines.append(indent + "//" + ln.lstrip()[1:])
            else:
                fixed_lines.append(ln)
        cleaned = "\n".join(fixed_lines)

    return cleaned


def ai_repair_patch_from_trace(
    patch: dict[str, Any],
    error_trace: str,
    language: str,
    attempt: int,
    max_attempts: int = 3,
    use_ai: bool = True,
) -> dict[str, Any]:
    """
    Item 2: Send full compiler error trace from Stage 3 back to Stage 2 Gemini AI
    to diagnose and repair the broken patch.
    """
    if not use_ai:
        return {
            "repaired": False,
            "actor": "deterministic_only",
            "diagnosis": "AI repair disabled (use_ai=False).",
            "repaired_code": patch.get("patched_code", ""),
        }

    try:
        load_dotenv(".env", override=False)
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=os.getenv("LLM_MODEL", "gemini-3.5-flash-lite"),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.1")),
            google_api_key=os.getenv("GOOGLE_API_KEY"),
        )
        prompt = STAGE3_AI_REPAIR_PROMPT.format(
            attempt=attempt,
            max_attempts=max_attempts,
            language=(language or "python").lower(),
            pqc_algorithm=patch.get("pqc_algorithm", "ML-KEM"),
            fips_standard=patch.get("fips_standard", "FIPS 203"),
            original_algorithm=patch.get("original_algorithm", "LEGACY"),
            error_trace=error_trace,
            broken_code=patch.get("patched_code", ""),
        )
        resp = llm.invoke(
            [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ]
        )
        raw_text = _extract_llm_text(resp.content)
        parsed = _extract_json_payload(raw_text)
        repaired_code = str(parsed.get("repaired_code", "")).strip()
        repaired_code = _sanitize_patch_for_retry(repaired_code, language, attempt)
        diagnosis = str(parsed.get("diagnosis", "AI diagnosed compiler failure")).strip()
        if not repaired_code:
            raise ValueError("AI repair returned empty repaired_code")
        return {
            "repaired": True,
            "actor": "stage2_gemini_ai",
            "diagnosis": diagnosis,
            "repaired_code": repaired_code,
        }
    except Exception as exc:
        return {
            "repaired": False,
            "actor": "ai_repair_failed",
            "diagnosis": f"Gemini AI repair error: {type(exc).__name__}: {str(exc)[:200]}",
            "repaired_code": patch.get("patched_code", ""),
        }


def repair_and_verify_patch(
    patch: dict[str, Any],
    language: str = "python",
    max_attempts: int = 3,
    sandbox_mode: str | None = None,
    use_ai_repair: bool = True,
) -> dict[str, Any]:
    """
    Stage 3 Flowchart Compiler Gate (max 3 attempts):
      1. Deterministic cleanup pre-step (`_sanitize_patch_for_retry`).
      2. Sandbox compilation (`verify_patch_compilation`) + dependency validation.
      3. If compilation fails (and is NOT a Docker sandbox environment blocker),
         feed the full compiler error trace to Stage 2 AI (`ai_repair_patch_from_trace`)
         and retry up to `max_attempts = 3`, logging every attempt & decision.
    """
    repair_history: list[dict[str, Any]] = []
    last_result: dict[str, Any] = {}

    for attempt in range(1, max_attempts + 1):
        # Pre-step deterministic cleanup
        cleaned = _sanitize_patch_for_retry(
            patch.get("patched_code") or "", language, attempt
        )
        patch["patched_code"] = cleaned

        comp = verify_patch_compilation(
            patch, language=language, sandbox_mode=sandbox_mode
        )
        dep = validate_patch_dependencies(patch, language=language)

        attempt_record: dict[str, Any] = {
            "attempt": attempt,
            "compile_passed": comp["compile_passed"],
            "sandbox_blocked": comp.get("sandbox_blocked", False),
            "compile_status": comp.get("compile_status", ""),
            "error_trace": "" if comp["compile_passed"] else comp.get("compile_message", ""),
            "dependency_status": dep.get("dependency_status", ""),
            "decision": (
                "PASSED"
                if comp["compile_passed"]
                else (
                    "HALTED_SANDBOX_BLOCKER"
                    if comp.get("sandbox_blocked")
                    else "FEED_ERROR_TO_STAGE2_AI"
                    if attempt < max_attempts
                    else "BLOCKED_COMPILE_FAIL"
                )
            ),
        }

        last_result = {
            **comp,
            "compile_attempts": attempt,
            "self_healed": attempt > 1 and comp["compile_passed"],
            "dependency_check": dep,
            "repair_history": repair_history,
        }

        if comp["compile_passed"] or comp.get("sandbox_blocked"):
            repair_history.append(attempt_record)
            last_result["repair_history"] = repair_history
            return last_result

        if attempt < max_attempts:
            ai_fix = ai_repair_patch_from_trace(
                patch=patch,
                error_trace=comp.get("compile_message", ""),
                language=language,
                attempt=attempt,
                max_attempts=max_attempts,
                use_ai=use_ai_repair,
            )
            attempt_record["ai_repair_actor"] = ai_fix["actor"]
            attempt_record["ai_diagnosis"] = ai_fix["diagnosis"]
            if ai_fix["repaired"]:
                patch["patched_code"] = ai_fix["repaired_code"]

        repair_history.append(attempt_record)

    last_result["repair_history"] = repair_history
    return last_result


def evaluate_nist_policy(
    patch: dict[str, Any],
    severity: str = "HIGH",
) -> dict[str, Any]:
    """
    Stage 3 NIST Policy Gate (PDP): Reads `pqc_config.yaml`, accepts both
    pqcrypto Kyber512 (Proposal p. 6) and liboqs/Bouncy Castle ML-KEM-768 / ML-DSA-65
    (Deck Slide 7), and emits MTU > 1,500 B advisories.
    """
    policy_cfg = _load_pqc_policy_config()
    algo = (patch.get("pqc_algorithm") or patch.get("target_pqc") or "").strip()
    algo_upper = algo.upper()
    code_lower = (patch.get("patched_code") or "").lower()

    configured_targets = {
        str(v).upper() for v in (policy_cfg.get("targets") or {}).values()
    }

    matched_std = None
    for target, fips in NIST_APPROVED_TARGETS.items():
        if target.upper() in algo_upper or algo_upper in target.upper():
            matched_std = fips
            break
    if matched_std is None and "pqcrypto.kem.kyber512" in code_lower:
        matched_std = "FIPS 203"

    compliant = matched_std is not None or algo_upper in configured_targets
    mtu_warning = False
    mtu_note = "Standard packet footprint (< 1,500 B MTU)."
    if "ML-KEM" in algo_upper or "KYBER" in algo_upper:
        mtu_warning = True
        mtu_note = (
            "MTU Advisory (> 1,500 B): ML-KEM/Kyber public keys & ciphertexts "
            "(~800–1,184 B PK + ~768–1,088 B CT) exceed classical ECC and risk UDP/TLS MTU bloat."
        )
    elif "ML-DSA" in algo_upper or "SLH-DSA" in algo_upper:
        mtu_warning = True
        mtu_note = (
            "MTU Advisory (> 1,500 B): ML-DSA-65 signatures (~3,309 B) exceed "
            "1,500 B Ethernet MTU — plan TLS/HTTP header buffer sizing."
        )

    return {
        "nist_compliant": compliant,
        "fips_standard": matched_std or patch.get("fips_standard") or "UNVERIFIED",
        "policy_status": "PASS" if compliant else "BLOCKED_POLICY_FAIL",
        "policy_threshold": policy_cfg.get("fail_on_severity", "CRITICAL"),
        "mtu_warning": mtu_warning,
        "mtu_note": mtu_note,
        "severity_evaluated": severity,
    }


def _load_owasp_full_cases(owasp_dir: Path) -> list[dict[str, Any]]:
    """Load full OWASP Benchmark cases from expectedresults-*.csv (Java/Python)."""
    csv_files = sorted(owasp_dir.glob("expectedresults*.csv"))
    if not csv_files:
        return []
    # Index source files once to avoid O(N) recursive directory walks per CSV row
    source_index: dict[str, Path] = {}
    for ext in ("*.java", "*.py"):
        for src in owasp_dir.rglob(ext):
            source_index.setdefault(src.stem, src)

    cases: list[dict[str, Any]] = []
    with csv_files[0].open("r", encoding="utf-8", errors="replace") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if not row or row[0].startswith("#") or len(row) < 4:
                continue
            test_name, category, vuln_str, cwe = row[0].strip(), row[1].strip(), row[2].strip().lower(), row[3].strip()
            if category not in ("crypto", "hash", "weakrand"):
                continue
            p = source_index.get(test_name)
            if p is None:
                continue
            cases.append(
                {
                    "id": test_name,
                    "suite": "OWASP-Full",
                    "name": p.name,
                    "path": p,
                    "language": "python" if p.suffix == ".py" else "java",
                    "expected_vulnerable": vuln_str == "true",
                    "cwe": f"CWE-{cwe}",
                }
            )
    return cases


def _load_cryptoapi_full_cases(cryptoapi_dir: Path) -> list[dict[str, Any]]:
    """Load full CryptoAPI-Bench Java cases (vulnerable vs *Corrected.java)."""
    java_files = sorted(cryptoapi_dir.rglob("*.java"))
    cases: list[dict[str, Any]] = []
    for jf in java_files:
        if "test" in jf.parts:
            continue
        is_safe = "corrected" in jf.stem.lower()
        cases.append(
            {
                "id": jf.stem,
                "suite": "CryptoAPI-Bench-Full",
                "name": jf.name,
                "path": jf,
                "language": "java",
                "expected_vulnerable": not is_safe,
                "cwe": "CWE-327",
            }
        )
    return cases


def load_full_benchmark_datasets(
    datasets_dir: Path | None = None,
) -> dict[str, Any]:
    """
    Item 10: Discover and load the full Proposal benchmark sets
    (OWASP 975 cases & CryptoAPI-Bench 181 cases).
    NEVER silently substitutes the 33-file in-repo regression subset!
    """
    base = datasets_dir or FULL_DATASETS_DIR
    owasp_dir = base / "owasp_benchmark"
    cb_dir = base / "cryptoapi_bench"

    owasp_cases = _load_owasp_full_cases(owasp_dir) if owasp_dir.exists() else []
    cb_cases = _load_cryptoapi_full_cases(cb_dir) if cb_dir.exists() else []

    missing_items: list[str] = []
    if len(owasp_cases) < 975:
        missing_items.append(
            f"OWASP Full Dataset: found {len(owasp_cases)}/975 crypto/benchmark cases "
            f"(expected under {owasp_dir} with expectedresults-*.csv)"
        )
    if len(cb_cases) < 181:
        missing_items.append(
            f"CryptoAPI-Bench Full Dataset: found {len(cb_cases)}/181 Java cases "
            f"(expected under {cb_dir})"
        )

    full_ready = (len(owasp_cases) >= 975) and (len(cb_cases) >= 181)
    return {
        "full_dataset_available": full_ready,
        "status": "AVAILABLE" if full_ready else "BLOCKED_MISSING_FULL_DATASET",
        "owasp_found": len(owasp_cases),
        "owasp_expected": 975,
        "cryptoapi_found": len(cb_cases),
        "cryptoapi_expected": 181,
        "missing_details": missing_items,
        "cases": owasp_cases + cb_cases,
    }


def _evaluate_hallucination_on_case(
    source_code: str,
    findings: list[dict[str, Any]],
    patches: list[dict[str, Any]],
) -> tuple[int, int]:
    """
    Measure concrete hallucinations without hardcoding:
      - Scanner finding is hallucinated if line_number is out of bounds or
        code_snippet does not appear on that line.
      - Patch is hallucinated if patched_code is empty, fails syntax parse (Python),
        uses unapproved FIPS standard, or contains unrecognized crypto import roots.
    Returns (hallucinated_items, total_checked_items).
    """
    lines = source_code.splitlines()
    hallucinated = 0
    checked = 0

    for f in findings:
        checked += 1
        ln = int(f.get("line_number", 0) or 0)
        snip = (f.get("code_snippet") or "").strip()
        if ln < 1 or ln > len(lines):
            hallucinated += 1
            continue
        actual_line = lines[ln - 1].strip()
        if snip and snip not in actual_line and actual_line not in snip:
            hallucinated += 1

    for p in patches:
        checked += 1
        code = (p.get("patched_code") or "").strip()
        fips = (p.get("fips_standard") or "").upper()
        if not code or fips not in {"FIPS 203", "FIPS 204", "FIPS 205", "NIST SP 800-38D", "FIPS 202"}:
            hallucinated += 1
            continue
        # Check Python AST parse or Java Bouncy Castle / JCA sanity
        if "class " not in code:
            try:
                tree = ast.parse(code)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for al in node.names:
                            if al.name.split(".")[0] not in KNOWN_VALID_IMPORT_ROOTS:
                                hallucinated += 1
                                break
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        if node.module.split(".")[0] not in KNOWN_VALID_IMPORT_ROOTS:
                            hallucinated += 1
                            break
            except SyntaxError:
                hallucinated += 1

    return hallucinated, checked


def _compute_lang_prf(stats: dict[str, int]) -> dict[str, Any]:
    tp, tn, fp, fn = stats["tp"], stats["tn"], stats["fp"], stats["fn"]
    prec = round((tp / (tp + fp)) * 100.0, 2) if (tp + fp) else 0.0
    rec = round((tp / (tp + fn)) * 100.0, 2) if (tp + fn) else 0.0
    f1 = round((2.0 * prec * rec) / (prec + rec), 2) if (prec + rec) else 0.0
    fpr = round((fp / (fp + tn)) * 100.0, 2) if (fp + tn) else 0.0
    return {
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "precision_percent": prec,
        "recall_percent": rec,
        "f1_score_percent": f1,
        "fpr_percent": fpr,
    }


def _compute_latency_stats(samples_ms: list[float], target_lt_ms: float) -> dict[str, Any]:
    if not samples_ms:
        return {"count": 0, "avg_ms": 0.0, "p95_ms": 0.0, "max_ms": 0.0, "target_lt_ms": target_lt_ms, "passed": False}
    ordered = sorted(samples_ms)
    p95_idx = min(len(ordered) - 1, int(0.95 * len(ordered)))
    avg_v = round(sum(ordered) / len(ordered), 2)
    return {
        "count": len(ordered),
        "avg_ms": avg_v,
        "p95_ms": round(ordered[p95_idx], 2),
        "max_ms": round(ordered[-1], 2),
        "target_lt_ms": target_lt_ms,
        "passed": avg_v < target_lt_ms,
    }


def _verify_ground_truth_samples(sandbox_mode: str | None = None) -> dict[str, Any]:
    """Run live scanner + sandbox compiler + NIST PDP on repo sample_files/."""
    py_path = ROOT_DIR / "sample_files" / "vulnerable_python.py"
    java_path = ROOT_DIR / "sample_files" / "VulnerableJava.java"

    summary: dict[str, Any] = {
        "python_findings": 0,
        "java_findings": 0,
        "total_findings": 0,
        "patches_verified": 0,
        "compiled_patches": 0,
        "sandbox_blocked_patches": 0,
        "nist_compliant_patches": 0,
        "sandbox_mode": get_sandbox_mode(sandbox_mode),
    }

    for lang, fname, path in [
        ("python", "vulnerable_python.py", py_path),
        ("java", "VulnerableJava.java", java_path),
    ]:
        if not path.exists():
            continue
        code = path.read_text(encoding="utf-8")
        raw_f = code_scanner_tool.invoke(
            {"source_code": code, "file_name": fname, "language": lang}
        )
        findings = json.loads(raw_f)
        if lang == "python":
            summary["python_findings"] = len(findings)
        else:
            summary["java_findings"] = len(findings)
        summary["total_findings"] += len(findings)

        raw_p = pqc_patch_generator_tool.invoke(
            {"findings_json": raw_f, "source_code": code, "language": lang, "use_llm": False}
        )
        patches = json.loads(raw_p)
        cache: dict[str, dict[str, Any]] = {}
        for p in patches:
            summary["patches_verified"] += 1
            ckey = f"{lang}:{p.get('patched_code','')}"
            if ckey not in cache:
                cache[ckey] = repair_and_verify_patch(
                    p, language=lang, max_attempts=3, sandbox_mode=sandbox_mode, use_ai_repair=False
                )
            comp = cache[ckey]
            pol = evaluate_nist_policy(p)
            if comp["compile_passed"]:
                summary["compiled_patches"] += 1
            if comp.get("sandbox_blocked"):
                summary["sandbox_blocked_patches"] += 1
            if pol["nist_compliant"]:
                summary["nist_compliant_patches"] += 1

    return summary


def run_evaluation_suite(
    sessions: dict[str, dict[str, Any]] | None = None,
    sandbox_mode: str | None = None,
    use_llm: bool = False,
) -> dict[str, Any]:
    """
    Stage 5 Empirical Evaluation & Deck Instrumentation:
      - Checks full OWASP (975) & CryptoAPI-Bench (181) availability first
        (never pretending the 33-file subset is the full set).
      - Runs scanner + patcher + sandbox compiler + dependency validator across
        either the full corpus (if present) or the segregated 33-file local
        regression subset, dynamically computing:
          FPR, CSR, PCR, Python AST vs Java DFA Precision/Recall/F1,
          per-file latencies (`ms`), and hallucination rate (`%`).
    """
    t_start = time.perf_counter()
    active_sandbox_mode = get_sandbox_mode(sandbox_mode)
    docker_probe = probe_docker_sandbox()

    full_ds = load_full_benchmark_datasets()
    using_full_corpus = full_ds["full_dataset_available"]

    if using_full_corpus:
        eval_cases = full_ds["cases"]
        corpus_scope = "FULL_PROPOSAL_BENCHMARK (OWASP 975 + CryptoAPI-Bench 181)"
    else:
        if not BENCHMARK_MANIFEST_PATH.exists():
            raise FileNotFoundError(
                f"Neither full datasets nor local regression manifest found at {BENCHMARK_MANIFEST_PATH}."
            )
        manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))
        eval_cases = manifest.get("cases", [])
        corpus_scope = "LOCAL_REGRESSION_SUBSET_33 (FULL_1156_DATASET_MISSING)"

    benign_results: list[dict[str, Any]] = []
    vuln_results: list[dict[str, Any]] = []

    true_positives = 0
    false_negatives = 0
    true_negatives = 0
    false_positives = 0

    total_patches = 0
    compiled_patches = 0
    sandbox_blocked_patches = 0
    nist_compliant_patches = 0

    hallucinated_total = 0
    hallucination_checked_total = 0

    py_stats = {"tp": 0, "tn": 0, "fp": 0, "fn": 0}
    java_stats = {"tp": 0, "tn": 0, "fp": 0, "fn": 0}
    py_latencies_ms: list[float] = []
    java_latencies_ms: list[float] = []
    suite_stats: dict[str, dict[str, int]] = {}

    standalone_cache: dict[str, dict[str, Any]] = {}

    for case in eval_cases:
        suite = case["suite"]
        suite_stats.setdefault(
            suite,
            {"files": 0, "tp": 0, "tn": 0, "fp": 0, "fn": 0, "patches": 0, "compiled": 0, "nist": 0},
        )
        suite_stats[suite]["files"] += 1

        if "path" in case:
            file_path = Path(case["path"])
            raw_bytes = file_path.read_bytes()
            sha_verified = True
            file_name = file_path.name
        else:
            file_path = ROOT_DIR / "benchmarks" / case["rel_path"]
            raw_bytes = file_path.read_bytes()
            sha_verified = hashlib.sha256(raw_bytes).hexdigest() == case.get("sha256")
            file_name = Path(case["rel_path"]).name

        source_code = raw_bytes.decode("utf-8", errors="replace")
        lang = case["language"]

        t_scan0 = time.perf_counter()
        raw_f = code_scanner_tool.invoke(
            {"source_code": source_code, "file_name": file_name, "language": lang}
        )
        scan_ms = (time.perf_counter() - t_scan0) * 1000.0
        findings = json.loads(raw_f)

        if lang == "python":
            py_latencies_ms.append(scan_ms)
        else:
            java_latencies_ms.append(scan_ms)

        detected = len(findings) > 0
        lang_bucket = py_stats if lang == "python" else java_stats

        if not case["expected_vulnerable"]:
            if detected:
                false_positives += 1
                suite_stats[suite]["fp"] += 1
                lang_bucket["fp"] += 1
            else:
                true_negatives += 1
                suite_stats[suite]["tn"] += 1
                lang_bucket["tn"] += 1

            h_bad, h_cnt = _evaluate_hallucination_on_case(source_code, findings, [])
            hallucinated_total += h_bad
            hallucination_checked_total += h_cnt

            benign_results.append(
                {
                    "scenario_id": case["id"],
                    "benchmark": f"{suite} ({case.get('cwe', 'CWE-327')})",
                    "name": case["name"],
                    "language": lang,
                    "latency_ms": round(scan_ms, 2),
                    "findings_count": len(findings),
                    "flagged_algorithms": sorted({f["algorithm_detected"] for f in findings}),
                    "sha256_verified": sha_verified,
                    "false_positive": detected,
                    "status": "FAIL (FP)" if detected else "PASS (0 FP)",
                }
            )
        else:
            if detected:
                true_positives += 1
                suite_stats[suite]["tp"] += 1
                lang_bucket["tp"] += 1
            else:
                false_negatives += 1
                suite_stats[suite]["fn"] += 1
                lang_bucket["fn"] += 1

            raw_p = pqc_patch_generator_tool.invoke(
                {
                    "findings_json": raw_f,
                    "source_code": source_code,
                    "language": lang,
                    "use_llm": use_llm,
                }
            )
            patches = json.loads(raw_p)

            h_bad, h_cnt = _evaluate_hallucination_on_case(source_code, findings, patches)
            hallucinated_total += h_bad
            hallucination_checked_total += h_cnt

            sc_compiled = 0
            sc_blocked = 0
            sc_nist = 0
            compile_notes: set[str] = set()
            fips_stds: set[str] = set()

            for p in patches:
                total_patches += 1
                suite_stats[suite]["patches"] += 1

                ckey = f"{lang}:{(p.get('patched_code') or '')}:{active_sandbox_mode}"
                if ckey not in standalone_cache:
                    standalone_cache[ckey] = repair_and_verify_patch(
                        dict(p),
                        language=lang,
                        max_attempts=3,
                        sandbox_mode=active_sandbox_mode,
                        use_ai_repair=use_llm,
                    )
                comp = standalone_cache[ckey]
                pol = evaluate_nist_policy(p)
                fips_stds.add(pol["fips_standard"])
                compile_notes.add(comp["compile_method"])

                if comp["compile_passed"]:
                    compiled_patches += 1
                    sc_compiled += 1
                    suite_stats[suite]["compiled"] += 1
                elif comp.get("sandbox_blocked"):
                    sandbox_blocked_patches += 1
                    sc_blocked += 1

                if pol["nist_compliant"]:
                    nist_compliant_patches += 1
                    sc_nist += 1
                    suite_stats[suite]["nist"] += 1

            if not detected:
                row_status = "MISS (FN)"
                compile_summary = "0 findings (evaded static scan)"
            elif sc_blocked > 0:
                row_status = "BLOCKED (SANDBOX)"
                compile_summary = "; ".join(sorted(compile_notes))
            elif sc_compiled == len(patches) and sc_nist == len(patches):
                row_status = "PASS"
                compile_summary = ", ".join(sorted(compile_notes))
            else:
                row_status = "PARTIAL (COMPILE)"
                compile_summary = "; ".join(sorted(compile_notes))

            vuln_results.append(
                {
                    "scenario_id": case["id"],
                    "benchmark": f"{suite} ({case.get('cwe', 'CWE-327')})",
                    "name": case["name"],
                    "language": lang,
                    "latency_ms": round(scan_ms, 2),
                    "findings_count": len(findings),
                    "patches_count": len(patches),
                    "compiled_count": sc_compiled,
                    "sandbox_blocked_count": sc_blocked,
                    "nist_compliant_count": sc_nist,
                    "compile_method": compile_summary,
                    "fips_standards": ", ".join(sorted(fips_stds)) or "N/A",
                    "sha256_verified": sha_verified,
                    "status": row_status,
                }
            )

    ground_truth = _verify_ground_truth_samples(sandbox_mode=active_sandbox_mode)

    total_benign = false_positives + true_negatives
    fpr = round((false_positives / total_benign) * 100.0, 2) if total_benign else 0.0
    csr = round((compiled_patches / total_patches) * 100.0, 2) if total_patches else 0.0
    pcr = round((nist_compliant_patches / total_patches) * 100.0, 2) if total_patches else 0.0

    precision = (
        round((true_positives / (true_positives + false_positives)) * 100.0, 2)
        if (true_positives + false_positives)
        else 0.0
    )
    recall = (
        round((true_positives / (true_positives + false_negatives)) * 100.0, 2)
        if (true_positives + false_negatives)
        else 0.0
    )
    f1_score = (
        round((2.0 * precision * recall) / (precision + recall), 2)
        if (precision + recall)
        else 0.0
    )
    hallucination_rate = (
        round((hallucinated_total / hallucination_checked_total) * 100.0, 2)
        if hallucination_checked_total
        else 0.0
    )

    py_metrics = _compute_lang_prf(py_stats)
    java_metrics = _compute_lang_prf(java_stats)
    py_lat = _compute_latency_stats(py_latencies_ms, target_lt_ms=45.0)
    java_lat = _compute_latency_stats(java_latencies_ms, target_lt_ms=20.0)

    duration_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

    session_list = list((sessions or {}).values())
    live_patches = sum(len(s.get("patches", [])) for s in session_list)
    live_compiled = sum(
        1 for s in session_list for p in s.get("patches", []) if p.get("compile_passed", False)
    )
    live_nist = sum(
        1 for s in session_list for p in s.get("patches", []) if p.get("nist_compliant", False)
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "report_title": "Post-Quantum Cryptography Secure Code Reviewer — Empirical Evaluation Report",
        "execution_mode": corpus_scope,
        "comparable_to_full_masood_baseline": using_full_corpus,
        "disclaimer": (
            "Full Proposal datasets (975 OWASP & 181 CryptoAPI-Bench) verified."
            if using_full_corpus
            else "Running on 33-file local regression subset ONLY because full OWASP (975) and CryptoAPI-Bench (181) datasets are not present in repo. Do NOT conflate these numbers with the full 1,156-case set."
        ),
        "full_dataset_status": {
            "status": full_ds["status"],
            "full_dataset_available": full_ds["full_dataset_available"],
            "owasp_found": full_ds["owasp_found"],
            "owasp_expected": full_ds["owasp_expected"],
            "cryptoapi_found": full_ds["cryptoapi_found"],
            "cryptoapi_expected": full_ds["cryptoapi_expected"],
            "missing_details": full_ds["missing_details"],
        },
        "sandbox_status": {
            "configured_mode": active_sandbox_mode,
            "docker_available": docker_probe["available"],
            "docker_blocker": docker_probe["blocker"],
            "docker_detail": docker_probe["detail"],
            "blocked_patches": sandbox_blocked_patches,
        },
        "corpus_total_files": len(eval_cases),
        "duration_ms": duration_ms,
        "metrics": {
            "fpr_percent": fpr,
            "fpr_target": "< 10.0%",
            "fpr_passed": fpr < 10.0,
            "false_positives": false_positives,
            "total_benign_scenarios": total_benign,
            "csr_percent": csr,
            "csr_target": ">= 70.0%",
            "csr_passed": csr >= 70.0,
            "compiled_patches": compiled_patches,
            "sandbox_blocked_patches": sandbox_blocked_patches,
            "total_patches": total_patches,
            "pcr_percent": pcr,
            "pcr_target": "100.0%",
            "pcr_passed": pcr >= 100.0,
            "nist_compliant_patches": nist_compliant_patches,
            "precision_percent": precision,
            "recall_percent": recall,
            "f1_score_percent": f1_score,
            "hallucination_rate_percent": hallucination_rate,
            "hallucinated_items": hallucinated_total,
            "hallucination_checked_items": hallucination_checked_total,
        },
        "deck_benchmark_comparison": {
            "python_ast": {
                **py_metrics,
                "latency": py_lat,
                "deck_claim_f1_percent": 96.8,
                "gap_vs_deck_f1": round(py_metrics["f1_score_percent"] - 96.8, 2),
                "deck_claim_latency_lt_ms": 45.0,
            },
            "java_dfa": {
                **java_metrics,
                "latency": java_lat,
                "deck_claim_f1_percent": 88.4,
                "gap_vs_deck_f1": round(java_metrics["f1_score_percent"] - 88.4, 2),
                "deck_claim_latency_lt_ms": 20.0,
            },
            "hallucination": {
                "measured_percent": hallucination_rate,
                "deck_claim_percent": 0.0,
                "gap_vs_deck": round(hallucination_rate - 0.0, 2),
            },
        },
        "confusion_matrix": {
            "tp": true_positives,
            "tn": true_negatives,
            "fp": false_positives,
            "fn": false_negatives,
        },
        "suite_breakdown": suite_stats,
        "ground_truth_summary": ground_truth,
        "live_session_summary": {
            "active_sessions": len(session_list),
            "live_patches_evaluated": live_patches,
            "live_compiled_patches": live_compiled,
            "live_nist_compliant_patches": live_nist,
        },
        "benign_scenarios": benign_results,
        "vulnerable_scenarios": vuln_results,
    }


def format_evaluation_txt(report: dict[str, Any]) -> str:
    """Render Stage 5 Evaluation Report dictionary as a structured plain-text audit artifact."""
    m = report.get("metrics", {})
    cm = report.get("confusion_matrix", {})
    fd = report.get("full_dataset_status", {})
    sbx = report.get("sandbox_status", {})
    deck = report.get("deck_benchmark_comparison", {})
    lines = [
        "=" * 86,
        report.get("report_title", "PQC Evaluation Report"),
        f"Generated At       : {report.get('generated_at', '')}",
        f"Execution Scope    : {report.get('execution_mode', '')}",
        f"Comparable to Full : {report.get('comparable_to_full_masood_baseline', False)}",
        f"Full Dataset Check : {fd.get('status')} (OWASP {fd.get('owasp_found')}/{fd.get('owasp_expected')}, CryptoAPI-Bench {fd.get('cryptoapi_found')}/{fd.get('cryptoapi_expected')})",
        f"Sandbox Mode       : {sbx.get('configured_mode')} | Docker Available: {sbx.get('docker_available')} | Blocker: {sbx.get('docker_blocker')}",
        f"Wall-Clock Time    : {report.get('duration_ms', 0)} ms",
        "=" * 86,
        f"DISCLAIMER: {report.get('disclaimer', '')}",
        "",
        "1. PRIMARY METRICS",
        f"   - False Positive Rate (FPR)      : {m.get('fpr_percent')}% ({m.get('false_positives')}/{m.get('total_benign_scenarios')}) [Target {m.get('fpr_target')}]",
        f"   - Compilation Success Rate (CSR) : {m.get('csr_percent')}% ({m.get('compiled_patches')}/{m.get('total_patches')}, Blocked: {m.get('sandbox_blocked_patches')}) [Target {m.get('csr_target')}]",
        f"   - NIST PQC Compliance Rate (PCR) : {m.get('pcr_percent')}% ({m.get('nist_compliant_patches')}/{m.get('total_patches')}) [Target {m.get('pcr_target')}]",
        f"   - Hallucination Rate             : {m.get('hallucination_rate_percent')}% ({m.get('hallucinated_items')}/{m.get('hallucination_checked_items')} items)",
        "",
        "2. CONFUSION MATRIX & DECK ENGINE BREAKDOWN",
        f"   - Overall TP={cm.get('tp', 0)} TN={cm.get('tn', 0)} FP={cm.get('fp', 0)} FN={cm.get('fn', 0)} | Precision={m.get('precision_percent')}% Recall={m.get('recall_percent')}% F1={m.get('f1_score_percent')}%",
        f"   - Python AST : F1={deck.get('python_ast', {}).get('f1_score_percent')}% (Deck claim: 96.8%, Gap: {deck.get('python_ast', {}).get('gap_vs_deck_f1')}%) | Latency avg={deck.get('python_ast', {}).get('latency', {}).get('avg_ms')} ms (<45ms target)",
        f"   - Java DFA   : F1={deck.get('java_dfa', {}).get('f1_score_percent')}% (Deck claim: 88.4%, Gap: {deck.get('java_dfa', {}).get('gap_vs_deck_f1')}%) | Latency avg={deck.get('java_dfa', {}).get('latency', {}).get('avg_ms')} ms (<20ms target)",
        "=" * 86,
    ]
    return "\n".join(lines) + "\n"
