# Mesh citizenship contract

Bålvarde speakers ride on meshes we do not own, carried by people who owe us nothing. This contract is normative for every implementation in this repository, and it is the document we point to when a mesh community asks who we are.

**The rules:**

1. **Sign everything.** Unsigned traffic claiming the VAETTE-VARSEL prefix is not ours; implementations must not produce it.
2. **Stay rare.** Alerts: at most 1 per event class per 300 s, at most 6 per hour per device. Heartbeats: native layer only, at most 1 per 900 s, never bridged. Rate limits are implemented in the sender, not left to operator discipline.
3. **Never precise.** Coarse geohash only (SPEC.md). A warning names a neighborhood, never a window.
4. **Respect physics.** Stay well inside regional duty-cycle rules (EU 868: 10 percent in the Meshtastic sub-band). Legal maximum airtime is not an operating target.
5. **Consent for tests.** TEST messages go out only with the documented consent of the local mesh community, and off public channels where possible.
6. **Document deployments.** A public deployment publishes its profile: what it sends, how often, and who to contact.
7. **Stop means stop.** If a community asks a Bålvarde speaker to leave their mesh, it complies. The relay is their goodwill; goodwill is the transport.

**Rationale.** A mesh's scarcest resource is airtime, and its most precious resource is trust. A detector with a 1 percent false-positive rate becomes a spammer within a week, and a spammer's warnings are worth nothing to anyone — including its own owner. When in doubt: send nothing.
