# G–Infinity–Ω: independently verified real-analysis component

## Exact mathematical statements

* R1(x)=1/(1+|x|) and R2(x)=1/(1+x²). Both are strictly positive for every
  finite real x; both independently proved to tend to 0 at each of +∞ and -∞.
* C(C0,g,n)=C0 g^n over all integer n, with C0>0 and g>1: strict positivity,
  exact one-step ratio C(n+1)/C(n)=g, C(n)/C0=g^n, and limits C→+∞ as n→+∞
  and C→0 as n→-∞.
* Dimensionless log bridge log(C(n)/C0)=n log g (under C0>0).
  C(n)=C0 exp(n log g) when g>1, and the linear logarithmic axis tends to
  +∞ and -∞ in the corresponding directions.
* q(n)=R1(log(C(n)/C0))=1/(1+|n log g|), under C0>0. With g>1, q tends
  to zero in both directions. q is even, hence not injective: n=1 and n=-1
  have identical outputs. Equality of compactified limits is neither
  equality of unregularized values nor invertibility.
* A tagged code (q(n), n) retains the original integer explicitly.
  Projection to second coordinate is its left inverse; tagged map is
  injective. Projection of these two distinct tags to the first coordinate
  collides. This construction does not show that q alone can be inverted
  or that unbounded extra tag information occupies zero physical memory.
* Reciprocal chart identity: for real w ≠ 0 and 1+w² ≠ 0,
  1/(1+(1/w)²)=w²/(1+w²). This is an algebraic identity at finite points,
  not a proof of complex analytic continuation, equality of two infinities,
  or lossless regularization.

No result concerns actual unbounded computational resources, entropy production
in physics, physical singularities, market transactions or future knowledge.

## Reproduction and actual evidence

Pinned Lean Linux v4.24.0, compiler commit
797c613eb9b6d4ec95db23e3e00af9ac6657f24b, release archive SHA-256
b14f5e5159219dd1a1956c3b806813319f5e94ccd5bdfd56f54520609a5bb5ec;
Mathlib v4.24.0 exact commit f897ebcf72cd16f89ab4577d0c826cd14afaafc7.

Clone the Mathlib tag into a separate writable checkout and validate its hash.
Use the exact pinned compiler. Inside Mathlib checkout run:
```sh
XDG_CACHE_HOME=/path/to/writable/cache lake exe cache get \
  Mathlib/Analysis/SpecificLimits/Basic.lean \
  Mathlib/Analysis/SpecialFunctions/Pow/Real.lean \
  Mathlib/Analysis/SpecialFunctions/Log/Basic.lean
```
Then in this module's directory run:
```sh
MATHLIB_DIR=/path/to/mathlib ./verify.sh
```
The first compiler attempt is retained as `first-failure.log` and is NOT
acceptance evidence. The final run passes warnings-as-errors and outputs 24
named theorem audits using only propext, Classical.choice, Quot.sound.
There are no custom axioms, no sorry/admit, no sorryAx in the final output.
Compiler binaries, clone and dependency caches are excluded.

## Integrated additions
The three module interfaces BidirectionalRegularization, ConstantExpansion and CommonLimit group existing results, plus eight enriched-map proofs in CommonLimit: real pair continuity, roundtrip, injectivity, second-coordinate bound/limit, both pair limits, and the integer-index composition's injectivity and common pair limit. A finite ordered coordinate pair recovers x on its image through division by its nonzero first coordinate; the common limit (0,0) does not recover its direction/history. Total 35 Mathlib named proofs; separate 31 Std named proofs.
