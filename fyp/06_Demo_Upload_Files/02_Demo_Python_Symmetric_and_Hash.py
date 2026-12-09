"""
02_Demo_Python_Symmetric_and_Hash.py
FYP Demo Upload File 2 — Weak Symmetric Ciphers & Broken Hash Functions
Demonstrates Grover's Algorithm & Classical Targets: DES, 3DES, Blowfish, RC4, MD5, SHA-1, AES-128.
"""

import hashlib
import os
from Crypto.Cipher import ARC4, Blowfish, DES, DES3
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def encrypt_des_legacy(key: bytes, data: bytes) -> bytes:
    """Broken 56-bit DES cipher (Target: AES-256-GCM / NIST SP 800-38D)."""
    cipher = DES.new(key, DES.MODE_ECB)
    return cipher.encrypt(data)


def encrypt_3des_legacy(key: bytes, data: bytes) -> bytes:
    """Deprecated Triple-DES cipher (Target: AES-256-GCM / NIST SP 800-38D)."""
    cipher = DES3.new(key, DES3.MODE_ECB)
    return cipher.encrypt(data)


def encrypt_blowfish_legacy(key: bytes, data: bytes) -> bytes:
    """Deprecated 64-bit block Blowfish cipher (Target: AES-256-GCM)."""
    cipher = Blowfish.new(key, Blowfish.MODE_ECB)
    return cipher.encrypt(data)


def encrypt_rc4_stream(key: bytes, data: bytes) -> bytes:
    """Broken RC4 stream cipher (Target: AES-256-GCM)."""
    cipher = ARC4.new(key)
    return cipher.encrypt(data)


def encrypt_aes128_cbc(key_16_bytes: bytes, data: bytes) -> bytes:
    """AES-128 reduced to 64-bit quantum security under Grover's (Target: AES-256-GCM)."""
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key_16_bytes), modes.CBC(iv))
    enc = cipher.encryptor()
    return iv + enc.update(data) + enc.finalize()


def compute_legacy_digests(payload: bytes) -> tuple[str, str]:
    """Collision-broken MD5 & SHA-1 hashes (Target: SHA-3-256 / FIPS 202)."""
    md5_hex = hashlib.md5(payload).hexdigest()
    sha1_hex = hashlib.sha1(payload).hexdigest()
    return md5_hex, sha1_hex
