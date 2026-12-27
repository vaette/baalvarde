"""Ed25519 keys, fingerprints, and a small trust-on-first-use directory."""

from __future__ import annotations

import hashlib

from nacl.signing import SigningKey


def new_signing_key(seed: bytes | None = None) -> SigningKey:
    """Generate a signing key, or derive a deterministic one from a seed.

    Deterministic seeds are for tests; real devices generate randomly.
    Persistent key storage is issue #3.
    """
    return SigningKey(seed) if seed is not None else SigningKey.generate()


def fingerprint_of(public_key: bytes) -> bytes:
    """SHA-256(public key), first 16 bytes (128-bit). See SPEC.md section 3.2.

    The length is deliberate: trust in the network outranks airtime, so both
    accidental collisions and deliberate fingerprint impersonation must be
    computationally infeasible (issue #1).
    """
    return hashlib.sha256(public_key).digest()[:16]


def sign_bytes(signing_key: SigningKey, data: bytes) -> bytes:
    return signing_key.sign(data).signature


def verify_bytes(public_key: bytes, data: bytes, signature: bytes) -> bool:
    from nacl.exceptions import BadSignatureError
    from nacl.signing import VerifyKey

    try:
        VerifyKey(public_key).verify(data, signature)
        return True
    except (BadSignatureError, ValueError):
        return False


class KeyDirectory:
    """Trust-on-first-use registry of public keys by fingerprint.

    The first time a fingerprint is seen, the key is remembered and pinned
    (SPEC.md section 3.2). Rotation is TODO (ADR-0003).
    """

    def __init__(self):
        self._by_fp: dict[bytes, bytes] = {}

    def register(self, public_key: bytes) -> bytes:
        """Pin a key and return its fingerprint. Refuses collisions."""
        fp = fingerprint_of(public_key)
        known = self._by_fp.get(fp)
        if known is not None and known != public_key:
            raise ValueError("fingerprint collision; refusing to overwrite a pinned key")
        self._by_fp[fp] = public_key
        return fp

    def get(self, fp: bytes) -> bytes | None:
        return self._by_fp.get(fp)
