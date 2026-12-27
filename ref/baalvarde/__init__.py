"""Bålvarde BV1 reference implementation (v0.1, reviewed in issue #1).

Executable form of ../SPEC.md. Fields and semantics are settled; test vectors
(issue #2) will pin the exact bytes.
"""

from .keys import KeyDirectory, fingerprint_of, new_signing_key
from .packet import (
    EVENT_DRONE_RF,
    EVENT_DRONE_RID,
    EVENT_IMSI_CATCHER,
    EVENT_SURVEILLANCE_RF,
    EVENT_TEST,
    EVENT_TRACKER,
    EVENT_UNKNOWN_RF,
    TYPE_ALERT,
    TYPE_ALL_CLEAR,
    TYPE_HEARTBEAT,
    BaalvardeError,
    Packet,
    decode,
    new_nonce,
)

__all__ = [
    "KeyDirectory",
    "fingerprint_of",
    "new_signing_key",
    "EVENT_DRONE_RF",
    "EVENT_DRONE_RID",
    "EVENT_IMSI_CATCHER",
    "EVENT_SURVEILLANCE_RF",
    "EVENT_TEST",
    "EVENT_TRACKER",
    "EVENT_UNKNOWN_RF",
    "TYPE_ALERT",
    "TYPE_ALL_CLEAR",
    "TYPE_HEARTBEAT",
    "BaalvardeError",
    "Packet",
    "decode",
    "new_nonce",
]
