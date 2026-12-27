# Mesh community introduction post (outreach kit)

The draft below is the launch gate for issue #5: present the bridge grammar
and the CITIZEN contract to the Danish and Nordic Meshtastic/MeshCore
communities, and ask for consent before any public-channel transmission.

How to use it:

- Post the main version where long-form is welcome (community forums, Reddit r/meshtastic).
- Post the short version on Discord, then answer questions in the thread.
- Do not crosspost everywhere the same day; one community at a time, listen, adjust, then the next.
- Record every answer (who, where, what was agreed) in this issue, and fold changes back into CITIZEN.md and BRIDGE.md before the next post.

---

## Main post

Subject: An automated drone-warning message on your public channel — asking before we ever send one

Hi everyone. We're a small Danish open-source project called Vætte, and before we ever transmit a single automated message on anyone's public mesh, we'd like to ask you first. This post is that ask.

**What we're building**

A *vætte* is a small guardian spirit from Danish folklore: the unseen thing that keeps watch over a place. Vætte is one small, passive radio listener for your home: it hears drone video and control links and Remote ID broadcasts, and warns you. It is a receiver with a light, nothing more — it never jams, interferes, or countermeasures, and never will. Everything is open source (Apache-2.0), there is no company and no product; we are at the protocol stage, and the firmware barely exists.

Our devices will relay warnings to each other over our own signed protocol (we call it Bålvarde, after the old beacon-fire warning networks). But a mesh of two nodes is a club, not a network, and until there are enough of our devices to matter, we would like our warnings to ride on yours: one rare, signed, human-readable line of text on the public channel.

**What it looks like**

    VAETTE-VARSEL v1 ALERT DRONE_RF u4pp 1735227120 70 1a2b3c4d 9cK3-vX7...

In human terms: drone video link heard, area geohash u4pp (a few kilometers square), 70 percent confidence, from signing key 1a2b3c4d, Ed25519-signed. Anyone can read it, which is the point — a warning fire serves everyone who can see it. Only signatures make it trusted: our devices verify before acting on a line, and show unverified ones as chatter, nothing more.

**The guardrails we have committed to**

These are not good intentions; they are normative in our spec and enforced in code (CITIZEN.md in the repo below):

- Every message is signed. Our firmware cannot produce an unsigned warning.
- Hard caps in the sender: at most 1 alert per event class per 5 minutes, at most 6 per hour, per device. Heartbeats never leave our own layer.
- Coarse areas only — geohash, roughly a neighborhood. Never coordinates. A warning names an area, not a window.
- The line is about 150 bytes, well inside EU 868 duty-cycle discipline; LONG_FAST is a shared, narrow band and we know it.
- TEST messages only with the explicit consent of the local community, at a quiet hour.
- Stop means stop. If your community asks us to leave your mesh, we comply, and the contract says so in writing.

**What we're asking**

1. Is an automated but rare, signed warning line acceptable on your public channel?
2. What would make it welcome? What would make you ban it?
3. Would you consent to one scheduled TEST message (marked TEST) so you can see exactly what arrives and how often?

We will not transmit on any public mesh before a community says yes. Full wire format, bridge grammar, and the citizenship contract are here:

    https://github.com/vaette/baalvarde

Happy to answer everything, here in this thread.

---

## Short version (Discord)

Hi! We're Vætte, a Danish open-source project building a passive drone-warning listener (receive-only, never jammers). Until our own mesh grows, we'd like our warnings to ride existing meshes as one rare, signed, human-readable line on the public channel:

    VAETTE-VARSEL v1 ALERT DRONE_RF u4pp 1735227120 70 1a2b3c4d <signature>

Hard caps in code: max 1 alert per 5 minutes and 6 per hour per device, coarse geohash only (never coordinates), heartbeats never bridged, ~150 bytes, TEST only with your consent, and stop means stop. Before we ever transmit anywhere, we're asking the communities whose airtime it is: is this acceptable on your channel? What would make it welcome or banned? Full spec and our citizenship contract (CITIZEN.md): https://github.com/vaette/baalvarde
