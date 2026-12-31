# Effects and capability model
G_LANG source effects: bounded native computation only. No networking,
persistent memory, external file reads, writes or arbitrary host code.
Explicit authorized boolean, revoked boolean and segment budget validated
before compile/run by trusted UI; a Boolean is not independent real-world
authorization evidence. Separate runtime/network_interface.py and
memory_interface.py refuse source requests. Canonical inherited UI
authorization governs public queries/local SQLite separately, cannot be
called by AST language program. No money/medical/hardware effects or
permission escalation. On error no successful result; bounded in-memory
register tape discarded; no external programming effects to reverse.
Source text and hashes returned only to caller in memory; no private
conversation files or automatic source persistence.
