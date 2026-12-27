# Bridge format v1 — plain text on Meshtastic and MeshCore

Bålvarde rides on meshes it does not own. The bridge layer is a single human-readable line of text that any Meshtastic or MeshCore node can carry, relay, and display. Everyone can read the warning; signatures make it trusted.

## The line

    VAETTE-VARSEL v1 ALERT IMSI_CATCHER u4pp 1735227120 70 1a2b3c4d5e6f7081 9cK3-vX7...base64url

Exactly nine space-separated ASCII fields:

1. The literal VAETTE-VARSEL
2. v1 — format version
3. type: ALERT | CLEAR | TEST
4. event: DRONE_RF | DRONE_RID | RF_UNKNOWN | IMSI_CATCHER | SURVEILLANCE_RF | TRACKER | TEST
5. area — coarse geohash, 4-6 characters (same rules as SPEC.md section 3)
6. ts — unix seconds
7. conf — 0-100
8. fp — sender fingerprint, 16 lowercase hex characters (SHA-256 of the public key, first 16 bytes, per SPEC.md section 3.2)
9. sig — 86-character base64url (no padding) Ed25519 signature

## What is signed

The canonical string is fields 1-8 joined with single spaces, exactly as they appear in the line. sig is the Ed25519 signature over the canonical string in UTF-8. A line verifies only if sig checks out against the public key pinned to fp.

The same packet always produces the same line: senders MUST NOT reorder, reformat, or add fields.

## Length budget

The line is about 70 bytes plus 86 for the signature: still under 200 bytes, comfortably inside a Meshtastic text message (about 230 bytes at LONG_FAST). Stay under 200 bytes; if a future version needs more, it must define its own compression, not borrow airtime.

## Sending rules (normative)

- Broadcast text on the primary/public channel only. Do not direct-message strangers.
- hop_limit: the regional default, never above 3.
- Rate limits per CITIZEN.md; the sender implements the caps, not the operator.
- TEST lines go out only with the documented consent of the local mesh community.
- Apps MAY render the line in human language locally (for example: "Vætte warning: drone signal heard near you"), but the wire format stays terse.

## Receiving rules (normative)

- Verify before trusting: an unverified VAETTE-VARSEL line MUST never trigger a local alert path or a native re-broadcast.
- Display is allowed: showing the line to a human as untrusted chatter is fine (it is a public channel), but the UI must label it untrusted.
- Coarseness and timestamp validation follow SPEC.md section 3.3.
