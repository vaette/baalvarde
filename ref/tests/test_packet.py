"""BV1 round-trip, tamper, determinism and replay tests.

Run from the repository root:  python -m pytest
"""

import time

import cbor2
import pytest

from baalvarde.keys import KeyDirectory, fingerprint_of, new_signing_key
from baalvarde.packet import (
    EVENT_DRONE_RF,
    EVENT_IMSI_CATCHER,
    EVENT_SURVEILLANCE_RF,
    EVENT_TRACKER,
    FINGERPRINT_LEN,
    TYPE_ALERT,
    BaalvardeError,
    Packet,
    decode,
    new_nonce,
)


def make_packet(signing_key, **overrides):
    packet = Packet(
        type=TYPE_ALERT,
        event=EVENT_DRONE_RF,
        area="u4pp",
        ts=int(time.time()),
        conf=70,
        nonce=new_nonce(),
        fp=b"",
        sig=b"",
    ).sign_with(signing_key)
    for key, value in overrides.items():
        setattr(packet, key, value)
    return packet


def test_roundtrip_and_verify():
    key = new_signing_key()
    public_key = bytes(key.verify_key)
    decoded = decode(make_packet(key).encode())
    assert decoded.verify_with(public_key)


def test_tampered_packet_does_not_verify():
    key = new_signing_key()
    public_key = bytes(key.verify_key)
    tampered = cbor2.loads(make_packet(key).encode())
    tampered[6] = 99  # inflate the confidence after signing
    decoded = decode(cbor2.dumps(tampered, canonical=True))
    assert not decoded.verify_with(public_key)


def test_encoding_is_deterministic():
    key = new_signing_key()
    packet = make_packet(key)
    assert packet.encode() == packet.encode()
    assert packet.unsigned_cbor() == packet.unsigned_cbor()


def test_bad_geohash_is_rejected():
    key = new_signing_key()
    with pytest.raises(BaalvardeError):
        make_packet(key, area="u").encode()


def test_stale_packet_is_rejected():
    key = new_signing_key()
    now = int(time.time())
    stale = make_packet(key, ts=now - 3600)
    with pytest.raises(BaalvardeError):
        decode(stale.encode(), now=now)


def test_surveillance_event_classes_roundtrip():
    key = new_signing_key()
    public_key = bytes(key.verify_key)
    for event in (EVENT_IMSI_CATCHER, EVENT_SURVEILLANCE_RF, EVENT_TRACKER):
        decoded = decode(make_packet(key, event=event).encode())
        assert decoded.event == event
        assert decoded.verify_with(public_key)


def test_unassigned_event_class_is_rejected():
    key = new_signing_key()
    with pytest.raises(BaalvardeError):
        make_packet(key, event=7).encode()


def test_fingerprint_is_128_bit():
    key = new_signing_key()
    packet = make_packet(key)
    assert len(packet.fp) == FINGERPRINT_LEN == 16
    assert packet.fp == fingerprint_of(bytes(key.verify_key))


def test_key_directory_pins_fingerprints():
    directory = KeyDirectory()
    key = new_signing_key()
    public_key = bytes(key.verify_key)
    fp = directory.register(public_key)
    assert fp == fingerprint_of(public_key)
    assert directory.get(fp) == public_key
