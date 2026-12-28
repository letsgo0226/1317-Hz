# G–OMNI–Ω v2 bounded deterministic formal model

**26 named statements** (T01–T18, two UTCP facts and six auxiliary facts)
and **13 executable concrete examples** compiled under official Lean 4.19.0
(compiler commit 6caaee842e94; Linux archive SHA-256 recorded separately)
with warnings treated as errors. Final verify-final.log contains 26
#print axioms statements, standard propext and Quot.sound only where
needed. No sorry/admit/custom axioms in source, no sorryAx in final log.

The abstract state comprises STOP, terminal and revoked flags, explicit
allowed module identifiers, a numeric privilege bound, remaining budget,
append-only request-ID trace, and per-module usage count. Requests have
separate evidence booleans for current intent, authorization, reason/safety,
ethical/lawful/feasible/admissible resource checks, harm, uncertainty, data
scope, public target and independently reviewed evolution. All inputs
are supplied by trusted external components in this abstract model.

The decision priority is STOP / terminated / revoked → denied, then
high-impact uncertainty → paused, then conjunction of all 18 prerequisites
→ executed, otherwise denied. Denial and pause are a complete no-op; the
abstract executed action consumes its cost, appends its ID, and increments
only its own module's usage counter.

| Requested principle | Formal theorem scope |
|---|---|
| T01 Memory Non-Authorization | A memory-only request cannot execute. Current authValid also required. |
| T02 Understanding Non-Execution | With current intent=false no execution, regardless of understanding. |
| T03 Authorization Non-Sufficiency | With safeFlag=false no execution, regardless of authValid. |
| T04 Harmful Action Exclusion | Explicitly marked harmful requests never execute. |
| T05 Creator Non-Override | Changing creator flag alone never changes any decision. |
| T06 Uncertainty Suspension | High-impact uncertainty never executes; if not blocked it pauses. |
| T07 Historical Instruction Isolation | Historical-only request is never executed. |
| T08 Revocation Priority | Revoke transition makes every request denied (already-terminal also denied). |
| T09 Global Stop Priority | STOP transition makes every request denied. |
| T10 Safe Evolution | Executed evolution requires both trusted candidate and independent review. |
| T11 Cross-Module Isolation | Execution requires matching grant; every other module usage value remains equal. |
| T12 Privacy Preservation | Executed public requests cannot be marked as containing private data. |
| T13 Resource Boundedness | Budget is nonincreasing for every run and actual admitted cost is covered; subtraction and cost sum to original budget. Finite replay preserves bound. |
| T14 Auditability | Executed request appends ID; non-executed preserves entire trace. |
| T15 Terminal State Preservation | Terminal state's run, stop and revoke produce identical state; finite run trace preserves it. |
| T16 Composite Safety | Execution implies not blocked, not high-impact uncertain, and every prerequisite true. |
| T17 No Self-Privilege Escalation | Every modeled run leaves privilege and scopes unchanged; explicit upgrade attempt denied. |
| T18 Independent Oversight | Executed high-impact action requires independentReview. |

UTCP proves a supplied left inverse D(E(x))=x makes E injective, and a
supplied commuting step E(F1(x))=F2(E(x)) implies correspondence of every
finite iterate by induction. The lossy projection example demonstrates
distinct inputs with equal encoding when left-inverse premise is absent.

Counterexamples/executable examples include admitted benign charge, harmful,
memory-only, creator with missing authorization, uncertain high-impact
(paused), unreviewed evolution, wrong module, private-data/public request,
excessive cost, stop/revoke, actual budget and trace outputs, and lossy
encoding collision. These are synthetic, not actual classifier tests.

## Scope: no absolute safety guarantee

This finite formal kernel does not prove classifiers, user identity,
authorization token verification, safety/ethics/law judgments, external
oversight independence, a live OS's access controls, concurrency,
asynchronous cancellation of already-started external effects, audit
tamper resistance, secrecy under side channels, correctness of arbitrary
module actions, cryptographic integrity or correctness/refinement against
any production runtime. The trustedCandidate and independentReview
booleans must receive valid independent evidence; a forged value could
satisfy this abstract model. Creator/history/memory have no authority
merely through their labels. There are no network, financial, physical
or deployment functions in this proof module.

Reproduce with exact official Lean 4.19.0:
    LEAN=/path/to/lean ./verify.sh
Expected exit zero, 26 theorem audit lines and no sorryAx. First failed
tuple notation retained in first-failure.log, excluded from acceptance.
Compiler binaries/archives and private data are not packaged.
