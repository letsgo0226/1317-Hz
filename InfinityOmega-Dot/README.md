# G–Infinity–Ω · 萬有無限算力與部署系統
**v0.1.0 有界研究原型 / protocol v1.1** — 2026-12-28. Continue existing public branch g-infinity-omega and Draft PR #2. Keep canonical 1317-byte G, main, and existing InfinityOmega proofs unchanged. No actual infinite capacity, time travel, hypercomputation, real payments, or universal deployment claimed.

## 三公設的實際弱版本及新模型
For real x, R1(x)=1/(1+|x|), R2(x)=1/(1+x²). Lean 4.24.0 + pinned Mathlib proves all four actual filter limits atTop and atBot to 0, positivity at every finite x. These are mathematical definitions (not new axioms). In extended reals ±∞ are distinct, whereas one-point compactification of ℝ identifies directions topologically through escape from every compact interval. ℝP¹ has one added affine infinity; the Riemann sphere compactifies ℂ. Equality of limit images is not equality of underlying directions, information or worlds. R1 is even and not globally real analytic (cusp at 0). R2 is the real restriction of rational 1/(1+z²), meromorphic with poles ±i; w=1/z gives w²/(1+w²), analytic near w=0. The formal reciprocal-chart theorem is algebraic over ℝ only, not a proof of the complex analytic statement or complete topology.

With C0>0, g>1, n∈ℤ, C(n)=C0*g^n. Lean proves positive capacity, recurrence ratio exactly g, real limit +∞ for n→+∞ and zero for n→−∞, as well as log(C(n)/C0)=n log g. Thus q(n)=R1(log(C(n)/C0))=1/(1+|n log g|), actual filter limits both zero, even q(−n)=q(n), and noninjective q (−1 and 1).

**A stronger candidate for finite information preservation**: E(x)=(1/(1+x²), x/(1+x²)). Lean formally proves E is continuous and injective for all real x. Recover x by E(x).2/E(x).1, since the first coordinate is strictly positive for every finite x. Both directions actually tend to (0,0). Composition at x=n log g gives an injective finite integer label map and common pair limit. This is an explicit positive mathematical result: injectivity on finite states is compatible with a common boundary limit. However at the boundary the inverse denominator is zero, and no unique history/direction can be recovered from (0,0). It preserves a real parameter or integer label, not arbitrary causal histories or physical identity. Distinct states may have the same label. Another reversible option is storing the label or sign explicitly (extra information, not created by regularization).

## ST01–ST19: bounded evidence
| ST | Deliverable and evidence | Limit |
|---|---|---|
| 01 | original G bytes, SHA-256 verified | no original writes |
| 02 | R1/R2 both actual filter limits; real reciprocal chart | complex extension/topology discussed separately |
| 03 | integer zpow C ratio and both limits | scale is abstract, not measured CPU |
| 04 | exact logarithmic bridge and two q limits | scalar conclusion only |
| 05 | q collision + tag; E continuous injective finite-point model, shared limit | strong universe/causal identity unproved; inference from scalar equality refuted |
| 06 | composite Mathlib modules for joint weak limits | no higher-order fixed point or universal convergence assumption |
| 07 | fixed-point iteration theorem conditional; actual G quine/mark/run tests; same code distinct VM states | no arbitrary interpreter equivalence |
| 08 | recovery iff fibers, cardinality bound; exact rational sign recovery, entropy loss example | entropy assumes distribution; no inverse on q alone |
| 09 | finite host hierarchy; actual G tape experiments | no proof arbitrary halting/optimal speed or physical UTM hierarchy |
| 10 | finite positive-cost work bound, fork budget, no infinite steps in finite budget | abstract units separate from physical costs |
| 11 | actual SQLite GVM snapshot/reopen; signed timeline supervisor | finite logical VMs, not native guest OS |
| 12 | signed index movement, restore/fork/merge rejection, shared monotone budget | no physical causal reversal |
| 13 | finite explicit registry, opt-in cap, UNKNOWN for unsupported or budget-limited tasks | UDC in unrestricted form remains open; no all-problem solver |
| 14 | synthetic paired ledger and counterexamples; actual reversible document conversion | no real receipt or demand/market/profit evidence |
| 15 | bounded local process pool actual G tasks, ordered outputs and precharge/cache | not remote distributed deployment nor unconditional speedup |
| 16 | actual finite CPU/elapsed sampling, primary resource limits and deployment prerequisites | no specialized physical embedding or measured infinite computation |
| 17 | finite candidate repair using prior GVM evaluator, actual G feedback; false/partial candidates retained | no autonomous source install or persistent background service |
| 18 | permission and STOP, scope separation, no costs/live finance/deploy; audit | trusted local operator, not hostile-code OS isolation |
| 19 | independent original check, Python methods, Std+Mathlib audits, fixed toolchains, public CI and documented test replay | bounded research acceptance; empirical/physical/financial generality UNKNOWN |
| Ω | open research | not completed in finite time |

## Reproduction
From repository root, verify `sha256sum 1317-Hz.sh` = 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a and `wc -c`=1317. Then:
```sh
cd InfinityOmega-Dot
LEAN=/path/to/lean-4.38.0-rc2-linux/bin/lean sh run.sh
# after installing the independent exact Lean 4.24.0 and retrieving pinned Mathlib:
MATHLIB_DIR=/path/to/mathlib PATH=/path/to/lean-4.24.0-linux/bin:$PATH sh mathlib/verify.sh > mathlib.log
python3 -B verify.py mathlib-log mathlib.log
```
Lean Std actual 4.38.0-rc2 archive SHA b812fbdacc61221f732a61f451e5a67a334e271a634272d4fca2f537a2e4f84a. Mathlib v4.24.0 exact commit f897ebcf72cd16f89ab4577d0c826cd14afaafc7, Lean 4.24.0 Linux SHA b14f5e5159219dd1a1956c3b806813319f5e94ccd5bdfd56f54520609a5bb5ec. Separate toolchains, all dependencies pinned via checkout manifest and release digest. Use CI commands to reproduce targeted cache.

### Specific modules
`formal/`: 8 standalone Std files (quine, encoding, information, hierarchy, resource, deployment, conservation and integration). `mathlib/`: independent `InfinityLimits.lean` theorem implementation, three compiled module interfaces and composite/enriched proofs. `src/timeline/`: bounded signed-label timeline with exact GVM core and ledger, persistent VM and review-only candidate module copied from commit e42a7f971a61e6898a2d268fa3da6a0cd92c7ba5. `src/registry/`: finite explicit allowed operations, exact rational numerical checks, independent tape oracle and reusable data conversion. `tests/`: integrated persistence and enriched exact finite reconstruction. `reports/` and `evidence/`: detailed findings and reproducible synthetic evidence. Original InfinityOmega path retained; its CI and draft PR history are separate.

### Safety
Only actual pinned G operations in reviewed modules, bounded time/memory/operation caps. 8 alternative branches, 32 snapshots, 16 jobs/batch, 1–4 local workers and 128 maximum modeled resource units; no budget restoration. Registry max64 actual G calls, 16 quine iterations per request, 32 tape steps, 8192 input bytes after validation. Actual subprocess CPU, wall, Linux virtual address and output bounds inherited from GVM. This does not provide arbitrary hostile-code sandboxing. Separate resource meters and process states are experiments, not more resources or money. Network/payment/deployment off; human STOP irreversible within a supervisor. No unrestricted program discovery, external credentials, physical hardware modification, remote services or payments. Math proofs classify hypotheses but do not establish causal or physical outcomes.
