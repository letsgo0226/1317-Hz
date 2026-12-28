# G–Virtual–Machine–Ω: independent Lean formal model

Thirty requested statements, exact Lean Std types and explicit assumptions.
This is a pure model of a simulator. It is not a theorem about an operating
system, deployed software, the original shell interpreter, physical causality,
investment, or actual account balances.

| Theorem | Scope / necessary limit |
|---|---|
| 01 quine_fixed_point | q(g)=g is a required premise, separate runtime quine test. |
| 02 quine_iteration_invariance | Induction under same premise; independent of physical generations. |
| 03 mirror_transitivity | All finite iterations agree under fixed point premise; no identification of historical generation. |
| 04 virtual_machine_identity | Concrete functional tick preserves the core field over all finite input sequences; must establish interpreter refinement separately. |
| 05 independent_memory_isolation | Updating the left typed VM leaves the right unchanged. Not OS memory isolation or security from concurrent processes. |
| 06 snapshot_roundtrip | Concrete tuple encodes all 3 VM fields and restores them exactly. No serialization/authentication or corruption theorem. |
| 07 restore_preserves_state | Tuple roundtrip restores memory and history. |
| 08 fork_shared_history | Two children append distinct events to the same prefix, retaining source history. No claim about copying a scarce financial asset: assets model separate registry. |
| 09 replay_determinism | Relational deterministic replay has unique outcome for same initial VM and finite event list. No guarantee if external clocks/inputs omitted. |
| 10 no_duplicate_asset | A global list of asset IDs with Nodup remains Nodup and repeated mint of same ID is idempotent. No proof that an untrusted registry is honest. |
| 11 no_duplicate_credit | Same transaction ID is credited once; later differing amounts do not modify ledger. Real payment authorization independently required. |
| 12 ledger_conservation | Funded internal transfer preserves aggregate Nat asset units; insufficient transfer is no-op. |
| 13 closed_cycle_zero_net_gain | Every finite list of modeled internal transfers preserves aggregate units, including any closed cycle. Does not say individuals' balances cannot vary. |
| 14 zero_capital_no_funded_transfer | Positive transfer out of a zero reserve is rejected. External income/credit absent from this model. |
| 15 finite_reserve_exhaustion | Finite initial stock, one unit per step, after enough withdrawals stock is zero. |
| 16 infinite_boundary_condition | No finite stock alone has positive reserve for every future step. No empirical assertion about infinite cosmos. |
| 17 temporal_consistency | Local history append preserves prefix; no backward time travel. |
| 18 fixed_point_existence | Concrete Nat halving map fixes zero, not every map has a fixed point. |
| 19 conditional_entropy_reduction | Under uniform independent binary possibilities, learning positive k≤n bits strictly reduces remaining possibilities from 2^n to 2^(n-k). No arbitrary Shannon or thermodynamic entropy law. |
| 20 information_acquisition_bound | An arbitrary finite distinct list of n-bit codes has length≤2^n. Distinctness is zero-error information criterion; not a physical channel theorem. |
| 21 prediction_neutrality | Forecast writes a separate field, leaving ledger unchanged. |
| 22 positive_net_income_growth | Given receipts greater than costs, arithmetic net balance grows; hypothesis not guaranteed. |
| 23 unauthorized_action_invariance | Denied credit gate returns state unchanged. |
| 24 safe_shutdown | Finite sequence of credit requests on halted state produces no state change. Not wall-clock termination or hardware power-off. |
| 25 recovery_preserves_ledger | Exact pair snapshot restores both IDs and amount; authentication and corruption detection external. |
| 26 simulation_reality_separation | Simulated gain modifies only simulated field and never actual. Tag integrity and real system mapping require implementation proof. |
| 27 external_value_requirement | Mathematically positive receipts-cost with nonnegative costs implies positive receipts. Does not establish any particular market opportunity. |
| 28 embodiment_requires_bridge | Assumed bridge preservation yields preservation over every finite related pair. Example successor has no fixed point; logical fixed point alone does not establish a physical fixed point. |
| 29 settlement_requires_evidence | A state-changing credit via this gate needs both externally validated evidence and authorization true; model Boolean input must not be confused with actual verification. |
| 30 economic_feedback_safety | One bounded-budget feedback step preserves total remaining+spent, spends ≤ initial budget, unauthorized is no-op. Not external economic risk-free optimization. |

Counterexamples: repeated same ID with altered amount, simulated gain without
actual gain, zero sending capital, exhausted reserve, no fixed point for Nat
successor. Economic gain requires separately authorized empirical evidence.

Reproduction: `lean -DwarningAsError=true GVM.lean` with official
Lean 4.38.0-rc2 pinned in `lean-toolchain`; SHA256 of official Linux release
b812fbdacc61221f732a61f451e5a67a334e271a634272d4fca2f537a2e4f84a.
Compiler archive and cache not included.

Actual local verification: all 30 named statements and five concrete examples
compiled under the pinned release, with warnings treated as errors; `verify.log`
contains all 30 #print axioms reports. Standard `propext`, `Classical.choice`,
and `Quot.sound` only, no custom axiom or sorryAx in accepted output. The initial
compiler failure is retained in `first-failure.log` (not acceptance evidence).

## Mathlib supplemental proofs
Separate Lean 4.24.0 (release SHA-256 b14f5e5159219dd1a1956c3b806813319f5e94ccd5bdfd56f54520609a5bb5ec) and Mathlib v4.24.0 commit f897ebcf72cd16f89ab4577d0c826cd14afaafc7; see CI. Three new actual real-valued theorems: uniform entropy log2(2^n)=n, uniform independent m-bit observation reduces entropy by m (m≤n), and a growing uniform entropy together with strictly negative balance change under zero receipt and positive cost is consistent. These do not prove arbitrary conditional Shannon entropy laws or real financial effects. No physical inference.
