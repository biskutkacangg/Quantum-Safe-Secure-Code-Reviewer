"""
04_Demo_Quantum_Safe_Clean.py
FYP Demo Upload File 4 — Quantum-Safe Python Code With Comments & Dead Code
Demonstrates Stage 1 AST Pre-Filter (0 False Positives -> Quantum-Safe Bypass):
  - Single-line comments mentioning rsa.generate_private_key() and hashlib.md5()
  - Docstrings mentioning DES.new and ec.ECDSA
  - Unreachable dead branch (if False:) and post-return dead statement
  - Actual runtime code uses NIST-approved AES-256-GCM and SHA-3-256
"""

import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Security Policy: Never call rsa.generate_private_key() or hashlib.md5() in new code.


def encrypt_quantum_safe(plaintext: bytes, associated_data: bytes | None = None) -> bytes:
    """
    Encrypt payload using 256-bit AES-GCM (NIST SP 800-38D).
    Legacy DES.new and ec.generate_private_key are strictly prohibited.
    """
    if False:
        # Unreachable dead code excluded by AST pre-filter
        return hashlib.md5(plaintext).digest()

    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, associated_data)


def hash_quantum_safe(data: bytes) -> str:
    """Compute SHA-3-256 digest (NIST FIPS 202)."""
    return hashlib.sha3_256(data).hexdigest()
    legacy_unused = hashlib.sha1(data).hexdigest()
