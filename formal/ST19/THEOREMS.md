# ST19 Identity, modal logic, information and embodiment (01–16, 25)

Verified with Lean 4.38.0-rc2 (official pinned ST18 release; compiler commit
f0762daa887268d43a6198ba4c4eed7f8e3ad59b, linux tar SHA-256
b812fbdacc61221f732a61f451e5a67a334e271a634272d4fca2f537a2e4f84a).
Only Lean Std, no custom axioms. These are mathematical models, not physical,
psychological, or financial evidence.

| Theorem | Precise interpretation / boundary |
|---|---|
| 01 quine_fixed_point | Hypothesis q(g)=g implies one abstract step gives g. Actual interpreter premise requires distinct runtime evidence. |
| 02 quine_iteration_invariance | Nat induction on abstract iteration. No physical future-generation claim. |
| 03 mirror_transitivity | Every finite abstract iteration agrees under the same fixed-point premise. Equality does not identify the generation index or computational process from which it came. |
| 04 reversible_self_encoding | Under a codec's left inverse for all source states, roundtrip and injectivity hold. Counterexample is a lossy projection; not a proof of the actual codec. |
| 05 shared_properties_not_identity | (1,0) and (1,1) share first coordinate but are distinct; concrete G/G' runtime evidence separately tested by root. |
| 06 equal_length_not_identity | [1] and [2] have identical length but distinct values. Actual script lengths alone are insufficient. |
| 07 observational_equivalence | Pointwise equality forms an equivalence relation; constant output need not identify hidden states (example 0 and 1). |
| 08 distinguishing_input_exists | Classical logic: failure of pointwise equivalence iff some input gives different output. This does not supply a universal effective algorithm for finding that input. |
| 09 dream_actual_nonimplication | Two-world countermodel makes represented dream proposition true and actual false. No empirical description of dreams or time travel. |
| 10 modal_possibility_not_actuality | A reachable world can satisfy p when actual does not. Box entails current p only when current world is accessible to itself. |
| 11 conditional_identity | Full observational agreement + stipulated separating family implies state identity. Separation is not assumed for arbitrary machines. |
| 12 causal_fixed_point | Stable abstract recursion under a fixed-step map; not backward causation or empirical timeline evidence. |
| 13 nonconstant_unique_fixed_point | Nat halving is nonconstant, fixes zero and has no other fixed point. Unique fixed point need not force a constant update. |
| 14 entropy_growth_conditions | Under uniform independent-bit model, n+m bit count and 2^(n+m) number of states both strictly increase iff m>0. No arbitrary Shannon/thermodynamic entropy equality or physical cosmological evidence. |
| 15 information_acquisition_bound | Arbitrary distinct list of natural codes < 2^n has length ≤ 2^n (no ordering restriction). Finite zero-error cardinality bound, not an arbitrary channel capacity theorem. |
| 16 repeated_signal_no_separation | Equal deterministic observations imply equal lists of any finite number of repeats; distinct new signals, noise models, external context are separate questions. |
| 25 embodiment_requires_bridge | Under supplied cross-state relation preserved by both maps, related states remain related at every finite step. Counterexample: logical zero fixed by identity; physical successor has no fixed point. Bridge existence and physical correspondence are not established. |

Two executable examples compile (constant observation collision, disconnected
physical dynamics). Final audit lists 17 theorem names: propext, Classical.choice,
Quot.sound standard dependencies only; no sorryAx. First failed logs preserved
as failure evidence, not acceptance.

Run: `lean -DwarningAsError=true Identity.lean` using the pinned 4.38.0-rc2
release. Verify exit code zero, 17 axiom lines, and absence of sorryAx.

The proofs establish neither financial settlement, dream-to-actual identity,
physical causal loops, nor real future information transfer.
# ST19 G/H/F bounded ledger and information boundaries

- Eight theorems model exact Nat/Int arithmetic under explicit assumptions, not arbitrary financial institutions, physical time travel, or real bank settlement. A periodic constant positive credited flow diverges algebraically, hence cannot remain within a finite uniform bound, but the flow premise is **not** derived from G's quine identity.
- Internal payer-to-receiver transfers conserve combined balances. Funding constraints need positive payer reserves or an independently authorized funding source, excluded here. Complete redistribution cycle returning payer to original amount cannot strictly increase receiver.
- ReceiptEvidence is an explicit *abstract* independent Boolean, not a self-authorizing token, actual PayPal evidence, or a provider integration. Perfect information does not imply settlement. Positive income growth needs actual credited revenue greater than all modeled costs. Unmodeled costs must not be assumed zero.
- The finite reserve theorem assumes non-replenished reserve and positive fixed transfer amount. It does not model credit facilities, taxes or economic investment.
- The Python countermodel compares identical information fingerprints with independent receipt evidence, shows exhausted funds and closed transfer cycles, and computes a finite geometric weighted flow. At |r|<1 the weighted series a/(1-r) differs from the undiscounted divergent sum; Abel-normalizing gives a, not net new money. This is mathematical weighting, not a funds generator.
- No real financial operations, network calls, credentials, external settlement evidence, or public writes. All finite arithmetic checks independent from Lean's concrete evaluation.

## Additional proofs (ST19Boundaries)
- shared_bundle_countermodel: an explicit two-element abstract model of G/G′ with distinct mark semantics, common length, seed and fixed-point behavior; actual bytes checked separately.
- target_factorization: a decoder exists on observation image iff each observation fiber has a single target. Specified default only handles outside-image observations. Noncomputable classical choice does not provide an algorithm to find a physical sensor.
- infinite_flow_cut, ramp_cut, no_positive_ramp_with_zero_boundary: finite prefix telescopes to the boundary, including positive ramp. Spatial infinite series of positive local gains cannot be silently treated as a finite closed aggregate.
- finite_reserve_exact: under amount>0, n×amount≤reserve iff n≤reserve/amount (natural units, truncated quotient).
- bit_flip_no_fixed: deterministic Boolean negation has no fixed point.
- unique_not_convergent: explicit Fin 3 transition table has exactly one fixed point but a two-cycle; uniqueness does not prove convergence.
Countermodels are preserved. They do not rule out all possible abstract future-access models; they disprove unrestricted entailments under the definitions. Physical embodiments and actual economic data require independently supported premises.

## Mathlib analysis (ST19Mathlib)
- uniform_hartley_bits: log₂((2:ℝ)^n)=n, uniform finite support interpretation; general Shannon entropy requires probabilities.
- normalize_affineGF: exact algebra of cleared denominator for z≠1.
- recover_rate_no_sign_assumption: punctured limit equals given real r, without assuming sign.
- negative_rate_counterexample: r=-1 is valid in same normalization model. The limit does not create revenue.
Use separate pinned versions for the independent Mathlib and Std files; no incompatible package imports or unproved new axiom.
