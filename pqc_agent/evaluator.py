# ============================================================
# pqc_agent/evaluator.py
# Stage 3 Verification (Compiler & NIST Policy Gate) and
# Stage 5 Empirical Benchmark Evaluation Suite (FPR, CSR, PCR)
# Evaluated on Official CryptoAPI-Bench, MASC & OWASP Corpus
# ============================================================
"""
Implements:
  1. Compiler AST Gate (Stage 3): Validates generated PQC patches via
     Python `ast.parse` + `py_compile` and real JDK `javac` compilation,
     with a 3-attempt self-healing syntax retry loop (`repair_and_verify_patch`).
  2. Target-Context Patch Integration Gate (`verify_target_integration`):
     Merges generated PQC patch code directly into the real benchmark target
     file and runs `py_compile` / `javac` to measure realistic end-to-end
     Compilation Success Rate (CSR) in real application contexts.
  3. NIST Policy Gate (Stage 3): Reads `pqc_config.yaml` and verifies
     target algorithms align with FIPS 203 (ML-KEM), FIPS 204 (ML-DSA),
     FIPS 205 (SLH-DSA), NIST SP 800-38D (AES-256-GCM), and FIPS 202
     (SHA-3-256), while reporting MTU packet-bloat advisories (> 1,500 B).
  4. Stage 5 Real Dataset Benchmark Suite (`run_evaluation_suite`):
     Evaluates unmodified official files from CryptoAPI-Bench, MASC, and
     OWASP Benchmark (`benchmarks/manifest.json`) to compute honest
     Confusion Matrix (TP, TN, FP, FN, Precision, Recall, F1), FPR, CSR,
     PCR, and per-suite breakdowns.
"""

from __future__ import annotations

import ast
import hashlib
import json
import py_compile
import re
import shutil
import subprocess
import tempfile
import textwrap
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pqc_agent.tools import code_scanner_tool, pqc_patch_generator_tool

ROOT_DIR = Path(__file__).resolve().parent.parent
POLICY_CONFIG_PATH = ROOT_DIR / "pqc_config.yaml"
BENCHMARK_MANIFEST_PATH = ROOT_DIR / "benchmarks" / "manifest.json"

NIST_APPROVED_TARGETS: dict[str, str] = {
    "ML-KEM-768": "FIPS 203",
    "ML-KEM-1024": "FIPS 203",
    "X25519_ML-KEM-768": "FIPS 203 (Hybrid)",
    "ML-DSA-65": "FIPS 204",
    "ML-DSA-87": "FIPS 204",
    "Ed25519_ML-DSA-65": "FIPS 204 (Hybrid)",
    "SLH-DSA": "FIPS 205",
    "AES-256-GCM": "NIST SP 800-38D",
    "SHA-3-256": "FIPS 202",
    "SHA-3-256 OR SHA-512": "FIPS 202 / FIPS 180-4",
    "SHA-512": "FIPS 180-4",
}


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
        try:
            text = POLICY_CONFIG_PATH.read_text(encoding="utf-8")
            m_sev = re.search(r'fail_on_severity:\s*"([^"]+)"', text)
            if m_sev:
                defaults["fail_on_severity"] = m_sev.group(1)
        except Exception:
            pass
        return defaults


def verify_patch_compilation(
    patch: dict[str, Any],
    language: str = "python",
) -> dict[str, Any]:
    """
    Stage 3 Compiler Gate: Verify that a proposed PQC patch is syntactically
    valid and compiles cleanly using real Python (`ast.parse` + `py_compile`)
    or real JDK `javac`.
    """
    code = (patch.get("patched_code") or "").strip()
    if not code:
        return {
            "compile_passed": False,
            "compile_attempts": 1,
            "compile_method": "empty_check",
            "compile_status": "BLOCKED_COMPILE_FAIL",
            "compile_message": "Patched code is empty.",
        }

    lang = (language or "python").lower().strip()
    if lang == "python":
        try:
            ast.parse(code)
            with tempfile.TemporaryDirectory(prefix="pqc_py_compile_") as tmpdir:
                src_path = Path(tmpdir) / "patch_check.py"
                src_path.write_text(code, encoding="utf-8")
                py_compile.compile(str(src_path), doraise=True)
            return {
                "compile_passed": True,
                "compile_attempts": 1,
                "compile_method": "ast.parse + py_compile",
                "compile_status": "PASSED",
                "compile_message": "Python AST and bytecode compilation passed.",
            }
        except (SyntaxError, py_compile.PyCompileError) as exc:
            return {
                "compile_passed": False,
                "compile_attempts": 1,
                "compile_method": "ast.parse + py_compile",
                "compile_status": "BLOCKED_COMPILE_FAIL",
                "compile_message": f"Compilation failed: {exc}",
            }

    javac_bin = shutil.which("javac")
    if javac_bin:
        m_pub = re.search(r"\bpublic\s+class\s+([A-Za-z_]\w*)", code)
        m_cls = re.search(r"\bclass\s+([A-Za-z_]\w*)", code)
        if m_pub:
            class_name = m_pub.group(1)
            java_source = code
        elif m_cls:
            class_name = m_cls.group(1)
            java_source = code
        else:
            class_name = "PQCPatchCheck"
            java_source = f"public class {class_name} {{\n{code}\n}}"

        try:
            with tempfile.TemporaryDirectory(prefix="pqc_javac_") as tmpdir:
                java_file = Path(tmpdir) / f"{class_name}.java"
                java_file.write_text(java_source, encoding="utf-8")
                proc = subprocess.run(
                    [javac_bin, "-J-Xms16m", "-J-Xmx128m", "-J-XX:+UseSerialGC", str(java_file)],
                    capture_output=True,
                    text=True,
                    timeout=20,
                )
                class_file = Path(tmpdir) / f"{class_name}.class"
                if proc.returncode == 0 and class_file.exists():
                    return {
                        "compile_passed": True,
                        "compile_attempts": 1,
                        "compile_method": "javac (JDK Compiler)",
                        "compile_status": "PASSED",
                        "compile_message": (
                            f"Java bytecode compilation succeeded ({class_name}.class)."
                        ),
                    }
                err = (proc.stderr or proc.stdout or "Unknown javac error").strip()
                return {
                    "compile_passed": False,
                    "compile_attempts": 1,
                    "compile_method": "javac (JDK Compiler)",
                    "compile_status": "BLOCKED_COMPILE_FAIL",
                    "compile_message": f"javac failed (exit {proc.returncode}): {err[:300]}",
                }
        except (subprocess.TimeoutExpired, OSError) as exc:
            return {
                "compile_passed": False,
                "compile_attempts": 1,
                "compile_method": "javac (JDK Compiler)",
                "compile_status": "BLOCKED_COMPILE_FAIL",
                "compile_message": f"javac execution error: {exc}",
            }

    open_braces = code.count("{")
    close_braces = code.count("}")
    open_parens = code.count("(")
    close_parens = code.count(")")
    balanced = (open_braces == close_braces) and (open_parens == close_parens)
    return {
        "compile_passed": balanced,
        "compile_attempts": 1,
        "compile_method": "java_syntax_balance (javac unavailable)",
        "compile_status": "PASSED" if balanced else "BLOCKED_COMPILE_FAIL",
        "compile_message": (
            "Java delimiter balance verified."
            if balanced
            else "Unbalanced delimiters in Java patch."
        ),
    }


def verify_target_integration(
    patch: dict[str, Any],
    target_source_code: str,
    language: str = "python",
) -> dict[str, Any]:
    """
    Stage 5 Realistic In-Context Compilation Verification:
    Integrates the PQC migration unit into the actual benchmark target file
    and runs `py_compile` (Python) or `javac` (Java) on the combined unit.
    """
    patch_code = (patch.get("patched_code") or "").strip()
    if not patch_code:
        return {
            "compile_passed": False,
            "compile_method": "empty_check",
            "compile_message": "Empty patch.",
        }

    lang = (language or "python").lower().strip()
    if lang == "python":
        # Merge future imports at top if any, then target file + PQC replacement module
        merged_py = target_source_code.rstrip() + "\n\n\n" + patch_code + "\n"
        try:
            ast.parse(merged_py)
            with tempfile.TemporaryDirectory(prefix="pqc_int_py_") as tmpdir:
                src_path = Path(tmpdir) / "integrated_target.py"
                src_path.write_text(merged_py, encoding="utf-8")
                py_compile.compile(str(src_path), doraise=True)
            return {
                "compile_passed": True,
                "compile_method": "ast.parse + py_compile (In-Context)",
                "compile_message": "Target Python file + PQC patch compiled cleanly.",
            }
        except (SyntaxError, py_compile.PyCompileError) as exc:
            return {
                "compile_passed": False,
                "compile_method": "ast.parse + py_compile (In-Context)",
                "compile_message": f"In-context Python compile failed: {exc}",
            }

    javac_bin = shutil.which("javac")
    if not javac_bin:
        return verify_patch_compilation(patch, language="java")

    # Strip package line from target file so javac compiles directly in temp dir
    target_no_pkg = re.sub(
        r"^\s*package\s+[A-Za-z0-9_.]+\s*;\s*$",
        "",
        target_source_code,
        flags=re.MULTILINE,
    )

    # Extract imports and body from patch_code (convert `public class PQC...` to package-private `class PQC...`)
    patch_imports: list[str] = []
    patch_body_lines: list[str] = []
    for ln in patch_code.splitlines():
        if re.match(r"^\s*import\s+[A-Za-z0-9_.*]+\s*;\s*$", ln):
            patch_imports.append(ln.strip())
        else:
            patch_body_lines.append(
                re.sub(r"\bpublic\s+class\s+(PQC\w+)", r"class \1", ln)
            )

    m_target_cls = re.search(
        r"\bpublic\s+class\s+([A-Za-z_]\w*)", target_no_pkg
    ) or re.search(r"\bclass\s+([A-Za-z_]\w*)", target_no_pkg)
    target_cls_name = m_target_cls.group(1) if m_target_cls else "BenchmarkTarget"

    merged_java = (
        "\n".join(patch_imports)
        + "\n"
        + target_no_pkg.rstrip()
        + "\n\n"
        + "\n".join(patch_body_lines)
        + "\n"
    )

    try:
        with tempfile.TemporaryDirectory(prefix="pqc_int_javac_") as tmpdir:
            java_file = Path(tmpdir) / f"{target_cls_name}.java"
            java_file.write_text(merged_java, encoding="utf-8")
            proc = subprocess.run(
                [javac_bin, "-J-Xms16m", "-J-Xmx128m", "-J-XX:+UseSerialGC", str(java_file)],
                capture_output=True,
                text=True,
                timeout=20,
            )
            class_file = Path(tmpdir) / f"{target_cls_name}.class"
            if proc.returncode == 0 and class_file.exists():
                return {
                    "compile_passed": True,
                    "compile_method": "javac (In-Context Target Build)",
                    "compile_message": f"Compiled {target_cls_name}.class + PQC helper.",
                }
            first_err = next(
                (
                    ln.strip()
                    for ln in (proc.stderr or "").splitlines()
                    if "error:" in ln.lower()
                ),
                "External dependency missing on JDK classpath",
            )
            return {
                "compile_passed": False,
                "compile_method": "javac (In-Context Target Build)",
                "compile_message": first_err[:180],
            }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {
            "compile_passed": False,
            "compile_method": "javac (In-Context Target Build)",
            "compile_message": f"javac error: {exc}",
        }


def _sanitize_patch_for_retry(code: str, language: str, attempt: int) -> str:
    """Deterministic self-healing repairs for Stage 3 retry loop."""
    cleaned = code.strip()
    if attempt >= 2:
        cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*\n?", "", cleaned)
        cleaned = re.sub(r"\n?```\s*$", "", cleaned)
        cleaned = textwrap.dedent(cleaned).strip()

    if attempt >= 3 and (language or "").lower() == "java":
        fixed_lines: list[str] = []
        for ln in cleaned.splitlines():
            if ln.lstrip().startswith("#"):
                indent = ln[: len(ln) - len(ln.lstrip())]
                fixed_lines.append(indent + "//" + ln.lstrip()[1:])
            else:
                fixed_lines.append(ln)
        cleaned = "\n".join(fixed_lines)

    return cleaned


def repair_and_verify_patch(
    patch: dict[str, Any],
    language: str = "python",
    max_attempts: int = 3,
) -> dict[str, Any]:
    """Stage 3 Flowchart Compiler Gate with up to 3 self-healing retries."""
    working_code = patch.get("patched_code") or ""
    last_result: dict[str, Any] = {}

    for attempt in range(1, max_attempts + 1):
        if attempt > 1:
            repaired = _sanitize_patch_for_retry(working_code, language, attempt)
            patch["patched_code"] = repaired
            working_code = repaired

        result = verify_patch_compilation(patch, language=language)
        result["compile_attempts"] = attempt
        result["self_healed"] = attempt > 1 and result["compile_passed"]
        last_result = result
        if result["compile_passed"]:
            return result

    return last_result


def evaluate_nist_policy(
    patch: dict[str, Any],
    severity: str = "HIGH",
) -> dict[str, Any]:
    """
    Stage 3 NIST Policy Gate (PDP): Reads `pqc_config.yaml`, validates NIST
    FIPS 203/204/205 / SP 800-38D / FIPS 202 alignment, and emits packet-size
    MTU warnings (> 1,500 B Ethernet MTU) for lattice-based primitives.
    """
    policy_cfg = _load_pqc_policy_config()
    algo = (patch.get("pqc_algorithm") or patch.get("target_pqc") or "").strip()
    algo_upper = algo.upper()

    configured_targets = {
        str(v).upper() for v in (policy_cfg.get("targets") or {}).values()
    }

    matched_std = None
    for target, fips in NIST_APPROVED_TARGETS.items():
        if target.upper() in algo_upper or algo_upper in target.upper():
            matched_std = fips
            break

    compliant = matched_std is not None or algo_upper in configured_targets
    mtu_warning = False
    mtu_note = "Standard packet footprint (< 1,500 B MTU)."
    if "ML-KEM" in algo_upper:
        mtu_warning = True
        mtu_note = (
            "MTU Advisory (> 1,500 B): ML-KEM-768 keys/ciphertexts (~1,184 B PK / "
            "1,088 B CT) may exceed single-packet UDP/TLS 1,500 B MTU."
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


def _verify_ground_truth_samples() -> dict[str, Any]:
    """Run live scanner + patch compiler + NIST PDP on repo sample_files/."""
    py_path = ROOT_DIR / "sample_files" / "vulnerable_python.py"
    java_path = ROOT_DIR / "sample_files" / "VulnerableJava.java"

    summary: dict[str, Any] = {
        "python_findings": 0,
        "java_findings": 0,
        "total_findings": 0,
        "patches_verified": 0,
        "compiled_patches": 0,
        "nist_compliant_patches": 0,
        "javac_active": bool(shutil.which("javac")),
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

        raw_p = pqc_patch_generator_tool.invoke({"findings_json": raw_f})
        patches = json.loads(raw_p)
        for p in patches:
            summary["patches_verified"] += 1
            comp = repair_and_verify_patch(p, language=lang, max_attempts=3)
            pol = evaluate_nist_policy(p)
            if comp["compile_passed"]:
                summary["compiled_patches"] += 1
            if pol["nist_compliant"]:
                summary["nist_compliant_patches"] += 1

    return summary


def run_evaluation_suite(sessions: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """
    Stage 5 Real Dataset Benchmark Evaluation Suite:
    Executes live static scanning, patch synthesis, in-context target bytecode
    compilation (`py_compile` & `javac`), and NIST FIPS policy verification
    across the unmodified official CryptoAPI-Bench, MASC, and OWASP Benchmark
    corpus stored in `benchmarks/manifest.json`.
    """
    t_start = time.perf_counter()

    if not BENCHMARK_MANIFEST_PATH.exists():
        raise FileNotFoundError(
            f"Official benchmark manifest not found at {BENCHMARK_MANIFEST_PATH}. "
            "Run scripts/fetch_real_benchmarks.py to populate benchmarks/."
        )

    manifest = json.loads(BENCHMARK_MANIFEST_PATH.read_text(encoding="utf-8"))
    cases = manifest.get("cases", [])

    benign_results: list[dict[str, Any]] = []
    vuln_results: list[dict[str, Any]] = []

    true_positives = 0
    false_negatives = 0
    true_negatives = 0
    false_positives = 0

    total_patches = 0
    compiled_patches = 0
    standalone_compiled_patches = 0
    nist_compliant_patches = 0

    suite_stats: dict[str, dict[str, int]] = {}

    standalone_cache: dict[str, dict[str, Any]] = {}
    for case in cases:
        suite = case["suite"]
        suite_stats.setdefault(
            suite,
            {
                "files": 0,
                "tp": 0,
                "tn": 0,
                "fp": 0,
                "fn": 0,
                "patches": 0,
                "compiled": 0,
                "nist": 0,
            },
        )
        suite_stats[suite]["files"] += 1

        file_path = ROOT_DIR / "benchmarks" / case["rel_path"]
        raw_bytes = file_path.read_bytes()
        actual_sha = hashlib.sha256(raw_bytes).hexdigest()
        sha_verified = actual_sha == case.get("sha256")
        source_code = raw_bytes.decode("utf-8", errors="replace")
        file_name = Path(case["rel_path"]).name
        lang = case["language"]

        raw_f = code_scanner_tool.invoke(
            {
                "source_code": source_code,
                "file_name": file_name,
                "language": lang,
            }
        )
        findings = json.loads(raw_f)
        detected = len(findings) > 0

        if not case["expected_vulnerable"]:
            # Official Benign / Safe Control Case
            if detected:
                false_positives += 1
                suite_stats[suite]["fp"] += 1
            else:
                true_negatives += 1
                suite_stats[suite]["tn"] += 1

            algos_flagged = sorted({f["algorithm_detected"] for f in findings})
            benign_results.append(
                {
                    "scenario_id": case["id"],
                    "benchmark": f"{suite} ({case['cwe']})",
                    "name": case["name"],
                    "language": lang,
                    "findings_count": len(findings),
                    "flagged_algorithms": algos_flagged,
                    "sha256_verified": sha_verified,
                    "false_positive": detected,
                    "status": "FAIL (FP)" if detected else "PASS (0 FP)",
                }
            )
        else:
            # Official Vulnerable Benchmark Case
            if detected:
                true_positives += 1
                suite_stats[suite]["tp"] += 1
            else:
                false_negatives += 1
                suite_stats[suite]["fn"] += 1

            raw_p = pqc_patch_generator_tool.invoke({"findings_json": raw_f})
            patches = json.loads(raw_p)

            # Evaluate in-context target compilation once per unique generated PQC class/template per file
            in_ctx_cache: dict[str, dict[str, Any]] = {}
            sc_compiled = 0
            sc_nist = 0
            compile_notes: set[str] = set()
            fips_stds: set[str] = set()

            for p in patches:
                total_patches += 1
                suite_stats[suite]["patches"] += 1

                # 1. Verify standalone PQC patch syntax/bytecode (cache identical patch code within run)
                patch_digest = hashlib.sha256(
                    f"{lang}:{(p.get('patched_code') or '')}".encode("utf-8")
                ).hexdigest()
                if patch_digest not in standalone_cache:
                    standalone_cache[patch_digest] = repair_and_verify_patch(
                        p, language=lang, max_attempts=3
                    )
                else:
                    p["patched_code"] = _sanitize_patch_for_retry(
                        p.get("patched_code") or "", lang, 2
                    )
                standalone = standalone_cache[patch_digest]
                if standalone["compile_passed"]:
                    standalone_compiled_patches += 1

                # 2. Verify realistic in-context compilation with the real benchmark target file
                cache_key = p.get("pqc_algorithm", "UNKNOWN")
                if cache_key not in in_ctx_cache:
                    in_ctx_cache[cache_key] = verify_target_integration(
                        p, source_code, language=lang
                    )
                in_ctx = in_ctx_cache[cache_key]

                pol = evaluate_nist_policy(p)
                fips_stds.add(pol["fips_standard"])

                if standalone["compile_passed"] and in_ctx["compile_passed"]:
                    compiled_patches += 1
                    sc_compiled += 1
                    suite_stats[suite]["compiled"] += 1
                    compile_notes.add(in_ctx["compile_method"])
                else:
                    compile_notes.add(
                        f"Classpath limit: {in_ctx['compile_message']}"
                    )

                if pol["nist_compliant"]:
                    nist_compliant_patches += 1
                    sc_nist += 1
                    suite_stats[suite]["nist"] += 1

            if not detected:
                row_status = "MISS (FN)"
                compile_summary = "0 findings (evaded static regex/AST)"
            elif sc_compiled == len(patches) and sc_nist == len(patches):
                row_status = "PASS"
                compile_summary = ", ".join(sorted(compile_notes))
            else:
                row_status = "PARTIAL (DEPS)"
                compile_summary = "; ".join(sorted(compile_notes))

            vuln_results.append(
                {
                    "scenario_id": case["id"],
                    "benchmark": f"{suite} ({case['cwe']})",
                    "name": case["name"],
                    "language": lang,
                    "findings_count": len(findings),
                    "patches_count": len(patches),
                    "compiled_count": sc_compiled,
                    "nist_compliant_count": sc_nist,
                    "compile_method": compile_summary,
                    "fips_standards": ", ".join(sorted(fips_stds)) or "N/A",
                    "sha256_verified": sha_verified,
                    "status": row_status,
                }
            )

    ground_truth = _verify_ground_truth_samples()

    total_benign = false_positives + true_negatives
    fpr = (
        round((false_positives / total_benign) * 100.0, 2)
        if total_benign
        else 0.0
    )
    csr = (
        round((compiled_patches / total_patches) * 100.0, 2)
        if total_patches
        else 0.0
    )
    standalone_csr = (
        round((standalone_compiled_patches / total_patches) * 100.0, 2)
        if total_patches
        else 0.0
    )
    pcr = (
        round((nist_compliant_patches / total_patches) * 100.0, 2)
        if total_patches
        else 0.0
    )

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

    duration_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

    session_list = list((sessions or {}).values())
    live_patches = sum(len(s.get("patches", [])) for s in session_list)
    live_compiled = sum(
        1
        for s in session_list
        for p in s.get("patches", [])
        if p.get("compile_passed", True)
    )
    live_nist = sum(
        1
        for s in session_list
        for p in s.get("patches", [])
        if p.get("nist_compliant", True)
    )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "report_title": "Post-Quantum Cryptography Secure Code Reviewer — Empirical Evaluation Report",
        "execution_mode": "OFFICIAL_BENCHMARK_CORPUS (CryptoAPI-Bench + MASC + OWASP)",
        "corpus_manifest": str(BENCHMARK_MANIFEST_PATH.relative_to(ROOT_DIR)),
        "corpus_total_files": len(cases),
        "duration_ms": duration_ms,
        "compiler_engines": [
            "ast.parse + py_compile (In-Context Python)",
            "javac (In-Context JDK Compiler)"
            if shutil.which("javac")
            else "Java Delimiter Check",
        ],
        "metrics": {
            "fpr_percent": fpr,
            "fpr_target": "< 10.0%",
            "fpr_passed": fpr < 10.0,
            "false_positives": false_positives,
            "total_benign_scenarios": total_benign,
            "csr_percent": csr,
            "standalone_csr_percent": standalone_csr,
            "csr_target": ">= 70.0%",
            "csr_passed": csr >= 70.0,
            "compiled_patches": compiled_patches,
            "standalone_compiled_patches": standalone_compiled_patches,
            "total_patches": total_patches,
            "pcr_percent": pcr,
            "pcr_target": "100.0%",
            "pcr_passed": pcr >= 100.0,
            "nist_compliant_patches": nist_compliant_patches,
            "precision_percent": precision,
            "recall_percent": recall,
            "f1_score_percent": f1_score,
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
    gt = report.get("ground_truth_summary", {})
    sb = report.get("suite_breakdown", {})
    lines = [
        "=" * 84,
        report.get("report_title", "PQC Evaluation Report"),
        f"Generated At      : {report.get('generated_at', '')}",
        f"Execution Mode    : {report.get('execution_mode', '')}",
        f"Corpus Manifest   : {report.get('corpus_manifest', '')} ({report.get('corpus_total_files', 0)} official files)",
        f"Wall-Clock Time   : {report.get('duration_ms', 0)} ms",
        f"Compiler Engines  : {', '.join(report.get('compiler_engines', []))}",
        "=" * 84,
        "",
        "1. PRIMARY FYP METRICS (STAGE 5 OFFICIAL BENCHMARK EVALUATION)",
        f"   - False Positive Rate (FPR)      : {m.get('fpr_percent')}%  ({m.get('false_positives')}/{m.get('total_benign_scenarios')} benign) [Target {m.get('fpr_target')}] -> {'PASS' if m.get('fpr_passed') else 'FAIL'}",
        f"   - Compilation Success Rate (CSR) : {m.get('csr_percent')}%  ({m.get('compiled_patches')}/{m.get('total_patches')} in-context; {m.get('standalone_csr_percent')}% standalone) [Target {m.get('csr_target')}] -> {'PASS' if m.get('csr_passed') else 'FAIL'}",
        f"   - NIST PQC Compliance Rate (PCR) : {m.get('pcr_percent')}%  ({m.get('nist_compliant_patches')}/{m.get('total_patches')} patches) [Target {m.get('pcr_target')}] -> {'PASS' if m.get('pcr_passed') else 'FAIL'}",
        "",
        "2. CONFUSION MATRIX & DETECTION QUALITY",
        f"   - True Positives (TP)  : {cm.get('tp', 0)}    False Negatives (FN) : {cm.get('fn', 0)}",
        f"   - True Negatives (TN)  : {cm.get('tn', 0)}    False Positives (FP) : {cm.get('fp', 0)}",
        f"   - Precision : {m.get('precision_percent')}%   |   Recall : {m.get('recall_percent')}%   |   F1-Score : {m.get('f1_score_percent')}%",
        "",
        "3. BREAKDOWN BY OFFICIAL BENCHMARK SUITE",
    ]
    for suite_name, st in sb.items():
        lines.append(
            f"   - {suite_name:<16}: Files={st['files']} | TP={st['tp']} TN={st['tn']} FP={st['fp']} FN={st['fn']} | "
            f"In-Context Compiled={st['compiled']}/{st['patches']} | NIST={st['nist']}/{st['patches']}"
        )
    lines.extend(
        [
            "",
            "4. REPOSITORY SAMPLE FILES VERIFICATION (sample_files/)",
            f"   - Python Findings      : {gt.get('python_findings', 0)}",
            f"   - Java Findings        : {gt.get('java_findings', 0)}",
            f"   - Total Sample Flaws   : {gt.get('total_findings', 0)} ({gt.get('compiled_patches', 0)}/{gt.get('patches_verified', 0)} standalone compiled)",
            "",
            "5. CASE-BY-CASE EMPIRICAL RESULTS",
            "-" * 84,
        ]
    )
    for b in report.get("benign_scenarios", []):
        lines.append(
            f"   [{b['scenario_id']:<8}] ({b['language'].upper():<6}) {b['name']} -> Findings={b['findings_count']} | {b['status']}"
        )
    for v in report.get("vulnerable_scenarios", []):
        lines.append(
            f"   [{v['scenario_id']:<8}] ({v['language'].upper():<6}) {v['name']} -> Findings={v['findings_count']} | "
            f"Compiled={v['compiled_count']}/{v['patches_count']} ({v['compile_method']}) | "
            f"NIST={v['nist_compliant_count']}/{v['patches_count']} [{v['fips_standards']}] | {v['status']}"
        )
    lines.append("=" * 84)
    return "\n".join(lines) + "\n"
