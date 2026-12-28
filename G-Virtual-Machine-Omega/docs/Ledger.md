# G–Virtual–Machine–Ω: synthetic ledger subsystem (ST04/05/09)
Python standard library, offline only. No real PayPal, credentials, transaction, revenue, bank settlement, network calls, external API, or automated funds operation. Account/transaction IDs are fictional, all units are nonnegative bounded integers. Mock role tokens and HMAC key are public test fixtures, **not credentials or production security**. The API uses familiar order/capture/refund/subscription/webhook concepts but is not an official or wire-compatible PayPal implementation. No actual provider semantics or authentication equivalence demonstrated.

Run:
```sh
python3 -B -m unittest discover -s tests -v
sh run.sh wheel
```

## Embedding interface
```python
from gvm.ledger import Ledger
l=Ledger({'U0':0,'U1':10})
l.transfer('tx1','U1','U0',2,'sim:fixture01')
snapshot=l.to_dict()
restored=Ledger.from_dict(snapshot)
merged=Ledger.merge(snapshot,restored.to_dict())
assert merged.total==10
```
Ledger requires opening balances and records one paired debit/credit per event. Each successful transfer preserves aggregate and nonnegativity. Exact repeated request returns DUPLICATE; conflicting ID or reused synthetic provenance is rejected; refund must reverse earlier simulated PAYMENT/SUBSCRIPTION and cannot exceed original amount even after prior refunds. Snapshot restoration independently replays entries, validates checksum, and verifies canonical balances/entries; digest is integrity, not proof of source authenticity. Merge only same-origin identical/prefix-compatible lineages: the later snapshot subsumes the prefix, not summed assets. Divergent history rejects. In-process only, no durable database/concurrency/real funds or adversarial Python process policy boundary.

MockPaymentAPI: local order + capture + partial refund, manually invoked subscription invoice/cancel (no scheduler), local fixture role scopes, idempotency key, signed mock notifications. Webhooks acknowledge verified known mock notifications and never post funds; forged/differently signed unknown events rejected. Payer must possess simulated opening funds; no real merchant verification or payment gateway. Order/subscription API state is in-memory; only ledger snapshot is serialized; rebuilding API cannot revive order authority. No monetary credit on order, entitlement or notification. Repeated invoices by cycle rejected. No real provider access.

## A–J experiments
A equal circular: six 100-unit slots return to 100 each, total 600. B rotating donors route 5×20 to U0; final U0=120, donors zero, global 120. C increasing transfer seq 1..20 accepted from fixed reserves, 21..30 blocked, U0=260, total=300. D finite prefixes 1,2,4,8,16,32 use separate explicit funded openings of 5*n(n+1)/2; not one endlessly funded account. E fixed 3-unit periodic transfers complete 20 times, U0=72 from total72; five later attempts blocked. F assumes an independent funded synthetic counterparty 60 transfers 15 to U0 for an assumed service, aggregate60, not observed real revenue. G zero opening all six, transfer rejected. H two equally likely future informational records (1 bit) share zero ledger, merge remains zero. I seed 1317 creates divergent possible transfer branches each total54; conservative merge rejects, never combines balances. J positive/negative/zero hypothetical net conditions and 15 funded transfers exhaust fixed reserve; no guaranteed increase. All are synthetic.

## Verification
20 unittest methods pass, including 1,331 exhaustive bounded payer/payee/amount combinations (605 funded, 726 blocked), exact replay, nonnegative balances, aggregate conservation, collision/idempotency, authorization, overspend, bounded partial refunds, webhook duplicate/tamper and branch rejection. Ten named scenarios A–J also run in tests. JSON result is deterministic. No network. The independent ledger module uses strict internal accounting and explicit fixture assumptions. Integration subsequently retrieved G–Loop exact upstream code and reruns its 11 offline tests. VM-level merge is stricter than the standalone ledger merge (equal complete states only).
