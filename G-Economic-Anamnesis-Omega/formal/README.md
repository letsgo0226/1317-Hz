# G–Economic–Anamnesis–Ω — ST08 v0.1.0

This is a **LEVEL 1** conditional formal model, not an implementation proof,
market experiment or financial settlement. It compiles with official Lean 4.19.0,
using only Lean Std (no Mathlib dependency required by the discrete statements).
The continuous analytic and physical formulations remain open; no substitute
discrete theorem is to be represented as a continuous one.

## Theorem scope and counterexamples

| Requested theorem | Definition, premise and conclusion | Boundary / counterexample |
|---|---|---|
| quine_fixed_point | `iterate q 1 g = g`, from `q g = g` | Successor at zero is not fixed; real program execution must separately check this premise. |
| quine_iteration_invariance | Recursive `iterate` by Nat induction, starting fixed point | A nonfixed function can change the object; no proof that every interpreter implements q. |
| mirror_transitivity | For all i,j, equality of iterations, under same fixed-point premise | Equal values don't encode generation number: identity iterations at 7,8 agree. |
| encoding_injective | `Codec α β` with supplied roundtrip for every input implies equal encodings give equal inputs | A projection can collapse distinct inputs; not all encodings are injective. |
| decoding_roundtrip | The codec's roundtrip hypothesis is applied | A decoder that throws away information cannot recover it; no actual codec verified by this abstract statement. |
| economic_state_reconstruction | Foldl of exact integer event amounts equals opening plus list sum | Different histories [1,2] and [3] yield same balance; no recovery of missing transaction history from balance alone. |
| transaction_idempotence | `post` remembers ID, replaying same ID does not change state thereafter | Distinct transaction IDs need independent validation; this model does not authenticate actual payment events. |
| no_duplicate_credit | Reposting same ID with different amount preserves previous balance | First accepted amount may be fraudulent if upstream evidence fails; no due diligence theorem. |
| ledger_conservation | Appending an event x changes ledger sum by exactly x | A missing/forged event invalidates real-world correspondence; opening and events must be accurate. |
| zero_input_no_positive_gain | With zero recognized revenue and nonnegative cost, `net 0 cost ≤ 0` | Zero initial capital is NOT the same as zero revenue; external lawful income is a possible future input. |
| positive_net_revenue_growth | If actual net revenue is positive (cost < revenue), arithmetic balance increases | Zero revenue, cost one => net -1; model cannot force premise. |
| closed_cycle_no_strict_growth | If whole state including its balance projection repeats exactly, no strict balance increase | Partial observed state may repeat while omitted coordinate changes. |
| projection_zero_nonzero_state | Construct (0,1), first coordinate zero while state nonzero | Projection cannot prove nonzero internal state when observation is zero; existence only. |
| reversible_state_transition | Supplied left inverse yields recovery for its given state | Noninjective update cannot have a left inverse; real transition must establish premise. |
| abel_information_recovery | Discrete finite prefix transform a+x recovered by successive difference | Infinite Abel summation or analytic continuation has additional convergence and uniqueness conditions; no financial implication. |
| regularization_limit | Finite natural-number cutoff min(n,x) is eventually equal to x | For n=0, x=1 and x=2 collapse; cutoff without limit need not preserve information. No complex spectral regularization proof. |
| conditional_income_growth | For sequence r with every r(k)>0, recursive evolve never decreases below opening | r(k)=-1 yields decline over two steps; no demonstration that actual revenue meets predicate. |
| unauthorized_state_invariance | `authorizedPost false stopped` equals input ledger | An authorized open gate can change balance; gate correctness outside this model unproved. |
| safe_termination | A finite event fold with stopped=true preserves ledger | Model does not prove wall-clock termination, asynchronous interruption or process isolation. |
| recovery_preserves_ledger | Roundtrip of lawful ledger codec preserves ID list and balance | A codec/backup that discards IDs destroys replay protection; damaged or unauthenticated store is outside premise. |

The 10 executable Lean `example` checks cover zero and negative returns,
duplicate ID, finite cutoff collisions, history indistinguishability, generation
indistinguishability, non-fixed update, authorized change and projection collision.

In these models amounts are exact integer minor units; there is no rounding,
currency conversion, payment network, authentication protocol, signed accounting
document, durable transaction isolation, refund state machine or API. A full
production proof must connect implementation transitions to the formal model
(refinement), verify data provenance and authenticated settlement, account for
all actual costs and liabilities, and independently verify real market outcomes.

## Reproduction

1. Install verified official Lean 4.19.0 (pinned `lean-toolchain`).
2. Invoke `./verify.sh` (or `LEAN=/absolute/path/to/lean ./verify.sh`).
3. Expect 20 named theorems, ten concrete examples and twenty `#print axioms` lines.
4. Successful build: `verify-final.log` — standard `propext` and `Quot.sound` only,
   some theorems have no axiom dependencies. No custom axioms, sorry, admit, or sorryAx.
5. `verify-first.log` records the failed first compiler attempt; it is *not*
   proof evidence and includes compiler-generated sorryAx for two failed declarations.
   `verify-second.log` records the repair before adding five further examples.
6. Linux toolchain release:
   https://github.com/leanprover/lean4/releases/tag/v4.19.0
   `toolchain.sha256` records downloaded archive's SHA-256. Compiler binary
   version output includes commit 6caaee842e94. Toolchain archive is not supplied here.

No operations touch real money, PayPal credentials, or production deployments.
