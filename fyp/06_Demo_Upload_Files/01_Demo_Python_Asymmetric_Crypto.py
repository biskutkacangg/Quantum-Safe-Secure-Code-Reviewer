"""
01_Demo_Python_Asymmetric_Crypto.py
FYP Demo Upload File 1 — Quantum-Vulnerable Python Asymmetric Cryptography
Demonstrates Shor's Algorithm targets: RSA, DH, ECDH, ECDSA, and EdDSA.
"""

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import dh, ec, ed25519, rsa


def create_rsa_session_key():
    """Legacy RSA-2048 key generation (Target: ML-KEM-768 / FIPS 203)."""
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key


def create_dh_parameters():
    """Legacy Diffie-Hellman key exchange (Target: ML-KEM-768 / FIPS 203)."""
    return dh.generate_parameters(generator=2, key_size=2048)


def derive_ecdh_shared_secret(peer_public_key):
    """Legacy ECDH key agreement (Target: ML-KEM-768 / FIPS 203)."""
    priv = ec.generate_private_key(ec.SECP256R1())
    return priv.exchange(ec.ECDH(), peer_public_key)


def sign_ecdsa_payload(message: bytes) -> bytes:
    """Legacy ECDSA signature (Target: ML-DSA-65 / FIPS 204)."""
    signing_key = ec.generate_private_key(ec.SECP256R1())
    return signing_key.sign(message, ec.ECDSA(hashes.SHA256()))


def sign_ed25519_token(token: bytes) -> bytes:
    """Legacy Ed25519 / EdDSA signature (Target: ML-DSA-65 / FIPS 204)."""
    signer = ed25519.Ed25519PrivateKey.generate()
    return signer.sign(token)
