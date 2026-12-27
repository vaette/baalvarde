"""Sign and print one plain-text VAETTE-VARSEL line (BRIDGE.md v1).

The sender half of the bridge. The printed line is exactly the text that
will be broadcast on a public mesh channel; forwarding it into a real
Meshtastic node (serial or TCP) is issue #4.

Run from the repository root with the reference implementation on the
import path, for example:

    PYTHONPATH=ref python -m bridge.bridge_out --area u4pp --event DRONE_RF --conf 70
"""

from __future__ import annotations

import argparse
import base64
import time

from baalvarde.keys import fingerprint_of, new_signing_key
from baalvarde.packet import TYPE_ALERT

PREFIX = "VAETTE-VARSEL"
VERSION_TOKEN = "v1"
TYPES = {1: "ALERT", 2: "CLEAR", 3: "TEST"}
EVENTS = {
    1: "DRONE_RF",
    2: "DRONE_RID",
    3: "RF_UNKNOWN",
    4: "IMSI_CATCHER",
    5: "SURVEILLANCE_RF",
    6: "TRACKER",
    0: "TEST",
}


def canonical_line(type_name, event_name, area, ts, conf, fp_hex):
    """Fields 1-8 of BRIDGE.md, joined with single spaces."""
    return " ".join(
        [PREFIX, VERSION_TOKEN, type_name, event_name, area, str(ts), str(conf), fp_hex]
    )


def bridge_message(signing_key, type_id, event_id, area, conf, ts=None):
    """The complete bridge line: canonical string plus base64url signature."""
    public_key = bytes(signing_key.verify_key)
    fp_hex = fingerprint_of(public_key).hex()
    ts = int(time.time()) if ts is None else ts
    line = canonical_line(TYPES[type_id], EVENTS[event_id], area, ts, conf, fp_hex)
    signature = signing_key.sign(line.encode("utf-8")).signature
    sig_b64 = base64.urlsafe_b64encode(signature).rstrip(b"=").decode("ascii")
    return line + " " + sig_b64


def main():
    parser = argparse.ArgumentParser(
        description="Emit one signed VAETTE-VARSEL line (BRIDGE.md v1)."
    )
    parser.add_argument("--area", default="u4pp", help="coarse geohash, 4-6 chars")
    parser.add_argument(
        "--event", default="DRONE_RF", choices=sorted(set(EVENTS.values()))
    )
    parser.add_argument("--conf", type=int, default=70, help="confidence 0-100")
    args = parser.parse_args()
    event_id = {name: id_ for id_, name in EVENTS.items()}[args.event]
    key = new_signing_key()
    print(bridge_message(key, TYPE_ALERT, event_id, args.area, args.conf))
    print("NOTE: the signing key above is ephemeral; persistent key storage is issue #3.")


if __name__ == "__main__":
    main()
