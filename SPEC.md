# Bålvarde Wire Format BV1

Version 0.1 — **REVIEWED** (issue #1). Fields and semantics are settled; the test vectors (issue #2) will pin the exact bytes.

## 1. Design goals

1. **Fits LoRa airtime.** A signed alert must be a few dozen bytes, because every byte is airtime on a shared band.
2. **Verifiable.** Every packet is signed (Ed25519). Anyone holding the sender's public key can verify it with no network access.
3. **Coarse.** Locations are geohash areas, never coordinates. A warning names a neighborhood, not a window.
4. **Tiny implementations.** Must be implementable on an ESP32-S3 in C. The Python reference (ref/) is the executable form of this document and must stay readable.
5. **Deterministic.** The same packet always encodes to the same bytes.

## 2. Building blocks

- CBOR, per RFC 8949, core deterministic encoding (section 4.2.1). The reference implementation uses cbor2 with canonical=True.
- Ed25519 signatures, per RFC 8032.
- Geohash, lowercase, alphabet: 0123456789bcdefghjkmnpqrstuvwxyz

## 3. Packet

A Bålvarde packet is a single CBOR map with integer keys:

    {1: 1, 2: 1, 3: 4, 4: "u4pp", 5: 1735227120, 6: 70, 7: 825119403, 8: h'86222d1bea5f22dd1a2b3c4d5e6f7081', 9: h'9a1b...'}

| Key | Name | Type | Meaning |
| --- | --- | --- | --- |
| 1 | bv | uint | Version. Always 1. |
| 2 | typ | uint | 1 = alert, 2 = all_clear, 3 = heartbeat |
| 3 | ev | uint | Event class: 0 = test, 1 = drone_rf, 2 = drone_rid, 3 = unknown_rf, 4 = imsi_catcher, 5 = surveillance_rf, 6 = tracker |
| 4 | area | text | Coarse geohash, 4-6 characters |
| 5 | ts | uint | Unix time, seconds |
| 6 | conf | uint | Confidence, 0-100 |
| 7 | nonce | uint | Random per packet (uint32) |
| 8 | fp | bytes(16) | Sender fingerprint = SHA-256(sender public key), first 16 bytes |
| 9 | sig | bytes(64) | Ed25519 signature (key 9 is absent from the bytes that are signed) |

Event classes: drone_rf = a drone control or video link was heard; drone_rid = a Remote ID broadcast was decoded; unknown_rf = unusual RF the classifier could not name; imsi_catcher = a rogue cellular base station (IMSI catcher / stingray) was detected; surveillance_rf = RF activity consistent with deliberate surveillance of the RF space (spectrum sweeping, interception gear); tracker = a device-tracking tag (for example a Bluetooth item tracker) was detected following a person or vehicle; test = synthetic, for drills.

Bålvarde warnings are not drone-specific: any event class is valid wherever a Vætte senses the RF space. Event class values 7 and above are unassigned; senders MUST NOT emit them, and decoders MUST reject them (new classes require a spec change and a reviewed version bump, so that test vectors never go stale silently).

Geohash length guidance: 4 is roughly 20 x 39 km (city), 5 is roughly 5 x 5 km (neighborhood, the default), 6 is roughly 1 x 0.6 km (only where the deployment owner accepts the reduced privacy). Implementations MUST NOT accept more than 6 characters.

## 3.1 Signing

sig is the Ed25519 signature over the deterministic CBOR encoding of the same map **with key 9 absent**. Decoders MUST reject a packet whose signature does not verify against the public key whose SHA-256 fingerprint equals fp.

## 3.2 Keys

Fingerprint = SHA-256(Ed25519 public key), first 16 bytes. The 128-bit length is deliberate: trust in the network is the highest priority (issue #1). A spoofed warning or a wrongly pinned key would do more damage than the extra 8 bytes of airtime ever will, so both accidental collisions and deliberate fingerprint impersonation must be computationally infeasible. Key directories are trust-on-first-use: the first time a fingerprint is seen, the public key is pinned to it. Keys are exchanged out of band (QR code on the device, config file); there is no network handshake in v1. Key rotation format: TODO (ADR-0003).

## 3.3 Validation rules (normative)

Decoders MUST:

- reject bv values other than 1, and ignore map keys they do not know (forward compatibility),
- validate area (4-6 characters, geohash alphabet), conf (0-100), fp (16 bytes), sig (64 bytes), nonce (uint32),
- reject packets with ts older than 600 s before, or more than 300 s ahead of, the receiver clock,
- drop duplicates: the same (fp, nonce) pair seen before,
- enforce the send and receive limits in CITIZEN.md.

Senders MUST additionally enforce: at most 1 alert per event class per 300 s, and at most 6 alerts per hour per device in total across all event classes; all_clear only within 1 hour after a matching alert; heartbeats at most 1 per 900 s, native layer only, never bridged; test messages only off public meshes, or with documented local consent.

## 4. Transport

BV1 is transport-agnostic: raw LoRa frames (parameters: TODO, ADR-0002), UDP, MQTT, or a file of packets are all valid carriers. The reference implementation ships a UDP multicast transport (ref/baalvarde/transport_udp.py) so two processes on one laptop can rehearse the whole flow with no hardware.

## 5. Test vectors

TODO (issue #2): a JSON file of vectors generated from the reference implementation, shipped in this repository.

## 6. Versioning

The bv field is the format version. Breaking changes bump it; decoders keep one implementation per version and coexist.
