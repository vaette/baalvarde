"""Verify incoming VAETTE-VARSEL lines (BRIDGE.md v1).

The receiver half of the bridge. Reads lines from stdin, verifies each
against a KeyDirectory (trust on first use), and prints the verdict a
Vættelys would act on: verified lines may raise local alerts; unverified
lines are ignored, per the BRIDGE.md receiving rules.

Reading lines from a live Meshtastic node (serial or TCP) is issue #4.

Run from the repository root, for example:

    PYTHONPATH=ref python -m bridge.bridge_in < messages.txt
"""

from __future__ import annotations

import base64
import sys

from baalvarde.keys import KeyDirectory

PREFIX = "VAETTE-VARSEL"
VERSION_TOKEN = "v1"
TYPES = {"ALERT": 1, "CLEAR": 2, "TEST": 3}
EVENTS = {
    "DRONE_RF": 1,
    "DRONE_RID": 2,
    "RF_UNKNOWN": 3,
    "IMSI_CATCHER": 4,
    "SURVEILLANCE_RF": 5,
    "TRACKER": 6,
    "TEST": 0,
}


def parse(line):
    """Split a bridge line into (canonical, signature), or None if malformed."""
    parts = line.strip().split()
    if len(parts) != 9 or parts[0] != PREFIX or parts[1] != VERSION_TOKEN:
        return None
    if parts[2] not in TYPES or parts[3] not in EVENTS:
        return None
    sig_b64 = parts[8]
    if len(sig_b64) != 86:
        return None
    try:
        signature = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
    except Exception:
        return None
    if len(signature) != 64:
        return None
    return " ".join(parts[:8]), signature


def verify_line(line, directory):
    """Return (status, canonical) for one bridge line."""
    parsed = parse(line)
    if parsed is None:
        return "MALFORMED", None
    canonical, signature = parsed
    fp = bytes.fromhex(canonical.split()[-1])
    public_key = directory.get(fp)
    if public_key is None:
        return "UNKNOWN SENDER (ignored)", None
    try:
        from nacl.signing import VerifyKey

        VerifyKey(public_key).verify(canonical.encode("utf-8"), signature)
    except Exception:
        return "BAD SIGNATURE (ignored)", None
    return "VERIFIED", canonical


def main():
    directory = KeyDirectory()
    for line in sys.stdin:
        status, canonical = verify_line(line, directory)
        print(status, canonical if canonical else line.strip())


if __name__ == "__main__":
    main()
