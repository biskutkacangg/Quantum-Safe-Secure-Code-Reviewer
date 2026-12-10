# ============================================================
# pqc_agent/tools.py
# Custom LangGraph Tools — Code Scanner & PQC Patch Generator
# ============================================================
"""
Production-grade tool implementations that are bound to the LLM via
LangGraph's ToolNode.  Each tool is a pure function decorated with
@tool so that the agent can invoke it by name.

Tool 1 — code_scanner_tool
    Performs AST-based (Python) and regex-based (Java / fallback)
    static analysis to detect legacy cryptographic primitives.

Tool 2 — pqc_patch_generator_tool
    Rewrites flagged legacy code blocks with NIST-standardised
    post-quantum equivalents (ML-KEM for key exchange, ML-DSA
    for digital signatures).
"""

from __future__ import annotations

import ast
import json
import logging
import os
import re
import textwrap
import uuid
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from pqc_agent.java_dfa import analyze_java_dfa
from pqc_agent.prompts import PATCH_SYNTHESIS_PROMPT, SYSTEM_PROMPT
from pqc_agent.state import PQCPatch

logger = logging.getLogger(__name__)

# ════════════════════════════════════════════════════════════════
# ░░░ KNOWLEDGE BASE — Legacy → PQC Mapping ░░░░░░░░░░░░░░░░░░
# ════════════════════════════════════════════════════════════════

# Canonical mapping of deprecated algorithms to their properties
LEGACY_CRYPTO_DB: dict[str, dict[str, Any]] = {
    # ── Key Exchange / Encapsulation ──
    "RSA": {
        "category": "key_exchange",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality", "Integrity"],
        "quantum_threat": (
            "Shor's algorithm can factor RSA moduli in polynomial time on a "
            "cryptographically-relevant quantum computer (CRQC), completely "
            "breaking RSA key exchange and encryption."
        ),
        "pqc_replacement": "ML-KEM-768",
        "fips_standard": "FIPS 203",
    },
    "DH": {
        "category": "key_exchange",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "Diffie-Hellman key exchange relies on the discrete logarithm "
            "problem, which is solvable in polynomial time by Shor's algorithm."
        ),
        "pqc_replacement": "ML-KEM-768",
        "fips_standard": "FIPS 203",
    },
    "ECDH": {
        "category": "key_exchange",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "Elliptic Curve Diffie-Hellman is vulnerable to Shor's algorithm "
            "applied to the elliptic curve discrete logarithm problem (ECDLP)."
        ),
        "pqc_replacement": "ML-KEM-768",
        "fips_standard": "FIPS 203",
    },
    # ── Digital Signatures ──
    "ECDSA": {
        "category": "digital_signature",
        "severity": "CRITICAL",
        "cia_impact": ["Integrity"],
        "quantum_threat": (
            "ECDSA relies on ECDLP; Shor's algorithm breaks it entirely. "
            "Signature forgery becomes trivial on a CRQC."
        ),
        "pqc_replacement": "ML-DSA-65",
        "fips_standard": "FIPS 204",
    },
    "DSA": {
        "category": "digital_signature",
        "severity": "CRITICAL",
        "cia_impact": ["Integrity"],
        "quantum_threat": (
            "DSA depends on the discrete logarithm problem, broken by Shor's."
        ),
        "pqc_replacement": "ML-DSA-65",
        "fips_standard": "FIPS 204",
    },
    "EdDSA": {
        "category": "digital_signature",
        "severity": "HIGH",
        "cia_impact": ["Integrity"],
        "quantum_threat": (
            "EdDSA (Ed25519/Ed448) uses elliptic curves and is vulnerable to "
            "quantum attack via Shor's algorithm, despite being modern."
        ),
        "pqc_replacement": "ML-DSA-65",
        "fips_standard": "FIPS 204",
    },
    "ECC": {
        "category": "digital_signature",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality", "Integrity"],
        "quantum_threat": (
            "Generic ECC operations (key generation, signing) are broken by "
            "Shor's algorithm applied to the ECDLP."
        ),
        "pqc_replacement": "ML-DSA-65",
        "fips_standard": "FIPS 204",
    },
    # ── Symmetric / Hashing (reduced severity — Grover only) ──
    "AES-128": {
        "category": "symmetric_encryption",
        "severity": "MEDIUM",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "Grover's algorithm halves the effective key length. AES-128 "
            "offers only 64-bit quantum security — upgrade to AES-256."
        ),
        "pqc_replacement": "AES-256-GCM",
        "fips_standard": "NIST SP 800-38D",
    },
    "DES": {
        "category": "symmetric_encryption",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "DES is already broken classically (56-bit key). Grover's reduces "
            "brute force to ~2^28 operations."
        ),
        "pqc_replacement": "AES-256-GCM",
        "fips_standard": "NIST SP 800-38D",
    },
    "3DES": {
        "category": "symmetric_encryption",
        "severity": "HIGH",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "Triple-DES has a 112-bit effective key length. Grover's halves it "
            "to ~56 bits — inadequate for long-term security."
        ),
        "pqc_replacement": "AES-256-GCM",
        "fips_standard": "NIST SP 800-38D",
    },
    "MD5": {
        "category": "hashing",
        "severity": "CRITICAL",
        "cia_impact": ["Integrity"],
        "quantum_threat": (
            "MD5 is already broken classically (collision attacks). Grover's "
            "further halves preimage resistance to 64 bits."
        ),
        "pqc_replacement": "SHA-3-256 or SHA-512",
        "fips_standard": "FIPS 202",
    },
    "SHA1": {
        "category": "hashing",
        "severity": "HIGH",
        "cia_impact": ["Integrity"],
        "quantum_threat": (
            "SHA-1 has known collision attacks. Grover's halves preimage "
            "resistance to 80 bits — below recommended thresholds."
        ),
        "pqc_replacement": "SHA-3-256 or SHA-512",
        "fips_standard": "FIPS 202",
    },
    "Blowfish": {
        "category": "symmetric_encryption",
        "severity": "HIGH",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "Blowfish has a 64-bit block size (birthday attacks at 2^32 blocks) "
            "and is deprecated. Grover's further weakens it."
        ),
        "pqc_replacement": "AES-256-GCM",
        "fips_standard": "NIST SP 800-38D",
    },
    "RC4": {
        "category": "symmetric_encryption",
        "severity": "CRITICAL",
        "cia_impact": ["Confidentiality"],
        "quantum_threat": (
            "RC4 is cryptographically broken classically. Must be replaced "
            "regardless of quantum considerations."
        ),
        "pqc_replacement": "AES-256-GCM / ChaCha20-Poly1305",
        "fips_standard": "NIST SP 800-38D",
    },
}

# ════════════════════════════════════════════════════════════════
# ░░░ DETECTION PATTERNS ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
# ════════════════════════════════════════════════════════════════

# ── Python-specific import / call patterns ──
PYTHON_CRYPTO_PATTERNS: list[dict[str, Any]] = [
    # --- RSA ---
    {
        "algorithm": "RSA",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.rsa",
            "Crypto.PublicKey.RSA",
            "Cryptodome.PublicKey.RSA",
        ],
        "function_calls": [
            r"rsa\.generate_private_key",
            r"RSA\.generate",
            r"RSA\.import_key",
            r"PKCS1_OAEP\.new",
            r"PKCS1_v1_5\.new",
        ],
    },
    # --- ECDSA ---
    {
        "algorithm": "ECDSA",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.ec",
            "ecdsa",
        ],
        "function_calls": [
            r"ec\.generate_private_key",
            r"ec\.ECDSA",
            r"ECDSA\.from_string",
            r"SigningKey\(",
            r"VerifyingKey\(",
        ],
    },
    # --- ECDH / X25519 / X448 ---
    {
        "algorithm": "ECDH",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.x25519",
            "cryptography.hazmat.primitives.asymmetric.x448",
        ],
        "function_calls": [
            r"ec\.ECDH",
            r"x25519\.X25519PrivateKey",
            r"x448\.X448PrivateKey",
        ],
    },
    # --- EdDSA ---
    {
        "algorithm": "EdDSA",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.ed25519",
            "cryptography.hazmat.primitives.asymmetric.ed448",
        ],
        "function_calls": [
            r"ed25519\.Ed25519PrivateKey",
            r"ed448\.Ed448PrivateKey",
        ],
    },
    # --- ECC (Generic) ---
    {
        "algorithm": "ECC",
        "import_modules": [
            "Crypto.PublicKey.ECC",
            "Cryptodome.PublicKey.ECC",
        ],
        "function_calls": [
            r"ECC\.generate",
        ],
    },
    # --- DSA ---
    {
        "algorithm": "DSA",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.dsa",
            "Crypto.PublicKey.DSA",
        ],
        "function_calls": [
            r"dsa\.generate_private_key",
            r"DSA\.generate",
        ],
    },
    # --- DH ---
    {
        "algorithm": "DH",
        "import_modules": [
            "cryptography.hazmat.primitives.asymmetric.dh",
        ],
        "function_calls": [
            r"dh\.generate_parameters",
            r"generate_dh_parameters",
        ],
    },
    # --- DES / 3DES ---
    {
        "algorithm": "DES",
        "import_modules": [
            "Crypto.Cipher.DES",
            "Cryptodome.Cipher.DES",
        ],
        "function_calls": [
            r"DES\.new\(",
            r"DES3\.new\(",
            r"algorithms\.TripleDES",
        ],
    },
    {
        "algorithm": "3DES",
        "import_modules": [
            "Crypto.Cipher.DES3",
            "Cryptodome.Cipher.DES3",
            "cryptography.hazmat.primitives.ciphers.algorithms.TripleDES",
        ],
        "function_calls": [
            r"DES3\.new\(",
            r"TripleDES\(",
        ],
    },
    # --- Blowfish ---
    {
        "algorithm": "Blowfish",
        "import_modules": [
            "Crypto.Cipher.Blowfish",
            "Cryptodome.Cipher.Blowfish",
            "cryptography.hazmat.primitives.ciphers.algorithms.Blowfish",
        ],
        "function_calls": [
            r"Blowfish\.new\(",
            r"Blowfish\(",
        ],
    },
    # --- RC4 ---
    {
        "algorithm": "RC4",
        "import_modules": [
            "Crypto.Cipher.ARC4",
            "Cryptodome.Cipher.ARC4",
        ],
        "function_calls": [
            r"ARC4\.new\(",
        ],
    },
    # --- MD5 ---
    {
        "algorithm": "MD5",
        "import_modules": [],
        "function_calls": [
            r"hashlib\.md5",
            r"hashlib\.new\(\s*['\"](?i:md5)['\"]",
            r"MD5\.new\(",
            r"Crypto\.Hash\.MD5",
        ],
    },
    # --- SHA-1 ---
    {
        "algorithm": "SHA1",
        "import_modules": [],
        "function_calls": [
            r"hashlib\.sha1",
            r"hashlib\.new\(\s*['\"](?i:sha-?1)['\"]",
            r"SHA\.new\(",
            r"SHA1\.new\(",
            r"Crypto\.Hash\.SHA\b",
        ],
    },
    # --- AES-128 (flag only small key sizes) ---
    {
        "algorithm": "AES-128",
        "import_modules": [],
        "function_calls": [
            r"AES\.new\(.{0,80}(16|AES\.block_size)",
            r"algorithms\.AES\(\s*\w{0,30}\s*\)",
        ],
    },
]

# ── Java regex patterns (no AST — regex only) ──
JAVA_CRYPTO_PATTERNS: list[dict[str, Any]] = [
    {
        "algorithm": "RSA",
        "patterns": [
            r'KeyPairGenerator\.getInstance\(\s*"RSA"',
            r'Cipher\.getInstance\(\s*"RSA',
            r'KeyFactory\.getInstance\(\s*"RSA"',
            r'Signature\.getInstance\(\s*"SHA\d*withRSA"',
        ],
    },
    {
        "algorithm": "ECDSA",
        "patterns": [
            r'KeyPairGenerator\.getInstance\(\s*"EC"',
            r'Signature\.getInstance\(\s*"SHA\d*withECDSA"',
            r'ECGenParameterSpec\(',
        ],
    },
    {
        "algorithm": "ECDH",
        "patterns": [
            r'KeyAgreement\.getInstance\(\s*"(?:ECDH|XDH|X25519|X448)"',
        ],
    },
    {
        "algorithm": "EdDSA",
        "patterns": [
            r'(?:KeyPairGenerator|Signature)\.getInstance\(\s*"(?:Ed25519|Ed448|EdDSA)"',
        ],
    },
    {
        "algorithm": "DSA",
        "patterns": [
            r'KeyPairGenerator\.getInstance\(\s*"DSA"',
            r'Signature\.getInstance\(\s*"SHA\d*withDSA"',
        ],
    },
    {
        "algorithm": "DH",
        "patterns": [
            r'KeyPairGenerator\.getInstance\(\s*"DH"',
            r'KeyAgreement\.getInstance\(\s*"DiffieHellman"',
            r'DHParameterSpec\(',
        ],
    },
    {
        "algorithm": "DES",
        "patterns": [
            r'Cipher\.getInstance\(\s*"DES[/")\s]',
            r'SecretKeyFactory\.getInstance\(\s*"DES"',
            r'KeyGenerator\.getInstance\(\s*"DES"',
        ],
    },
    {
        "algorithm": "3DES",
        "patterns": [
            r'Cipher\.getInstance\(\s*"DESede',
            r'SecretKeyFactory\.getInstance\(\s*"DESede"',
        ],
    },
    {
        "algorithm": "Blowfish",
        "patterns": [
            r'Cipher\.getInstance\(\s*"Blowfish',
        ],
    },
    {
        "algorithm": "RC4",
        "patterns": [
            r'Cipher\.getInstance\(\s*"RC4"',
            r'Cipher\.getInstance\(\s*"ARCFOUR"',
        ],
    },
    {
        "algorithm": "MD5",
        "patterns": [
            r'MessageDigest\.getInstance\(\s*"MD5"',
        ],
    },
    {
        "algorithm": "SHA1",
        "patterns": [
            r'MessageDigest\.getInstance\(\s*"SHA-?1"',
        ],
    },
]


# ════════════════════════════════════════════════════════════════
# ░░░ TOOL 1 — CODE SCANNER ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
# ════════════════════════════════════════════════════════════════

class _PythonCryptoVisitor(ast.NodeVisitor):
    """AST visitor that detects legacy cryptographic imports and calls."""

    def __init__(self, source_lines: list[str]) -> None:
        self.source_lines = source_lines
        self.findings: list[dict[str, Any]] = []
        self._import_aliases: dict[str, str] = {}  # alias → full module

    # ── Import tracking ──────────────────────────────────────

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            full_module = alias.name
            local_name = alias.asname or alias.name.split(".")[-1]
            self._import_aliases[local_name] = full_module
            self._check_import(full_module, node.lineno)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        base = node.module or ""
        for alias in node.names:
            full_module = f"{base}.{alias.name}" if base else alias.name
            local_name = alias.asname or alias.name
            self._import_aliases[local_name] = full_module
            self._check_import(full_module, node.lineno)
        self.generic_visit(node)

    def _check_import(self, module: str, lineno: int) -> None:
        for pattern_set in PYTHON_CRYPTO_PATTERNS:
            for target_module in pattern_set["import_modules"]:
                if target_module in module or module in target_module:
                    algo = pattern_set["algorithm"]
                    db_entry = LEGACY_CRYPTO_DB.get(algo, {})
                    snippet = self._get_line(lineno)
                    self.findings.append(
                        {
                            "finding_id": uuid.uuid4().hex[:8],
                            "line_number": lineno,
                            "code_snippet": snippet,
                            "algorithm_detected": algo,
                            "category": db_entry.get("category", "other"),
                            "severity": db_entry.get("severity", "HIGH"),
                            "cia_triad": db_entry.get("cia_impact", ["Confidentiality"]),
                            "confidence": 0.95,
                            "rationale": (
                                f"Import of '{module}' indicates usage of "
                                f"{algo}, which is quantum-vulnerable."
                            ),
                            "quantum_threat_level": db_entry.get(
                                "quantum_threat", ""
                            ),
                            "detection_method": "ast_import",
                        }
                    )
                    return  # one match per import is sufficient

    def visit_If(self, node: ast.If) -> None:
        """Skip statically unreachable branches (Stage 1 Dead-Code Filter)."""
        if isinstance(node.test, ast.Constant):
            if bool(node.test.value) is False:
                for stmt in node.orelse:
                    self.visit(stmt)
                return
            for stmt in node.body:
                self.visit(stmt)
            return
        self.generic_visit(node)

    def _visit_function_like(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        """Stop visiting statements after an unconditional return/raise."""
        for dec in node.decorator_list:
            self.visit(dec)
        for default in node.args.defaults:
            self.visit(default)
        for kw_default in node.args.kw_defaults:
            if kw_default is not None:
                self.visit(kw_default)
        for stmt in node.body:
            self.visit(stmt)
            if isinstance(stmt, (ast.Return, ast.Raise)):
                break

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function_like(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function_like(node)

    # ── Call-site tracking ───────────────────────────────────

    def visit_Call(self, node: ast.Call) -> None:
        call_str = self._reconstruct_call(node)
        if call_str:
            for pattern_set in PYTHON_CRYPTO_PATTERNS:
                for regex in pattern_set["function_calls"]:
                    if re.search(regex, call_str):
                        algo = pattern_set["algorithm"]
                        db_entry = LEGACY_CRYPTO_DB.get(algo, {})
                        snippet = self._get_line(node.lineno)
                        self.findings.append(
                            {
                                "finding_id": uuid.uuid4().hex[:8],
                                "line_number": node.lineno,
                                "code_snippet": snippet,
                                "algorithm_detected": algo,
                                "category": db_entry.get("category", "other"),
                                "severity": db_entry.get("severity", "HIGH"),
                                "cia_triad": db_entry.get("cia_impact", ["Confidentiality"]),
                                "confidence": 0.85,
                                "rationale": (
                                    f"Call to '{call_str}' matches {algo} "
                                    f"usage pattern."
                                ),
                                "quantum_threat_level": db_entry.get(
                                    "quantum_threat", ""
                                ),
                                "detection_method": "ast_call",
                            }
                        )
                        break  # one match per call
        self.generic_visit(node)

    # ── Helpers ──────────────────────────────────────────────

    def _reconstruct_call(self, node: ast.Call) -> str:
        """Best-effort reconstruction of a call expression as a string."""
        try:
            return ast.unparse(node)
        except Exception:
            return ""

    def _get_line(self, lineno: int) -> str:
        idx = lineno - 1
        if 0 <= idx < len(self.source_lines):
            return self.source_lines[idx].rstrip()
        return ""


def _scan_python(source_code: str, file_name: str) -> list[dict]:
    """Run AST scan on Python source code, falling back to regex only on SyntaxError."""
    lines = source_code.splitlines()
    findings: list[dict] = []

    # --- Phase 1: AST walk (ignores comments & dead-text false alarms) ---
    ast_valid = False
    try:
        tree = ast.parse(source_code, filename=file_name)
        visitor = _PythonCryptoVisitor(lines)
        visitor.visit(tree)
        findings.extend(visitor.findings)
        ast_valid = True
    except SyntaxError:
        ast_valid = False  # Fall through to regex-only fallback

    # --- Phase 2: Regex fallback (ONLY when AST parsing fails due to SyntaxError) ---
    if not ast_valid:
        for lineno, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue  # Never flag pure comments
            for pattern_set in PYTHON_CRYPTO_PATTERNS:
                for regex in pattern_set["function_calls"]:
                    if re.search(regex, line):
                        algo = pattern_set["algorithm"]
                        if any(
                            f["line_number"] == lineno
                            and f["algorithm_detected"] == algo
                            for f in findings
                        ):
                            continue
                        db_entry = LEGACY_CRYPTO_DB.get(algo, {})
                        findings.append(
                            {
                                "finding_id": uuid.uuid4().hex[:8],
                                "line_number": lineno,
                                "code_snippet": line.rstrip(),
                                "algorithm_detected": algo,
                                "category": db_entry.get("category", "other"),
                                "severity": db_entry.get("severity", "HIGH"),
                                "cia_triad": db_entry.get("cia_impact", ["Confidentiality"]),
                                "confidence": 0.70,
                                "rationale": (
                                    f"Regex match for {algo} on line {lineno}. "
                                    f"Lower confidence — verify manually."
                                ),
                                "quantum_threat_level": db_entry.get(
                                    "quantum_threat", ""
                                ),
                                "detection_method": "regex",
                            }
                        )

    # Enrich every finding with file metadata
    for f in findings:
        f["file_path"] = file_name
        f["language"] = "python"

    return findings


def _strip_java_comments_line(
    line: str, in_block_comment: bool
) -> tuple[str, bool]:
    """
    Lexically remove Java // line comments and /* ... */ block comments
    outside string/character literals so trailing inline comments never
    trigger false-positive cryptographic findings.
    """
    result: list[str] = []
    i = 0
    n = len(line)
    in_string = False
    in_char = False

    while i < n:
        ch = line[i]
        nxt = line[i + 1] if i + 1 < n else ""

        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue

        if in_string:
            result.append(ch)
            if ch == "\\" and i + 1 < n:
                result.append(nxt)
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue

        if in_char:
            result.append(ch)
            if ch == "\\" and i + 1 < n:
                result.append(nxt)
                i += 2
                continue
            if ch == "'":
                in_char = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            result.append(ch)
            i += 1
        elif ch == "'":
            in_char = True
            result.append(ch)
            i += 1
        elif ch == "/" and nxt == "/":
            break  # Remainder of line is a comment
        elif ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
        else:
            result.append(ch)
            i += 1

    return "".join(result), in_block_comment


def _scan_java(source_code: str, file_name: str) -> list[dict]:
    """Java DFA tokenizer + dead-code & comment pruner + JCA regex scan."""
    lines = source_code.splitlines()
    findings: list[dict] = []

    dfa_result = analyze_java_dfa(source_code)
    active_lines: dict[int, str] = dfa_result["active_lines"]

    for lineno in sorted(active_lines.keys()):
        active_code = active_lines[lineno]
        if not active_code.strip():
            continue
        raw_snippet = lines[lineno - 1].rstrip() if 0 <= lineno - 1 < len(lines) else active_code

        for pattern_set in JAVA_CRYPTO_PATTERNS:
            for regex in pattern_set["patterns"]:
                if re.search(regex, active_code):
                    algo = pattern_set["algorithm"]
                    if any(
                        f["line_number"] == lineno
                        and f["algorithm_detected"] == algo
                        for f in findings
                    ):
                        continue
                    db_entry = LEGACY_CRYPTO_DB.get(algo, {})
                    findings.append(
                        {
                            "finding_id": uuid.uuid4().hex[:8],
                            "file_path": file_name,
                            "language": "java",
                            "line_number": lineno,
                            "code_snippet": raw_snippet,
                            "algorithm_detected": algo,
                            "category": db_entry.get("category", "other"),
                            "severity": db_entry.get("severity", "HIGH"),
                            "cia_triad": db_entry.get("cia_impact", ["Confidentiality"]),
                            "confidence": 0.88,
                            "rationale": (
                                f"Java DFA + dead-code pruner matched {algo} "
                                f"on line {lineno}."
                            ),
                            "quantum_threat_level": db_entry.get(
                                "quantum_threat", ""
                            ),
                            "detection_method": "java_dfa_pruned",
                        }
                    )

    return findings


@tool
def code_scanner_tool(
    source_code: str,
    file_name: str,
    language: str = "python",
) -> str:
    """Scan source code for legacy cryptographic algorithms that are
    vulnerable to quantum computing attacks.

    Supports Python (AST + regex) and Java (regex). Returns a JSON
    array of findings, each containing the algorithm detected, line
    number, severity, confidence score, and quantum threat assessment.

    Args:
        source_code: The raw source code string to analyse.
        file_name: The filename for reporting (e.g. 'crypto_utils.py').
        language: Programming language — 'python' or 'java'.

    Returns:
        JSON string of a list of finding dictionaries.
    """
    language = language.lower().strip()

    if language == "python":
        findings = _scan_python(source_code, file_name)
    elif language == "java":
        findings = _scan_java(source_code, file_name)
    else:
        # Fallback: try Python first, then Java
        findings = _scan_python(source_code, file_name)
        if not findings:
            findings = _scan_java(source_code, file_name)

    # Sort by severity then line number
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
    findings.sort(
        key=lambda f: (severity_order.get(f.get("severity", "INFO"), 5), f.get("line_number", 0))
    )

    return json.dumps(findings, indent=2)


# ════════════════════════════════════════════════════════════════
# ░░░ TOOL 2 — PQC PATCH GENERATOR ░░░░░░░░░░░░░░░░░░░░░░░░░░░
# ════════════════════════════════════════════════════════════════

# ── Patch Templates ─────────────────────────────────────────────

_PYTHON_MLKEM_TEMPLATE = textwrap.dedent("""\
    # ┌──────────────────────────────────────────────────────────┐
    # │  PQC Migration: ML-KEM / Kyber512 (FIPS 203 / pqcrypto) │
    # │  Replaces: {original_algo}                               │
    # │  Generated by PQC Secure-Code Reviewer Agent             │
    # └──────────────────────────────────────────────────────────┘
    from pqcrypto.kem.kyber512 import generate_keypair, encrypt, decrypt

    def pqc_key_exchange():
        \"\"\"
        Perform post-quantum key encapsulation using Kyber512 (ML-KEM family,
        FIPS 203) via pqcrypto.kem.kyber512.

        Returns:
            tuple: (shared_secret_client, shared_secret_server, public_key, ciphertext)
        \"\"\"
        # --- Receiver: generate Kyber512 keypair ---
        public_key, secret_key = generate_keypair()

        # --- Sender: encapsulate shared secret ---
        ciphertext, shared_secret_server = encrypt(public_key)

        # --- Receiver: decapsulate to recover shared secret ---
        shared_secret_client = decrypt(secret_key, ciphertext)

        assert shared_secret_client == shared_secret_server, (
            "Key encapsulation mismatch — integrity failure"
        )

        return (
            shared_secret_client,
            shared_secret_server,
            public_key,
            ciphertext,
        )
""")

_PYTHON_MLDSA_TEMPLATE = textwrap.dedent("""\
    # ┌──────────────────────────────────────────────────────────┐
    # │  PQC Migration: ML-DSA-65 Digital Signature (FIPS 204)  │
    # │  Replaces: {original_algo}                               │
    # │  Generated by PQC Secure-Code Reviewer Agent             │
    # └──────────────────────────────────────────────────────────┘
    import oqs  # liboqs-python — Open Quantum Safe

    def pqc_sign(message: bytes) -> tuple[bytes, bytes, bytes]:
        \"\"\"
        Sign a message using ML-DSA-65 (Module-Lattice-Based Digital
        Signature Algorithm), standardised in FIPS 204.

        ML-DSA-65 provides NIST Security Level 3.

        Args:
            message: The byte-string message to sign.

        Returns:
            tuple: (signature, public_key, message) for verification.
        \"\"\"
        sig_algorithm = "ML-DSA-65"

        with oqs.Signature(sig_algorithm) as signer:
            public_key = signer.generate_keypair()
            signature = signer.sign(message)

        return signature, public_key, message


    def pqc_verify(
        message: bytes, signature: bytes, public_key: bytes
    ) -> bool:
        \"\"\"
        Verify an ML-DSA-65 signature.

        Args:
            message: The original message bytes.
            signature: The signature to verify.
            public_key: The signer's public key.

        Returns:
            bool: True if signature is valid, False otherwise.
        \"\"\"
        sig_algorithm = "ML-DSA-65"

        with oqs.Signature(sig_algorithm) as verifier:
            is_valid = verifier.verify(message, signature, public_key)

        return is_valid
""")

_PYTHON_AES256_TEMPLATE = textwrap.dedent("""\
    # ┌──────────────────────────────────────────────────────────┐
    # │  Quantum-Hardened: AES-256-GCM Authenticated Encryption │
    # │  Replaces: {original_algo}                               │
    # │  Generated by PQC Secure-Code Reviewer Agent             │
    # └──────────────────────────────────────────────────────────┘
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    def encrypt_aes256_gcm(
        plaintext: bytes, associated_data: bytes | None = None
    ) -> tuple[bytes, bytes, bytes]:
        \"\"\"
        Encrypt using AES-256-GCM (NIST SP 800-38D).

        AES-256 provides 128-bit quantum security under Grover's algorithm,
        meeting NIST's post-quantum symmetric recommendations.

        Args:
            plaintext: Data to encrypt.
            associated_data: Optional AAD for authenticated encryption.

        Returns:
            tuple: (ciphertext, nonce, key)
        \"\"\"
        key = AESGCM.generate_key(bit_length=256)
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data)
        return ciphertext, nonce, key


    def decrypt_aes256_gcm(
        ciphertext: bytes,
        nonce: bytes,
        key: bytes,
        associated_data: bytes | None = None,
    ) -> bytes:
        \"\"\"Decrypt AES-256-GCM ciphertext.\"\"\"
        aesgcm = AESGCM(key)
        return aesgcm.decrypt(nonce, ciphertext, associated_data)
""")

_PYTHON_SHA3_TEMPLATE = textwrap.dedent("""\
    # ┌──────────────────────────────────────────────────────────┐
    # │  Quantum-Hardened: SHA-3-256 Hashing (FIPS 202)         │
    # │  Replaces: {original_algo}                               │
    # │  Generated by PQC Secure-Code Reviewer Agent             │
    # └──────────────────────────────────────────────────────────┘
    import hashlib

    def hash_sha3_256(data: bytes) -> str:
        \"\"\"
        Compute SHA-3-256 digest.

        SHA-3 (Keccak) provides 128-bit quantum security against Grover's
        algorithm for preimage attacks, and is recommended by NIST for
        post-quantum hash function usage.

        Args:
            data: Bytes to hash.

        Returns:
            Hex-encoded digest string.
        \"\"\"
        return hashlib.sha3_256(data).hexdigest()
""")

_JAVA_MLKEM_TEMPLATE = textwrap.dedent("""\
    // ┌──────────────────────────────────────────────────────────┐
    // │  PQC Migration: ML-KEM-768 via Bouncy Castle (FIPS 203) │
    // │  Replaces: {original_algo}                               │
    // │  Generated by PQC Secure-Code Reviewer Agent             │
    // │  Provider: BouncyCastleProvider + BouncyCastlePQCProvider│
    // └──────────────────────────────────────────────────────────┘
    import java.security.KeyPair;
    import java.security.KeyPairGenerator;
    import java.security.Security;
    import java.util.Arrays;
    import javax.crypto.KEM;
    import org.bouncycastle.jcajce.spec.MLKEMParameterSpec;
    import org.bouncycastle.jce.provider.BouncyCastleProvider;
    import org.bouncycastle.pqc.jcajce.provider.BouncyCastlePQCProvider;

    public class PQCKeyExchange {{
        static {{
            Security.addProvider(new BouncyCastleProvider());
            Security.addProvider(new BouncyCastlePQCProvider());
        }}

        public static byte[][] performKeyEncapsulation() throws Exception {{
            // Generate ML-KEM-768 keypair via Bouncy Castle (NIST FIPS 203)
            KeyPairGenerator kpg = KeyPairGenerator.getInstance("ML-KEM", "BC");
            kpg.initialize(MLKEMParameterSpec.ml_kem_768);
            KeyPair keyPair = kpg.generateKeyPair();

            // Encapsulate shared secret
            KEM kem = KEM.getInstance("ML-KEM", "BC");
            KEM.Encapsulator encapsulator = kem.newEncapsulator(keyPair.getPublic());
            KEM.Encapsulated encapsulated = encapsulator.encapsulate();

            byte[] sharedSecretSender = encapsulated.key().getEncoded();
            byte[] ciphertext = encapsulated.encapsulation();

            // Decapsulate on receiver side
            KEM.Decapsulator decapsulator = kem.newDecapsulator(keyPair.getPrivate());
            byte[] sharedSecretReceiver = decapsulator.decapsulate(ciphertext).getEncoded();

            if (!Arrays.equals(sharedSecretSender, sharedSecretReceiver)) {{
                throw new IllegalStateException("Key encapsulation mismatch");
            }}
            return new byte[][]{{sharedSecretSender, ciphertext}};
        }}
    }}
""")

_JAVA_MLDSA_TEMPLATE = textwrap.dedent("""\
    // ┌──────────────────────────────────────────────────────────┐
    // │  PQC Migration: ML-DSA-65 via Bouncy Castle (FIPS 204)  │
    // │  Replaces: {original_algo}                               │
    // │  Generated by PQC Secure-Code Reviewer Agent             │
    // │  Provider: BouncyCastleProvider + BouncyCastlePQCProvider│
    // └──────────────────────────────────────────────────────────┘
    import java.security.KeyPair;
    import java.security.KeyPairGenerator;
    import java.security.Security;
    import java.security.Signature;
    import org.bouncycastle.jcajce.spec.MLDSAParameterSpec;
    import org.bouncycastle.jce.provider.BouncyCastleProvider;
    import org.bouncycastle.pqc.jcajce.provider.BouncyCastlePQCProvider;

    public class PQCDigitalSignature {{
        static {{
            Security.addProvider(new BouncyCastleProvider());
            Security.addProvider(new BouncyCastlePQCProvider());
        }}

        public static boolean signAndVerify(byte[] message) throws Exception {{
            // Generate ML-DSA-65 keypair via Bouncy Castle (NIST FIPS 204)
            KeyPairGenerator kpg = KeyPairGenerator.getInstance("ML-DSA", "BC");
            kpg.initialize(MLDSAParameterSpec.ml_dsa_65);
            KeyPair keyPair = kpg.generateKeyPair();

            // Sign
            Signature signer = Signature.getInstance("ML-DSA", "BC");
            signer.initSign(keyPair.getPrivate());
            signer.update(message);
            byte[] signature = signer.sign();

            // Verify
            Signature verifier = Signature.getInstance("ML-DSA", "BC");
            verifier.initVerify(keyPair.getPublic());
            verifier.update(message);
            return verifier.verify(signature);
        }}
    }}
""")

_JAVA_AES256_TEMPLATE = textwrap.dedent("""\
    // ┌──────────────────────────────────────────────────────────┐
    // │  Quantum-Hardened: AES-256-GCM via Bouncy Castle        │
    // │  Replaces: {original_algo}                               │
    // │  Generated by PQC Secure-Code Reviewer Agent             │
    // └──────────────────────────────────────────────────────────┘
    import java.security.SecureRandom;
    import java.security.Security;
    import javax.crypto.Cipher;
    import javax.crypto.KeyGenerator;
    import javax.crypto.SecretKey;
    import javax.crypto.spec.GCMParameterSpec;
    import org.bouncycastle.jce.provider.BouncyCastleProvider;
    import org.bouncycastle.pqc.jcajce.provider.BouncyCastlePQCProvider;

    public class PQCAuthenticatedAES {{
        static {{
            Security.addProvider(new BouncyCastleProvider());
            Security.addProvider(new BouncyCastlePQCProvider());
        }}

        public static byte[] encryptAes256Gcm(byte[] plaintext) throws Exception {{
            KeyGenerator keyGen = KeyGenerator.getInstance("AES", "BC");
            keyGen.init(256);
            SecretKey key = keyGen.generateKey();

            byte[] iv = new byte[12];
            new SecureRandom().nextBytes(iv);

            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding", "BC");
            cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
            return cipher.doFinal(plaintext);
        }}
    }}
""")

_JAVA_SHA3_TEMPLATE = textwrap.dedent("""\
    // ┌──────────────────────────────────────────────────────────┐
    // │  Quantum-Hardened: SHA3-256 via Bouncy Castle (FIPS 202)│
    // │  Replaces: {original_algo}                               │
    // │  Generated by PQC Secure-Code Reviewer Agent             │
    // └──────────────────────────────────────────────────────────┘
    import java.security.MessageDigest;
    import java.security.Security;
    import org.bouncycastle.jce.provider.BouncyCastleProvider;
    import org.bouncycastle.pqc.jcajce.provider.BouncyCastlePQCProvider;

    public class PQCQuantumSafeHash {{
        static {{
            Security.addProvider(new BouncyCastleProvider());
            Security.addProvider(new BouncyCastlePQCProvider());
        }}

        public static byte[] hashSha3_256(byte[] data) throws Exception {{
            MessageDigest md = MessageDigest.getInstance("SHA3-256", "BC");
            return md.digest(data);
        }}
    }}
""")


def _select_template(
    algorithm: str, category: str, language: str
) -> tuple[str, str, str]:
    """Return (template, pqc_algorithm, migration_notes) for the finding."""

    if language == "java":
        if category in ("key_exchange",):
            return (
                _JAVA_MLKEM_TEMPLATE,
                "ML-KEM-768",
                "Uses Bouncy Castle BCPQC/BC provider (MLKEMParameterSpec.ml_kem_768, FIPS 203). "
                "Add org.bouncycastle:bcprov-jdk18on:1.80 to Maven/Gradle pom.xml.",
            )
        elif category in ("digital_signature",):
            return (
                _JAVA_MLDSA_TEMPLATE,
                "ML-DSA-65",
                "Uses Bouncy Castle BCPQC/BC provider (MLDSAParameterSpec.ml_dsa_65, FIPS 204). "
                "ML-DSA-65 signatures are ~3,309 bytes; monitor packet/MTU limits.",
            )
        elif category in ("symmetric_encryption",):
            return (
                _JAVA_AES256_TEMPLATE,
                "AES-256-GCM",
                "Upgraded to 256-bit AES-GCM via Bouncy Castle (NIST SP 800-38D) providing "
                "128-bit quantum security against Grover's algorithm.",
            )
        elif category in ("hashing",):
            return (
                _JAVA_SHA3_TEMPLATE,
                "SHA-3-256",
                "Upgraded to SHA3-256 via Bouncy Castle (NIST FIPS 202) to resist collision "
                "attacks and provide 128-bit quantum preimage security.",
            )
        else:
            return (
                _JAVA_AES256_TEMPLATE,
                "AES-256-GCM",
                "Consult NIST SP 800-38D / FIPS 202 for quantum-safe migration.",
            )

    # Python templates
    if category in ("key_exchange",):
        return (
            _PYTHON_MLKEM_TEMPLATE,
            "ML-KEM / Kyber512 (pqcrypto.kem.kyber512)",
            "Uses pqcrypto.kem.kyber512 per Proposal spec (FIPS 203 ML-KEM / Kyber family). "
            "Requires `pqcrypto>=0.1.3` in requirements.txt (or liboqs-python ML-KEM-768).",
        )
    elif category in ("digital_signature",):
        return (
            _PYTHON_MLDSA_TEMPLATE,
            "ML-DSA-65",
            "Requires liboqs-python. ML-DSA-65 signatures are ~3.3 KB "
            "— larger than ECDSA. Evaluate bandwidth constraints. "
            "Consider composite signatures for backward compatibility.",
        )
    elif category in ("symmetric_encryption",):
        return (
            _PYTHON_AES256_TEMPLATE,
            "AES-256-GCM",
            "AES-256 is considered quantum-safe under Grover's algorithm "
            "(128-bit quantum security). Always use authenticated "
            "encryption (GCM/CCM) — never use ECB or CBC without HMAC.",
        )
    elif category in ("hashing",):
        return (
            _PYTHON_SHA3_TEMPLATE,
            "SHA-3-256",
            "SHA-3-256 provides 128-bit quantum security. For HMAC, use "
            "SHA-3 or SHA-512. Avoid MD5 and SHA-1 in all contexts.",
        )
    else:
        return (
            "# TODO: Manual review required — no automated template available.",
            "MANUAL_REVIEW",
            "This finding requires manual assessment for PQC migration.",
        )


def _extract_llm_text(raw_content: Any) -> str:
    """Normalize LangChain/Gemini response.content into plain text."""
    if isinstance(raw_content, list):
        parts: list[str] = []
        for item in raw_content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts).strip()
    return str(raw_content or "").strip()


def _extract_json_payload(text: str) -> Any:
    """Strip markdown code fences if present and parse JSON tolerating control newlines."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*\n?", "", cleaned)
    cleaned = re.sub(r"\n?```\s*$", "", cleaned).strip()
    try:
        return json.loads(cleaned, strict=False)
    except json.JSONDecodeError:
        m_arr = re.search(r"(\[.*\])", cleaned, flags=re.DOTALL)
        if m_arr:
            return json.loads(m_arr.group(1), strict=False)
        m_obj = re.search(r"(\{.*\})", cleaned, flags=re.DOTALL)
        if m_obj:
            return json.loads(m_obj.group(1), strict=False)
        raise


def _build_gemini_patch_llm():
    """Instantiate configured Gemini model (approved exception: gemini-3.5-flash-lite)."""
    load_dotenv(".env", override=False)
    provider = os.getenv("LLM_PROVIDER", "gemini").lower()
    model = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
        )
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model,
            temperature=temperature,
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        )
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            temperature=temperature,
            openai_api_key=os.getenv("OPENAI_API_KEY"),
        )
    raise ValueError(f"Unsupported LLM provider: {provider}")


def synthesize_patches_with_gemini(
    findings: list[dict[str, Any]],
    source_code: str = "",
    language: str = "python",
    file_name: str = "snippet",
    use_llm: bool = True,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """
    Stage 2 Primary AI Patch Synthesizer (Proposal O3 / Framework Stage 2):
    Invokes Gemini (`gemini-3.5-flash-lite`) to reason step-by-step and write
    drop-in PQC replacement code for each unique `(algorithm, category, language)`
    finding group, validating each against `PQCPatch`.

    Falls back to `_select_template()` ONLY if the LLM call fails, times out,
    or produces invalid/empty schema output, logging every fallback event.
    """
    fips_map = {
        "ML-KEM-768": "FIPS 203",
        "ML-KEM / Kyber512 (pqcrypto.kem.kyber512)": "FIPS 203",
        "ML-KEM-1024": "FIPS 203",
        "ML-DSA-65": "FIPS 204",
        "ML-DSA-87": "FIPS 204",
        "SLH-DSA": "FIPS 205",
        "AES-256-GCM": "NIST SP 800-38D",
        "SHA-3-256": "FIPS 202",
    }

    groups: dict[tuple[str, str, str], dict[str, Any]] = {}
    for f in findings:
        algo = f.get("algorithm_detected", "UNKNOWN")
        cat = f.get("category", "other")
        lang = (f.get("language") or language or "python").lower()
        key = (algo, cat, lang)
        if key not in groups:
            groups[key] = {
                "algorithm_detected": algo,
                "category": cat,
                "language": lang,
                "sample_snippet": f.get("code_snippet", ""),
                "target_pqc": LEGACY_CRYPTO_DB.get(algo, {}).get("pqc_replacement", "ML-KEM-768"),
                "fips_standard": LEGACY_CRYPTO_DB.get(algo, {}).get("fips_standard", "FIPS 203"),
            }

    llm_by_group: dict[tuple[str, str, str], dict[str, Any]] = {}
    synthesis_logs: list[dict[str, Any]] = []
    llm_error_reason = ""

    if use_llm and groups:
        try:
            llm = _build_gemini_patch_llm()
            group_list = list(groups.values())
            for start in range(0, len(group_list), 6):
                chunk = group_list[start:start + 6]
                prompt_text = PATCH_SYNTHESIS_PROMPT.format(
                    groups_json=json.dumps(chunk, indent=2),
                    language=(language or "python").lower(),
                    file_name=file_name,
                    source_excerpt=(source_code or "")[:3500],
                )
                resp = llm.invoke(
                    [
                        SystemMessage(content=SYSTEM_PROMPT),
                        HumanMessage(content=prompt_text),
                    ]
                )
                raw_text = _extract_llm_text(resp.content)
                parsed = _extract_json_payload(raw_text)
                if isinstance(parsed, dict) and "patches" in parsed:
                    parsed = parsed["patches"]
                if not isinstance(parsed, list):
                    raise ValueError("Gemini patch synthesis did not return a JSON array")

                for item in parsed:
                    if not isinstance(item, dict):
                        continue
                    algo = str(item.get("algorithm_detected", "")).strip()
                    cat = str(item.get("category", "")).strip()
                    code = str(item.get("patched_code", "")).strip()
                    pqc_algo = str(item.get("pqc_algorithm", "")).strip()
                    if not code or not pqc_algo:
                        continue
                    # Strip accidental fences if Gemini wrapped patched_code
                    code = re.sub(r"^```[a-zA-Z0-9_-]*\s*\n?", "", code)
                    code = re.sub(r"\n?```\s*$", "", code).strip()
                    matched_keys = [
                        g_key for g_key in groups
                        if g_key[0].upper() == algo.upper() and (not cat or g_key[1] == cat)
                    ]
                    if not matched_keys:
                        matched_keys = [
                            g_key for g_key in groups
                            if g_key[0].upper() == algo.upper() and g_key not in llm_by_group
                        ]
                    for g_key in matched_keys:
                        llm_by_group[g_key] = {
                            "patched_code": code,
                            "pqc_algorithm": pqc_algo,
                            "fips_standard": str(
                                item.get("fips_standard")
                                or fips_map.get(pqc_algo, groups[g_key]["fips_standard"])
                            ),
                            "migration_notes": str(item.get("migration_notes", "")).strip()
                            or "Synthesized by Stage 2 Gemini LLM.",
                            "reasoning_steps": str(item.get("reasoning_steps", "")).strip(),
                        }
            if llm_by_group:
                synthesis_logs.append(
                    {
                        "event": "PATCH_SYNTHESIS_LLM",
                        "model": os.getenv("LLM_MODEL", "gemini-3.5-flash-lite"),
                        "groups_synthesized": len(llm_by_group),
                        "groups_total": len(groups),
                    }
                )
            else:
                llm_error_reason = "Gemini returned empty/unmatched patch schema"
        except Exception as exc:
            llm_error_reason = f"{type(exc).__name__}: {str(exc)[:220]}"
            logger.warning("Gemini patch synthesis failed; falling back to template: %s", llm_error_reason)
    elif not use_llm:
        llm_error_reason = "use_llm=False (explicit deterministic benchmark invocation)"

    if len(llm_by_group) < len(groups):
        synthesis_logs.append(
            {
                "event": "PATCH_SYNTHESIS_FALLBACK",
                "reason": llm_error_reason or "Missing LLM group output — using deterministic template fallback",
                "fallback_groups": [
                    f"{k[0]}/{k[1]} ({k[2]})" for k in groups if k not in llm_by_group
                ],
            }
        )

    patches: list[dict[str, Any]] = []
    for idx, finding in enumerate(findings):
        algo = finding.get("algorithm_detected", "UNKNOWN")
        category = finding.get("category", "other")
        lang = (finding.get("language") or language or "python").lower()
        key = (algo, category, lang)
        finding_id = finding.get("finding_id") or f"finding_{idx}"
        orig_snippet = finding.get("code_snippet") or f"{algo} ({category})"

        if key in llm_by_group:
            src = llm_by_group[key]
            candidate = {
                "patch_id": uuid.uuid4().hex[:8],
                "finding_id": finding_id,
                "finding_index": idx,
                "line_number": finding.get("line_number", 0),
                "original_algorithm": algo,
                "original_snippet": orig_snippet,
                "original_code": orig_snippet,
                "patched_code": src["patched_code"],
                "pqc_algorithm": src["pqc_algorithm"],
                "target_pqc": src["pqc_algorithm"],
                "fips_standard": src["fips_standard"],
                "migration_notes": src["migration_notes"],
                "explanation": src["migration_notes"],
                "reasoning_steps": src.get("reasoning_steps", ""),
                "synthesis_source": "gemini_llm",
                "confidence": finding.get("confidence", 0.9),
                "is_hybrid": False,
            }
            try:
                PQCPatch.model_validate(candidate)
                patches.append(candidate)
                continue
            except Exception as schema_exc:
                synthesis_logs.append(
                    {
                        "event": "PATCH_SYNTHESIS_FALLBACK",
                        "reason": f"PQCPatch schema error on LLM output: {schema_exc}",
                        "finding_id": finding_id,
                    }
                )

        # Deterministic template fallback ONLY when LLM fails/invalid
        template, pqc_algo, notes = _select_template(algo, category, lang)
        fips_std = LEGACY_CRYPTO_DB.get(algo, {}).get(
            "fips_standard", fips_map.get(pqc_algo, "NIST PQC")
        )
        rendered_patch = template.format(original_algo=algo)
        fallback_obj = {
            "patch_id": uuid.uuid4().hex[:8],
            "finding_id": finding_id,
            "finding_index": idx,
            "line_number": finding.get("line_number", 0),
            "original_algorithm": algo,
            "original_snippet": orig_snippet,
            "original_code": orig_snippet,
            "patched_code": rendered_patch,
            "pqc_algorithm": pqc_algo,
            "target_pqc": pqc_algo,
            "fips_standard": fips_std,
            "migration_notes": notes,
            "explanation": notes,
            "reasoning_steps": "",
            "synthesis_source": "deterministic_template_fallback",
            "fallback_reason": llm_error_reason or "LLM schema/invocation fallback",
            "confidence": finding.get("confidence", 0.9),
            "is_hybrid": False,
        }
        PQCPatch.model_validate(fallback_obj)
        patches.append(fallback_obj)

    return patches, synthesis_logs


@tool
def pqc_patch_generator_tool(
    findings_json: str,
    source_code: str = "",
    language: str = "python",
    use_llm: bool = True,
) -> str:
    """Generate quantum-safe code patches for detected legacy crypto findings.

    Primary path invokes Gemini (`gemini-3.5-flash-lite`) via
    `synthesize_patches_with_gemini` to perform reasoning and synthesize
    replacement code, validating against `PQCPatch`. Deterministic templates
    are used strictly as a logged fallback if LLM synthesis fails.
    """
    try:
        findings: list[dict] = json.loads(findings_json)
    except json.JSONDecodeError:
        return json.dumps([{"error": "Invalid JSON input to patch generator"}])

    patches, _logs = synthesize_patches_with_gemini(
        findings=findings,
        source_code=source_code,
        language=language,
        use_llm=use_llm,
    )
    return json.dumps(patches, indent=2)


# ════════════════════════════════════════════════════════════════
# ░░░ TOOL REGISTRY ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
# ════════════════════════════════════════════════════════════════

ALL_TOOLS = [code_scanner_tool, pqc_patch_generator_tool]
