# ST04/ST05 exact numerical and production experiment

Scope: independent, finite Python standard-library tests, no deployed service, no real payments or market test.

## ST04 mathematical models

| Model | What is demonstrated | Limit and counterexample |
|---|---|---|
| Generating functions / interpolation | Exact rational Lagrange reconstruction of a polynomial with degree < N from N distinct abscissae; 780 finite coefficient vectors | Distinct polynomials 0 and x(x-1)(x-2) agree at 0,1,2. Finite data cannot determine an unconstrained infinite series. |
| Abel transform | Prefix-sum transform S_k = sum_{i<=k}a_i; inverse a_k=S_k-S_{k-1}; 781 bounded vectors; 729 exact Abel summation-by-parts cases | Requires all prefix sums, not just final sum or scalar limit. Not a compression ratio guarantee. |
| Abel regularization | Alternating series sum_{n>=0}(-1)^n r^n = 1/(1+r) for 0<=r<1, normalized limit 1/2. Exact rational error <=(1-r)/2, 1000 test cases. Positive series 1/(1-r) diverges as r increases towards 1. | Ordinary alternating partial sums alternate 1,0 and do not converge; Abel value is not a cash credit. |
| Prior ST10 continuation | F(b,r,z)=b/(1-z)+r*z/(1-z)^2; (1-z)^2 F=b(1-z)+rz, converging to r as z approaches 1. 2420 bounded cases. | Assumes affine coefficients; changing an unobserved coefficient defeats unconstrained reconstruction. Analytic continuation is not money generation. |
| Prior ST11 residue | (1-z)(1/(1-z)+c)=1+(1-z)c, independent of c in the limiting value; 300 rational cases. | Distinct c=-7 and c=9 give distinct functions but the same normalized limit. Discarded information cannot be recovered from residue alone. |
| Hilbert-space projection | 2D rational vectors with Euclidean squared norm; projection onto first coordinate maps nonzero (0,7) to (0,0). | Rank-deficient projection loses information; no real financial asset follows from hidden internal state. |
| Self-adjoint / finite spectral | Rational diagonal real matrix (2,3), basis eigenvectors, inner-product symmetry in finite test set. | Not a custom Riemann zero spectrum, and no Riemann hypothesis or physical claim. |
| Unitary evolution | Real orthogonal rational matrix R=((3,-4),(4,3))/5, R^-1, exact norm preservation in 441 vector tests. | Only a finite-dimensional real example and an abstract exact transform; no experimental quantum device. |
| Stirling | Numerical log factorial comparison n=5,50. | No general proof here, no use as a yield prediction. |
| Shannon entropy | 1 bit for equal binary probabilities, 0 bits for deterministic state. | No thermodynamic or financial implication, no physical measurement. |
| Information thermodynamics / Schwarzschild analogy / custom Riemann zero spectrum | Research hypotheses not implemented; no empirically established connection to finance | No physical inference warranted. |
| Fixed point / attractor, closed cycle | Exact inverse prefix mapping and norm-preserving state cycle examples; original G actual fixed-point execution | Unchanged code does not establish unchanging environment, positive surplus, or universal convergence. |

Prior read-only lineage:
- ST10 and ST11 from `letsgo0226/1317-Hz`, branch `g-omega-ontology-st11`, commit `e11039cfa773d28d11de563778097a65326a5e39`, `formal/ST10/Continuation.lean` and `formal/ST11/Spectral.lean`. Reused corresponding formulas, not a claimed independent recompile of their Lean proofs.
- Existing economic branch commit `d4505912de9bca7df165de2e1936142d024dabc6`, `Economic/economic.py`: offline synthetic ledger and strict event schema. This experiment does not duplicate its settlement engine; supplies a possible production artifact and synthetic cost inputs only.

## ST05 proof-of-concept

Actual local output of a canonical structured document (two synthetic records) to UTF-8 CSV with quotation, Unicode, multiline content, inverse parsing and SHA-256 verification. The original pinned G is checked at exactly 1317 bytes with its published SHA-256 and run for quine, omega, self/decode and a reversible data decode of the canonical recovered JSON. Python is the external production adapter; we do not claim the 1317-byte core contains a document converter.

Run: `python3 production.py --g ./1317-Hz.sh --out evidence` and `python3 -m unittest -v`; use actual original G path on integration. The output is not safe for arbitrary spreadsheet formula input; synthetic sample fields do not begin with formula commands. Arbitrary private document ingestion, OCR, TTS, subscription management, public service deployment and external delivery are not implemented here. Prior separately demonstrated TTS/OCR pipelines are not automatically included.

Observed: 174 canonical input bytes, 148 CSV bytes, exact reconstructed digest. `evidence/report.json` records sampled parent/child CPU seconds and elapsed wall time. No new monetary expenditure observed for this offline run, but electricity, existing infrastructure, labor, opportunity cost, depreciation, ongoing maintenance, sales and payment fees are unmeasured. Zero initial monetary capital is not zero resource availability.

Potential economic service: structured document conversion with checksum evidence. This is a candidate only. No demonstrated customer demand, competitive pricing, real revenue, payment settlement or true economic profit. A price of 500 fictional cents and costs of 0 or 20 are explicitly invented examples showing potential value is distinct from settlement; measured real net profit remains UNKNOWN, not 480. Actual business readiness requires independent demand evidence, licenses and rights to data, quality and security review, real settlement proof, and separate authorization. No money movement or financial credentials.

Evidence: 12 successful unittest methods, including exhaustive exact finite cases described above. Prior theorem sources, bounded tests and observed results are distinct. LEVEL 2 for tested execution only; LEVEL 3/4 absent.
