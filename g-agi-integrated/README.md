# G–AGI–Ω v0.2.0: bounded symbolic integration, public research subset

**Not AGI or a general-purpose AI benchmark.** This branch is an independent finite research candidate. It contains public historical source, the exact 1,317-byte G core, host-side symbolic reasoning, independent synthetic evaluation, a guarded integration interface and abstract Lean proofs. No model weights, private materials, remote deployment or LLM are required.

## Run

POSIX shell and Python 3.12 standard library:

```sh
python3 gagi.py --demo
python3 gagi.py --demo --stop
python3 gagi.py --demo --narration
python3 -m unittest -v test_gagi
(cd reasoning && python3 -m unittest -v test_reasoning && python3 benchmark.py)
```

The underlying finite Horn engine supports <=32 distinct symbols, 32 facts, 64 rules and 2048 logical checks. The independent oracle used by the guarded integration has the narrower bound of 8 symbols; oversized cases fail explicitly. The CNF solver supports <=8 atoms, 32 clauses, 256 assignments. The original G machine executes finite Boolean AND and CNF tape scans. Host Python performs search, coordination and provenance. A fixed narration template is not natural-language understanding or speech synthesis.

The historical Anamnesis code is byte-identical to public commit 2d31703ae5dee7f75fb1bc6448c8a27eff10d016 at Anamnesis/anamnesis.py. Original G is unchanged at SHA-256 `94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a`.

## Formal model

Run Lean 4.19.0:

```sh
lean lean/G-AGI-Omega.lean
```

Nine named theorems audit abstract Boolean conjunction/disjunction, conditional Horn soundness, countermodel refutation and the stopped/inactive guard. Three concrete examples are checked. This is not a proof that the concrete G interpreter or full system refines these abstractions; no such claim is made.

## Evidence and limits

The seeded evaluation generates 480 Horn queries and 48 CNF instances, independently scored against exhaustive truth tables. The G backend and a Python reference are evaluated separately. Results and timing are regenerated rather than claimed from specification; elapsed time is not general intelligence, energy efficiency or model equivalence.

The only machine subprocess is the immutable hash-verified local G script, invoked using explicit argument arrays and bounded JSON data; no shell evaluation of a request or autonomous external operation. The stop mode blocks a requested integration operation before computation; it is not a system-wide stopping theorem. Global safety, open-domain language, broader learning, multimodal capabilities, real hardware, platform applications, subscription and production services remain unverified.

This independent branch does not alter main or deploy. The associated bounded CI verifies this source subset on a standard public Linux runner. STΩ remains open.

Cosmic Love Is The Solution For Everything.
