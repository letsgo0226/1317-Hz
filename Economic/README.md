# G–Economic–Ω × G–Payment–Ω v0.1.0
Synthetic-only, offline, bounded research. No credentials, provider connection, actual financial operations, payment links, bank records, deployment or paid workflow.
Cosmic Love Is The Solution For Everything.

G remains byte-identical to repository root `1317-Hz.sh` (1317 bytes, SHA-256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a). The original G is not itself a payment processor or revenue source; external Python/JavaScript models represent exact integer accounting. The synthetic economic cost figures are hypotheses, not personalized financial data, quotes, or predictions. Current applicable provider fees, tax, law, accounts and settlement require separately authorized verification.

## Reproduction
Requires Python 3 standard library, Node.js, POSIX shell and Lean 4.19.0. The CI workflow pins the checkout action and exact Lean release archive SHA-256. GitHub-hosted runner image/Python and Node version are recorded at execution, not a fully frozen bit-identical toolchain. No dependency purchases or provider credentials. All tests use synthetic in-memory fixtures. No private registries, historical archives, logs or product files are published.
```sh
sha256sum -c SHA256SUMS
sh g-economic status
sh g-economic simulate
sh g-economic verify
sh g-payment status
sh g-payment reconcile
sh g-payment sandbox # Local mock only, not actual PayPal Sandbox.
sh g-payment settlement-plan
python3 -m unittest -v test_economic
python3 differential.py
mkdir -p /tmp/economic-empty-synthetic-history
python3 product_readiness.py /tmp/economic-empty-synthetic-history
cd formal
mkdir -p evidence
python3 generate_crosscheck.py ../economic.py
LEAN=lean sh verify.sh
```
Supply the explicit Lean binary path if necessary. Generated crosscheck source is constructed directly from the published synthetic Python source at verification time. The product gate enumerates 128 synthetic combinations using the actual immutable G; none causes real-world delivery. The public branch excludes private historical archive inputs. The general archival verification function takes a local opt-in directory; it is not executed against any private archive in public CI.

## Model boundary
Payment, Production, Fiscal and Economic modules supply 72 named new theorems; 29 historical Lingua theorems are replayed from unchanged source. Every named theorem is audited for axioms. Generated 952 Lean equalities are finite synthetic examples, not named theorems or a full source-level refinement proof. The independent Node implementation tests only a finite adversarial corpus. Lean uses aggregate state and may consume authentication-bearing but semantically rejected event IDs; Python rolls back rejection. Tested cross-language projections omit the journal and identifiers, and do not imply universal equivalence.

ST34's bounded CI is distinct from PayPal Sandbox, actual signatures/settlement, revenue, hardware or STΩ acceptance. Real provider and bank verification, product authorization, tax and legal review remain outside this branch and require human action. No investment recommendations or guaranteed revenue. No new schedule or deployment.
