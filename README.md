# Bålvarde

*A bålvarde is a beacon fire. For centuries, warning fires stood ready on hills and headlands: when trouble came, one was lit, and the next hill answered, and the warning crossed the country faster than any rider — no roads, no permission, no central authority.*

Bålvarde is the alert protocol of the [Vætte](https://github.com/vaette/vaette) project: a format for small, signed warnings that hop from device to device until they reach everyone who needs them.

## The two layers

**Native layer.** Compact CBOR packets ("BV1"), Ed25519-signed, relayed device to device — Vættelys to Vættelys, no infrastructure required. See [SPEC.md](SPEC.md).

**Bridge layer.** Human-readable plain-text messages carried on the existing Meshtastic and MeshCore meshes. Anyone with a mesh node can read a warning, and every node between you and the next Vættelys extends your reach for free. Signatures are what make a warning trusted. See [BRIDGE.md](BRIDGE.md).

The deal is deliberate: we pay for the free ride by making the warning readable to everyone. That is not a cost — a beacon fire serves everyone who can see it.

## What Bålvarde is not

- Not a chat network. Alerts and all-clears only.
- Not a countermeasure system. Vætte equipment listens; it never jams. Ever.
- Not centralized. No servers are required, anywhere.
- Not precise. Areas are coarse by design; packets carry neighborhoods, never coordinates.

## Status

**v0.1, reviewed** (issue #1): fields and semantics are settled, including event classes for drone, IMSI-catcher, RF-surveillance and tracking-tag warnings. Test vectors (issue #2) will pin the exact bytes. Do not deploy anything on a public mesh before reading [CITIZEN.md](CITIZEN.md).

## Repository layout

    README.md            this file
    SPEC.md              BV1 native packet format (v0.1, reviewed)
    BRIDGE.md            plain-text grammar for Meshtastic/MeshCore
    CITIZEN.md           mesh citizenship contract (normative)
    LICENSE              Apache-2.0
    pyproject.toml       build and test configuration
    ref/                 Python reference implementation (executable form of the spec)
    ref/tests/           round-trip, tamper, determinism, replay tests
    bridge/              bridge_out.py (sign and emit a line) and bridge_in.py (verify)

## License

Apache-2.0. The specification is free to implement by anyone, including in commercial products. If you build something that speaks BV1, please open an issue and tell us.
