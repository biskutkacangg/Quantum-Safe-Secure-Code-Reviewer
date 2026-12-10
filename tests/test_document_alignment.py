"""
tests/test_document_alignment.py — Comprehensive verification suite covering all 11
document alignment tasks across Proposal, Framework, Deck, Dossier, and approved overrides.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv

load_dotenv(ROOT_DIR / ".env", override=False)

from fastapi.testclient import TestClient

import pqc_agent.audit as audit_mod
import server
from pqc_agent.artifacts import (
    generate_dependency_artifacts,
    validate_pom_xml,
    validate_requirements_txt,
)
from pqc_agent.evaluator import (
    ai_repair_patch_from_trace,
    load_full_benchmark_datasets,
    repair_and_verify_patch,
    run_evaluation_suite,
    validate_patch_dependencies,
    verify_patch_compilation,
)
from pqc_agent.java_dfa import analyze_java_dfa
from pqc_agent.sandbox import (
    get_sandbox_mode,
    probe_docker_sandbox,
)
from pqc_agent.tools import (
    code_scanner_tool,
    synthesize_patches_with_gemini,
)


def test_item_1_gemini_patch_synthesizer():
    print("\n[Item 1] Testing Gemini LLM Patch Synthesizer & Logged Fallback...")
    findings = [
        {
            "finding_id": "align_1",
            "algorithm_detected": "RSA",
            "category": "key_exchange",
            "language": "python",
            "code_snippet": "rsa.generate_private_key(public_exponent=65537, key_size=2048)",
            "line_number": 5,
            "confidence": 0.98,
        },
        {
            "finding_id": "align_2",
            "algorithm_detected": "MD5",
            "category": "hashing",
            "language": "python",
            "code_snippet": "hashlib.md5(b'data').hexdigest()",
            "line_number": 9,
            "confidence": 0.99,
        },
    ]
    sample_src = (
        "from cryptography.hazmat.primitives.asymmetric import rsa\n"
        "import hashlib\n"
        "k = rsa.generate_private_key(public_exponent=65537, key_size=2048)\n"
        "d = hashlib.md5(b'data').hexdigest()\n"
    )
    has_key = bool(os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))
    patches_llm, logs_llm = synthesize_patches_with_gemini(
        findings=findings,
        source_code=sample_src,
        language="python",
        file_name="align_sample.py",
        use_llm=True,
    )
    assert len(patches_llm) == 2
    for p in patches_llm:
        assert p.get("patched_code", "").strip()
        assert p.get("pqc_algorithm", "").strip()
    if has_key:
        llm_sources = [p["synthesis_source"] for p in patches_llm]
        if "gemini_llm" not in llm_sources:
            is_transient_503 = any("503" in str(l.get("reason", "")) for l in logs_llm)
            if is_transient_503:
                time.sleep(3)
                patches_llm, logs_llm = synthesize_patches_with_gemini(
                    findings=findings,
                    source_code=sample_src,
                    language="python",
                    file_name="align_sample.py",
                    use_llm=True,
                )
                llm_sources = [p["synthesis_source"] for p in patches_llm]
        if "gemini_llm" in llm_sources:
            assert any(l.get("event") == "PATCH_SYNTHESIS_LLM" for l in logs_llm)
            print("  -> Live Gemini synthesis verified:", llm_sources)
        else:
            assert any(
                l.get("event") == "PATCH_SYNTHESIS_FALLBACK" and "503" in str(l.get("reason", ""))
                for l in logs_llm
            ), f"Expected live gemini_llm synthesis or transient 503 fallback, got {llm_sources} / logs={logs_llm}"
            print("  -> Google Gemini returned transient 503 UNAVAILABLE; logged fallback verified:", logs_llm)
    else:
        assert any(l.get("event") == "PATCH_SYNTHESIS_FALLBACK" for l in logs_llm)
        print("  -> No API key detected; logged fallback verified.")

    # Explicit fallback test
    patches_fb, logs_fb = synthesize_patches_with_gemini(
        findings=findings,
        source_code=sample_src,
        language="python",
        file_name="align_sample.py",
        use_llm=False,
    )
    assert all(p["synthesis_source"] == "deterministic_template_fallback" for p in patches_fb)
    assert any(l.get("event") == "PATCH_SYNTHESIS_FALLBACK" for l in logs_fb)
    print("  [PASS] Item 1")


def test_item_2_stage3_error_trace_to_stage2_ai_repair():
    print("\n[Item 2] Testing Stage 3 Compiler Error Trace -> Stage 2 AI Repair (max 3 attempts)...")
    broken_patch = {
        "algorithm_detected": "MD5",
        "pqc_algorithm": "SHA-3-256",
        "fips_standard": "FIPS 202",
        "patched_code": (
            "import hashlib\n\n"
            "def broken_hash(data: bytes) -> str\n"
            "    return hashlib.sha3_256(data).hexdigest()\n"
        ),
    }
    repaired = repair_and_verify_patch(
        patch=broken_patch,
        language="python",
        max_attempts=3,
        sandbox_mode="local_host_explicit",
        use_ai_repair=True,
    )
    history = repaired.get("repair_history", [])
    assert repaired["compile_attempts"] <= 3
    assert len(history) >= 1 and history[0].get("error_trace")
    has_key = bool(os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))
    if has_key:
        assert repaired["compile_passed"] is True, f"Expected AI repair to fix SyntaxError: {repaired}"
        assert any("FEED_ERROR_TO_STAGE2_AI" in h.get("decision", "") for h in history)
        assert any(h.get("ai_repair_actor") == "stage2_gemini_ai" for h in history)
        print("  -> Stage 3 SyntaxError repaired by Stage 2 Gemini AI in", repaired["compile_attempts"], "attempt(s)")
    else:
        ai_res = ai_repair_patch_from_trace(broken_patch, "SyntaxError: expected ':'", "python", 1)
        assert ai_res["actor"] in ("stage2_gemini_ai", "ai_repair_failed")
        print("  -> Stage 3->Stage 2 AI repair hook & trace logging verified.")
    print("  [PASS] Item 2")


def test_item_3_and_10_metrics_and_full_dataset_loader():
    print("\n[Item 3 & Item 10] Testing Dynamic Benchmark Harness & Full Dataset Loader (975 / 181)...")
    fds = load_full_benchmark_datasets()
    assert fds["owasp_expected"] == 975
    assert fds["cryptoapi_expected"] == 181
    if not fds["full_dataset_available"]:
        assert fds["status"] == "BLOCKED_MISSING_FULL_DATASET"
        print(
            "  -> Honest full dataset blocker:",
            fds["status"],
            f"(OWASP {fds['owasp_found']}/975, CryptoAPI-Bench {fds['cryptoapi_found']}/181)",
        )

    report = run_evaluation_suite()
    assert report["comparable_to_full_masood_baseline"] is False or fds["full_dataset_available"]
    deck = report["deck_benchmark_comparison"]
    assert report["duration_ms"] > 0
    assert deck["python_ast"]["deck_claim_f1_percent"] == 96.8
    assert deck["java_dfa"]["deck_claim_f1_percent"] == 88.4
    assert deck["python_ast"]["deck_claim_latency_lt_ms"] == 45.0
    assert deck["java_dfa"]["deck_claim_latency_lt_ms"] == 20.0
    assert deck["hallucination"]["measured_percent"] >= 0.0
    if fds["full_dataset_available"]:
        assert "Full Proposal datasets" in report["disclaimer"]
    else:
        assert "33-file" in report["disclaimer"]
    print(
        f"  -> Python AST F1={deck['python_ast']['f1_score_percent']}% ({deck['python_ast']['latency']['avg_ms']}ms), "
        f"Java DFA F1={deck['java_dfa']['f1_score_percent']}% ({deck['java_dfa']['latency']['avg_ms']}ms), "
        f"Hallucination={deck['hallucination']['measured_percent']}%"
    )
    print("  [PASS] Items 3 & 10")


def test_item_4_patch_dependencies():
    print("\n[Item 4] Testing Patch Dependencies (Bouncy Castle BCPQC & pqcrypto.kem.kyber512)...")
    fb_patches, _ = synthesize_patches_with_gemini(
        findings=[
            {"finding_id": "p1", "algorithm_detected": "RSA", "category": "key_exchange", "language": "python", "code_snippet": "rsa.generate_private_key()"},
            {"finding_id": "j1", "algorithm_detected": "RSA", "category": "key_exchange", "language": "java", "code_snippet": 'KeyPairGenerator.getInstance("RSA")'},
        ],
        language="python",
        use_llm=False,
    )
    py_patch = fb_patches[0]
    java_patch = fb_patches[1]
    assert "pqcrypto.kem.kyber512" in py_patch["patched_code"]
    assert "org.bouncycastle.jce.provider.BouncyCastleProvider" in java_patch["patched_code"]
    assert "org.bouncycastle.pqc.jcajce.provider.BouncyCastlePQCProvider" in java_patch["patched_code"]

    dep_py = validate_patch_dependencies(py_patch, "python")
    assert "pqcrypto.kem.kyber512" in dep_py["imports_detected"]
    assert dep_py["dependency_status"].startswith(("RUNTIME_READY", "MISSING_RUNTIME_PKG"))

    dep_java = validate_patch_dependencies(java_patch, "java")
    assert dep_java["bc_jar_present"] is True
    assert dep_java["dependency_status"] == "BCPQC_JAR_READY"

    dep_std = validate_patch_dependencies({"patched_code": "import hashlib\nprint(hashlib.sha3_256(b'ok').hexdigest())\n"}, "python")
    assert dep_std["dependency_status"] == "RUNTIME_READY"
    print("  -> Python KEM dep:", dep_py["dependency_status"], "| Java BCPQC dep:", dep_java["dependency_status"])
    print("  [PASS] Item 4")


def test_item_5_requirements_and_pom_artifacts():
    print("\n[Item 5] Testing requirements.txt & pom.xml Generation and Validation...")
    sample_patches = [
        {"patched_code": "from pqcrypto.kem.kyber512 import generate_keypair\nimport oqs\nfrom cryptography.hazmat.primitives.ciphers.aead import AESGCM"},
        {"patched_code": "import org.bouncycastle.jce.provider.BouncyCastleProvider;"},
    ]
    artifacts = generate_dependency_artifacts(sample_patches, language="both")
    assert artifacts["requirements_valid"] is True
    assert artifacts["pom_valid"] is True
    assert "pqcrypto" in artifacts["requirements_txt"]
    assert "liboqs-python" in artifacts["requirements_txt"]
    assert "bcprov-jdk18on" in artifacts["pom_xml"]

    req_ok, _req_errs = validate_requirements_txt("invalid === == broken package")
    pom_ok, _pom_errs = validate_pom_xml("<project><broken></project>")
    assert req_ok is False
    assert pom_ok is False
    print("  -> Validated PEP 508 requirements.txt & well-formed Maven pom.xml; malformed inputs rejected.")
    print("  [PASS] Item 5")


def test_item_6_docker_sandbox_default_and_honest_blocker():
    print("\n[Item 6] Testing Docker / CI-CD Sandbox Default & Blocker Behaviour...")
    assert (ROOT_DIR / "Dockerfile.sandbox").exists()
    assert get_sandbox_mode() == "docker"
    probe = probe_docker_sandbox()
    res = verify_patch_compilation(
        {"patched_code": "import hashlib\nx = hashlib.sha3_256(b'a').hexdigest()\n"},
        "python",
    )
    if probe["available"]:
        assert res["sandbox_blocked"] is False
        assert res["compile_status"] == "PASSED"
        print("  -> Docker sandbox available and container compilation passed.")
    else:
        assert res["sandbox_blocked"] is True
        assert res["compile_passed"] is False
        assert res["compile_status"] == "BLOCKED_SANDBOX_UNAVAILABLE"
        print("  -> Docker absent on host; default mode refused host fallback and reported:", probe["blocker"])
    print("  [PASS] Item 6")


def test_item_7_pure_merkle_tree():
    print("\n[Item 7] Testing Pure Binary SHA-256 Merkle Tree Ledger...")
    assert not hasattr(audit_mod, "_compute_chain_hash"), "Legacy linear chain hash helper must remain removed"
    entries = [{"actor": "system", "action": f"STEP_{i}", "detail": f"Event {i}"} for i in range(4)]
    tree = audit_mod.build_merkle_tree(entries)
    assert tree["leaf_count"] == 5  # Genesis leaf + 4 entries
    assert tree["genesis_leaf"] == tree["levels"][0][0]
    for i in range(len(entries)):
        proof = audit_mod.get_merkle_inclusion_proof(entries, i)
        assert (
            audit_mod.verify_merkle_inclusion_proof(
                proof["leaf_hash"], proof["proof"], proof["merkle_root"]
            )
            is True
        )
    assert audit_mod.verify_merkle_ledger(entries, tree["merkle_root"])["valid"] is True

    tampered = [dict(e) for e in entries]
    tampered[2]["detail"] = "TAMPERED"
    assert audit_mod.verify_merkle_ledger(tampered, tree["merkle_root"])["valid"] is False
    print("  -> Binary SHA-256 Merkle Tree, inclusion proofs, and tamper rejection verified.")
    print("  [PASS] Item 7")


def test_item_8_java_dfa_and_dead_code_pruner():
    print("\n[Item 8] Testing Java DFA Tokenizer & Dead-Code Pruner...")
    dead_java = (
        "import javax.crypto.Cipher;\n"
        "public class DeadSample {\n"
        "    public void test() throws Exception {\n"
        "        // Cipher.getInstance(\"RSA\");\n"
        "        final boolean ENABLE_LEGACY = false;\n"
        "        if (false) { Cipher.getInstance(\"DES\"); }\n"
        "        if (ENABLE_LEGACY) { Cipher.getInstance(\"RC4\"); }\n"
        "        while (false) { java.security.MessageDigest.getInstance(\"MD5\"); }\n"
        "        return;\n"
        "        java.security.KeyPairGenerator.getInstance(\"RSA\");\n"
        "    }\n"
        "}\n"
    )
    dfa_res = analyze_java_dfa(dead_java)
    assert len(dfa_res["pruned_line_numbers"]) >= 4
    import json
    scan_dead = json.loads(
        code_scanner_tool.invoke({"source_code": dead_java, "file_name": "DeadSample.java", "language": "java"})
    )
    assert len(scan_dead) == 0, f"Expected 0 findings in dead Java code, got {scan_dead}"

    vuln_java = (ROOT_DIR / "sample_files" / "VulnerableJava.java").read_text(encoding="utf-8")
    scan_vuln_java = json.loads(
        code_scanner_tool.invoke({"source_code": vuln_java, "file_name": "VulnerableJava.java", "language": "java"})
    )
    assert len(scan_vuln_java) == 12, f"Expected 12 findings on VulnerableJava.java, got {len(scan_vuln_java)}"
    print("  -> Dead/commented Java code: 0 FP; VulnerableJava.java: 12/12 detected.")
    print("  [PASS] Item 8")


def test_item_9_gemini_model_exception():
    print("\n[Item 9] Testing Approved Gemini Model (gemini-3.5-flash-lite) Across Config & Code...")
    files_to_check = [
        ROOT_DIR / ".env.example",
        ROOT_DIR / "pqc_config.yaml",
        ROOT_DIR / "docker-compose.yml",
        ROOT_DIR / "pqc_agent" / "graph.py",
        ROOT_DIR / "server.py",
        ROOT_DIR / "app.py",
    ]
    for path in files_to_check:
        text = path.read_text(encoding="utf-8")
        assert "gemini-3.5-flash-lite" in text, f"Missing gemini-3.5-flash-lite in {path}"
    print("  [PASS] Item 9")


def test_item_11_dual_rbac_portals_and_streamlit():
    print("\n[Item 11] Testing Dual RBAC Portals (Web SOC + Streamlit app.py)...")
    client = TestClient(server.app)
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert "screen-login" in r_home.text
    assert "screen-user-dashboard" in r_home.text
    assert "screen-admin-dashboard" in r_home.text

    r_stats = client.get("/api/admin/stats")
    assert r_stats.status_code == 200
    assert r_stats.json()["llm"]["model"] == "gemini-3.5-flash-lite"

    app_py_text = (ROOT_DIR / "app.py").read_text(encoding="utf-8")
    assert "Security Analyst Portal" in app_py_text
    assert "Administrator SOC Portal" in app_py_text
    assert "compute_merkle_root" in app_py_text or "render_merkle_audit_st" in app_py_text
    print("  [PASS] Item 11")


def main():
    print("=" * 70)
    print("QUANTUM-SAFE SECURE CODE REVIEWER — DOCUMENT ALIGNMENT TEST SUITE")
    print("=" * 70)
    test_item_1_gemini_patch_synthesizer()
    test_item_2_stage3_error_trace_to_stage2_ai_repair()
    test_item_3_and_10_metrics_and_full_dataset_loader()
    test_item_4_patch_dependencies()
    test_item_5_requirements_and_pom_artifacts()
    test_item_6_docker_sandbox_default_and_honest_blocker()
    test_item_7_pure_merkle_tree()
    test_item_8_java_dfa_and_dead_code_pruner()
    test_item_9_gemini_model_exception()
    test_item_11_dual_rbac_portals_and_streamlit()
    print("\n" + "=" * 70)
    print("[ALL PASS] All 11 document alignment tests verified!")
    print("=" * 70)


if __name__ == "__main__":
    main()
