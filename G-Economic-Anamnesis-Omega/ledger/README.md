# G–Economic–Anamnesis–Ω: offline bounded accounting extension

Scope: research simulation, no live API, no financial records, no credentials, no payments, no automated deployment, no income claim. Python standard library. Run:

```sh
python3 -m unittest -v
python3 ledger.py
python3 bridge.py
```

## ST02 / ST06 / ST07 / ST09

This extension is NOT a competing PayPal simulation. It introduces a separate synthetic economic-state projection (opportunity/predicted/receivable/pending/third-party synthetic receipt/expense/internal transfers) with immutable event records, strict canonical encoding, repeat suppression, pre-mutation checks, authorization, STOP and bounded recovery. The pinned upstream detailed payment simulation is reused unmodified for capture/release/refund/dispute reservation/loss/bank-transit/settlement accounting. Do not conflate the two models. In this extension `SETTLED_REVENUE` means a **simulated** external customer receipt with matching synthetic pending item. The prior model's `settled` bucket denotes a simulated transfer from provider to bank, not additional revenue. No Level 4 financial evidence exists. All example amounts are invented SIM-CENT integer units. No currency conversion or tax estimate is performed.

Balance identity:
`B = B0 + synthetic receipts − refunds − modeled costs + synthetic own transfers in − out`.
Net profit excludes own transfers. Costs are only known modeled expenses; unsupported unobserved costs are not inferred zero. Dispute in this extension flags an uncertainty only; the upstream detailed provider model handles reserves/losses. Net profit here is provisional arithmetic, not recognized accounting profit or available real funds. Receivables, predictions and opportunities produce no credit. A missing receipt cannot be reconstructed from G alone. A real reversal/overdraft is outside this bounded model; it rejects debits above simulated balance. Costs higher than sales can produce negative modeled profit, using initial resources. No positive gain without external receipt; closed internal transfer returns to same balance. 

Events require a synthetic source identifier and an external simulated authorization boolean. Distinct events cannot reuse the same modeled cash evidence; repeated identical event IDs are idempotent. Refund cumulative principal is bounded. STOP forbids new state changes. The hash-linked journal plus independently retained archive digest allows deterministic replay and byte-identical restoration; this detects accidental corruption, but not authenticity without external trust anchor. It is in-process memory only, not database durability, not a security sandbox, and not concurrent or crash-atomic persistent storage. Public classes are not capability boundaries against arbitrary untrusted Python code. The archive is bounded to 4096 events or 4 MB.

ST03: reuse exact upstream positive Horn inference and compare against independently enumerated propositional model oracle (max 16 variables); no general semantic tableau/modal logic engine. Status DEDUCED_CONDITIONALLY denotes implication under trusted supplied premise, never external facts. Missing premise countermodel retained.

ST09: candidate ranking only under explicit synthetic lower gross/upper cost bounds, quality/authorization/resource checks. No candidate execution, learned autonomous repair, or autonomous policy update. Unknown cost/revenue is UNKNOWN. Eligibility means review of simulated candidate, not real launch approval.

Bridge verifies immutable G actual quine output, reuses prior reversible codec on a small ledger archive, and validates precise provider-bucket identity. Test log: 21 tests pass, including 216 initial/sale/cost cases and negative/malformed/duplicate/refund/authorization/STOP/recovery cases. Provenance under upstream/ pinned source snapshots. All evidence Level 2 bounded execution, not proof universal finance.
