# ST06-G/H board candidate (digital only)

Baseline 2c65fb98cbb72348119023aa5638870513159fca; unchanged 1,317-byte G.
Candidate ULX3S v2.x with Lattice LFE5U-45F-6BG381C, 25 MHz onboard oscillator.
Sources: [board repository](https://github.com/emard/ulx3s/tree/6a92cec6b177191c5b0f80e260013a1f8ec147dd), [upstream constraints](https://github.com/emard/ulx3s/blob/6a92cec6b177191c5b0f80e260013a1f8ec147dd/doc/constraints/ulx3s_v20.lpf), blob 49d246e06c3cdf4b7caae892d2b818786c62de9d. Only a subset of individual pin assignments is used; actual PCB revision and fitted FPGA remain unknown.

No device access, external GPIO, radio, motors, flash writes, or physical programming. Only onboard buttons, one DIP switch and four LEDs are mapped. The FPGA wrapper synchronizes and debounces buttons, uses a startup reset and prioritizes local reset, refuses incomplete/too-long frames and simultaneous non-reset operations. Data switch must be held stable before each shift. A 384-bit frame is assembled by shift pulses; commit needs exactly 384 bits; capture resets frame count; serial readback shares the shift operation. Capture again to reset frame count after reading. Reset clears sticky reject. It is deliberately a human-paced lab interface, not a production protocol. A rejected operation does not imply the historical serial core is a validated parser; further semantic and security work is needed.

This is a *candidate*, not a permission to program a board. A passing constrained route is not proof of physical safety. Before any physical work, independently confirm actual board revision, fitted part/package/speed grade, voltage domains, pinout, reset and CDC assumptions, current limits and hardware test setup. Human authorization remains necessary. No programming command is included.

## Known limitations of earlier RTL (ST08 counterexamples)

- G supports arbitrary Python nonnegative integers; mark(65536,1)=4294967296 exceeds 32-bit result and 16-bit operand.
- G run has a signed, sparse tape; head can reach -1, while historical 256-cell hardware faults at the left boundary. It also cannot represent every accepted G value, 4096-rule input, or 100000 steps.
- Software rejects duplicate (state,symbol) rules; historical g_run stores duplicate keys and picks a table priority.
- decode accepts arbitrary encoded UTF-8 byte sequences, e.g. 0x016162 -> ab; old g_codec is one-byte-only. omega on that datapath checks one byte, not the original full Q.
- ROM comparison proves byte identity of the constant, not a general hardware Quine theorem.
- Seven-command equivalence requires a precise restricted domain, serialization (including explicit zero cells and touched addresses), invalid-input rejection and an executable independent reference; no universal claim.

## Digital verification

Python audit invokes the actual original shell and verifies ROM/seed equality and four concrete counterexamples. Board simulation tests framing and debounce. The new CI candidate uses normal public GitHub-hosted runner with bounded timeout, and nextpnr with actual LPF; no unconstrained-pin flag, no timing-allow-fail flag, no deploy, no artifact upload. ST06-H not accepted until timing and placement evidence is observed. Historical ST06-F pack/unpack was an unconstrained design and cannot be used on actual board.

Next: improve full command semantics, add formally typed protocol, independently verify candidate placement and bitstream roundtrip, and conduct offline ASIC synthesis/P&R only with confirmed freely available tools and PDK. Never conflate RTL with fabricated hardware.
