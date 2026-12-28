# G–Knowledge–Life–Ω private mathematics (ST12–20,22)

**55 named theorems actually compiled** with official Lean 4.24.0, Mathlib
v4.24.0 exact commit f897ebcf72cd16f89ab4577d0c826cd14afaafc7, and
`-DwarningAsError=true`. Accepted audits:
- Core.lean: 21 statements, Core-second.log.
- Risks.lean: 27 statements, Risks-fourth.log.
- Series.lean: 4 statements, Series-second.log.
- PriceLimit.lean: 2 statements, PriceLimit-second.log.
- SurvivalEquivalence.lean: 1 statement, SurvivalEquivalence-first.log.

All 55 #print axioms reports list only Lean's standard propext,
Classical.choice and Quot.sound. No accepted sorryAx; no custom axioms,
sorry or admit in sources. Earlier logs are preserved **failed compilation
records**, not acceptance. This is a private mathematical research module.

## Meaning and limitations

* F(s)=exp(-s) is positive for every finite real s, F(0)=1, F(s)≤1 iff s≥0.
  Its derivative, product law, reciprocal law, ±∞ limits and exact
  logarithmic inverse are formally established.
* S(t)=F(Λ(t)) is a mathematical survival-shaped transform. For a
  differentiable cumulative Λ with derivative λ, S'=-λS, λ=-S'/S and
  Λ=-ln S. For continuous real hazards on the line the finite oriented
  integral Λ(t)=∫₀ᵗλ(x)dx has derivative λ(t), by FTC. Noncontinuous or
  discontinuous hazard representations would require local integrability,
  absolute continuity and almost-everywhere formulations not proved here.
  Ordinary nonnegative hazards are interpreted only on t≥0.
* Λ→∞ implies S→0; finite Λ→L yields exp(-L)>0; Λ→0 gives S→1.
  The exact iff holds without an asymptotic dichotomy: there exists a
  strictly positive S-limit iff there exists a finite real Λ-limit, since
  −ln(S(t))=Λ(t) and log is continuous at every strictly positive limit. In a
  probability model true survival S(t)=Pr(T>t) with finite a.s. lifetime T
  necessarily gives S→0; positive tail requires extended lifetime mass
  at T=∞ or a different model, not evidence for human immortality.
* λ₁(t)=1/(1+t), λ₂(t)=1/(1+t)² tend to 0, yet for finite t≥0
  Λ₁=ln(1+t), Λ₂=t/(1+t), S₁=1/(1+t), Λ₂→1 and S₂→e^-1>0.
  Thus diminishing hazard alone does not imply finite cumulative risk.
* For continuous hazard eventual lower bound c>0, cumulative hazard tends
  to infinity, so survival-shaped transform tends to zero. This follows
  from monotone finite interval comparison, not a medical assumption.
* For t≥0, power hazard a(t+1)^(-p) equals a/(1+t)^p. With a>0,
  p≤1 its cumulative risk tends to ∞ and S→0; p>1 cumulative finite
  interval integrals tend to a/(p−1), S→exp(-a/(p−1))>0. This proves
  the **improper integral limit**, not a generalized clinical endpoint.
* R1=1/(1+|x|), R2=1/(1+x²) tend 0 at both positive and negative infinity.
  R1's halfline truncation integrals diverge to ∞; R2 is Bochner integrable,
  its Ioi(0) integral equals π/2 and its truncation integrals tend to π/2.
* With C0>0 g>1 and integer n, C0/Cₙ=F(n ln g). q and q2 correspond
  to logarithmic projections: F(ln(1+|n ln g|)) and
  F(ln(1+(n ln g)²)). For n≥1 (index n+1 in Lean), q has divergent sum
  by harmonic lower bound and q2 summable by p=2 upper bound. These are
  exact mathematical comparisons, not empirical hazards or resources.
* For A>0, Y>0, Y=A exp(-Φ) uniquely identifies Φ=-ln(Y/A). This is
  reparameterization, no prospective prediction, medical model or evidence
  of how any intervention affects the parameter.
* NetPrice=max(0,C−S); if C−S tends to L≤0, netPrice→0; fixed C=1,S=0
  refutes unconditional convergence to zero. No claims of free production
  or infinite resources, taxpayer funds or government commitment.

Neither a capsule, dose, clinical recommendation, proof of immortality,
world-funding plan nor actual empirical or financial proof is included.

## Exact environment / reproducibility

Lean official Linux release v4.24.0, compiler commit
797c613eb9b6d4ec95db23e3e00af9ac6657f24b; tarball SHA-256
b14f5e5159219dd1a1956c3b806813319f5e94ccd5bdfd56f54520609a5bb5ec.
Mathlib exact commit as above. Clone it separately, use pinned Lean, then
from Mathlib checkout run:

```sh
XDG_CACHE_HOME=/path/to/writable/cache lake exe cache get \
  Mathlib/Analysis/SpecialFunctions/ImproperIntegrals.lean \
  Mathlib/Analysis/PSeries.lean \
  Mathlib/Analysis/SpecialFunctions/Log/Deriv.lean \
  Mathlib/Analysis/SpecialFunctions/Pow/Asymptotics.lean
```

Then invoke the module's `MATHLIB_DIR=/path/to/mathlib ./verify.sh`.
Expected total: 55 axiom audit lines; exit zero, no sorryAx. Do not use
cache/clone/compiler binaries as deliverables; exact source and audit logs suffice.
