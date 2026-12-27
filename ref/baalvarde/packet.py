"""Bålvarde BV1 packet: check, encode, sign, decode, verify.

Executable form of ../SPEC.md v0.1 (reviewed, issue #1). Deterministic CBOR plus Ed25519.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass

import cbor2

from .keys import fingerprint_of, sign_bytes, verify_bytes

VERSION = 1

TYPE_ALERT = 1
TYPE_ALL_CLEAR = 2
TYPE_HEARTBEAT = 3

EVENT_TEST = 0
EVENT_DRONE_RF = 1
EVENT_DRONE_RID = 2
EVENT_UNKNOWN_RF = 3
EVENT_IMSI_CATCHER = 4
EVENT_SURVEILLANCE_RF = 5
EVENT_TRACKER = 6

# Event class values 7 and above are unassigned (SPEC.md section 3).
VALID_EVENTS = (
    EVENT_TEST,
    EVENT_DRONE_RF,
    EVENT_DRONE_RID,
    EVENT_UNKNOWN_RF,
    EVENT_IMSI_CATCHER,
    EVENT_SURVEILLANCE_RF,
    EVENT_TRACKER,
)

GEOHASH_ALPHABET = "0123456789bcdefghjkmnpqrstuvwxyz"
MIN_GEOHASH = 4
MAX_GEOHASH = 6

# 128-bit fingerprint: trust in the network outranks airtime (SPEC.md 3.2).
FINGERPRINT_LEN = 16

PAST_WINDOW_S = 600
FUTURE_WINDOW_S = 300


class BaalvardeError(ValueError):
    """Raised when a packet violates the Bålvarde rules."""


@dataclass
class Packet:
    type: int
    event: int
    area: str
    ts: int
    conf: int
    nonce: int
    fp: bytes
    sig: bytes = b""

    def check(self) -> None:
        """Validate fields per SPEC.md section 3.3. Raises BaalvardeError."""
        if self.type not in (TYPE_ALERT, TYPE_ALL_CLEAR, TYPE_HEARTBEAT):
            raise BaalvardeError("unknown type")
        if self.event not in VALID_EVENTS:
            raise BaalvardeError("unknown event class")
        if not (MIN_GEOHASH <= len(self.area) <= MAX_GEOHASH):
            raise BaalvardeError("area must be a 4-6 character geohash")
        if any(c not in GEOHASH_ALPHABET for c in self.area):
            raise BaalvardeError("area contains characters outside the geohash alphabet")
        if not (0 <= self.conf <= 100):
            raise BaalvardeError("conf must be 0-100")
        if not (0 <= self.nonce < 2**32):
            raise BaalvardeError("nonce must be a uint32")
        if len(self.fp) != FINGERPRINT_LEN:
            raise BaalvardeError("fingerprint must be 16 bytes")
        if self.sig and len(self.sig) != 64:
            raise BaalvardeError("signature must be 64 bytes")

    def unsigned_cbor(self) -> bytes:
        """Deterministic CBOR of this packet without the signature (SPEC.md 3.1)."""
        return cbor2.dumps(
            {
                1: VERSION,
                2: self.type,
                3: self.event,
                4: self.area,
                5: self.ts,
                6: self.conf,
                7: self.nonce,
                8: self.fp,
            },
            canonical=True,
        )

    def encode(self) -> bytes:
        """Deterministic CBOR of the full signed packet."""
        self.check()
        return cbor2.dumps(
            {
                1: VERSION,
                2: self.type,
                3: self.event,
                4: self.area,
                5: self.ts,
                6: self.conf,
                7: self.nonce,
                8: self.fp,
                9: self.sig,
            },
            canonical=True,
        )

    def sign_with(self, signing_key) -> "Packet":
        """Fill fp and sig from a nacl SigningKey and return self."""
        public_key = bytes(signing_key.verify_key)
        self.fp = fingerprint_of(public_key)
        self.sig = sign_bytes(signing_key, self.unsigned_cbor())
        self.check()
        return self

    def verify_with(self, public_key: bytes) -> bool:
        """True if fp matches the key and the signature verifies (SPEC.md 3.1)."""
        if len(self.fp) != FINGERPRINT_LEN or len(self.sig) != 64:
            return False
        if fingerprint_of(public_key) != self.fp:
            return False
        return verify_bytes(public_key, self.unsigned_cbor(), self.sig)


def new_nonce() -> int:
    """A random uint32 nonce, per SPEC.md section 3."""
    return int.from_bytes(os.urandom(4), "big")


def decode(raw: bytes, *, now: int | None = None) -> Packet:
    """Decode CBOR bytes into a Packet and enforce the validation rules.

    now is the receiver clock in unix seconds; defaults to real time.
    Raises BaalvardeError on any rule violation.
    """
    obj = cbor2.loads(raw)
    if not isinstance(obj, dict):
        raise BaalvardeError("packet must be a CBOR map")
    if obj.get(1) != VERSION:
        raise BaalvardeError("unsupported bv version")
    if now is None:
        now = int(time.time())
    packet = Packet(
        type=obj[2],
        event=obj[3],
        area=obj[4],
        ts=obj[5],
        conf=obj[6],
        nonce=obj[7],
        fp=obj[8],
        sig=obj.get(9, b""),
    )
    packet.check()
    if packet.ts < now - PAST_WINDOW_S:
        raise BaalvardeError("stale packet (possible replay)")
    if packet.ts > now + FUTURE_WINDOW_S:
        raise BaalvardeError("packet from the future (clock skew)")
    return packet
