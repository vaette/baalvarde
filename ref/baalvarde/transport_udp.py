"""A fake radio: UDP multicast on the local host, for tests and demos.

No LoRa hardware is needed: two processes on one laptop can rehearse the
whole flow (encode, sign, relay, verify) over this transport. Swap it for a
real LoRa transport once the Vættelys firmware exists (SPEC.md section 4).
"""

from __future__ import annotations

import socket
import threading
import time

from .packet import BaalvardeError, Packet, decode

GROUP = "239.1.66.1"
PORT = 4161


class DedupCache:
    """Remembers (fingerprint, nonce) pairs, per SPEC.md section 3.3."""

    def __init__(self, max_age_s: float = 600.0):
        self._seen: dict[tuple[bytes, int], float] = {}
        self._max_age_s = max_age_s
        self._lock = threading.Lock()

    def fresh(self, packet: Packet) -> bool:
        key = (packet.fp, packet.nonce)
        now = time.monotonic()
        with self._lock:
            for stale in [k for k, t in self._seen.items() if t <= now - self._max_age_s]:
                del self._seen[stale]
            if key in self._seen:
                return False
            self._seen[key] = now
            return True


class RateLimiter:
    """Sender-side caps from CITIZEN.md: 1 alert per event class per 300 s."""

    def __init__(self, min_interval_s: float = 300.0):
        self._min_interval_s = min_interval_s
        self._last: dict[tuple[int, int], float] = {}

    def allow(self, packet_type: int, event: int) -> bool:
        key = (packet_type, event)
        now = time.monotonic()
        if now - self._last.get(key, float("-inf")) < self._min_interval_s:
            return False
        self._last[key] = now
        return True


class UdpTransport:
    """Sends and receives BV1 packets over UDP multicast on the local host."""

    def __init__(self, group: str = GROUP, port: int = PORT):
        self._dest = (group, port)
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 0)  # loopback only
        sock.bind(("", port))
        self._sock = sock
        self._dedup = DedupCache()
        self._running = False

    def send(self, packet: Packet) -> None:
        self._sock.sendto(packet.encode(), self._dest)

    def listen(self, callback, key_directory) -> None:
        """Start a daemon thread: decode, dedup, verify, then callback(packet).

        Packets from senders not pinned in key_directory are ignored, per the
        BRIDGE.md receiving rules. Malformed foreign datagrams are dropped.
        TODO: the TOFU pinning policy (issue #3) will decide what first-seen
        means here; today unknown fingerprints are simply not trusted.
        """

        def loop():
            self._running = True
            while self._running:
                data, _addr = self._sock.recvfrom(1024)
                try:
                    packet = decode(data)
                except (BaalvardeError, ValueError):
                    continue  # malformed or foreign traffic: ignore
                if not self._dedup.fresh(packet):
                    continue
                public_key = key_directory.get(packet.fp)
                if public_key is None or not packet.verify_with(public_key):
                    continue
                callback(packet)

        threading.Thread(target=loop, daemon=True).start()

    def close(self) -> None:
        self._running = False
        self._sock.close()
