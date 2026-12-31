# G–LANG–Ω v1.0.0 — bounded executable research language

G₀ = 1317 bytes, unchanged. This is a typed, restricted compiler prototype,
not a completed universal compiler, self-hosted compiler or language model.
GUTC remains UNPROVEN. See [language specification](specification/language_specification.md)
and [formal/acceptance report](verification/verification_report.json).

Type domain Bool and checked Int[-4,4]; assignments, branches, bounded
while, typed pure nonrecursive functions, homogeneous literal index.
Finite arithmetic rules are generated independently of actual operands.
Each segment executes on original G.run; host orchestrates IR PC and finite
register tape. Exact performed native step count unavailable; reserved caps
are reported separately. No source file/network/host effects; inherited
online runtime is external retrieval-only, not intrinsic to G.

## Reproduce
Repository root: `python3 -B -m unittest discover -s g_lang_omega/tests -v`.
In g_lang_omega: `python3 -B -m unittest -v test_online_lang.py`,
`sha256sum -c verification/SHA256SUMS`, Lean 4.19.0:
`lean -DwarningAsError=true verification/g_lang_omega.lean`.
The 14 theorem audits concern abstract typed addition/not stack semantics
and representation invariants, not full compiler implementation correctness.

Canonical iSH entry and installation details: [README-iSH.md](README-iSH.md).
No automatic commercial or medical effects. No existing repository license
change. License proposals: [G–ECONOMY–Ω](../g_economy_omega/license_comparison.md).
The actual iPhone requires device testing. General web provider distinct
from Wikipedia fallback. Complete installed payload and dependencies are
not a 2 KiB self-contained AI.
