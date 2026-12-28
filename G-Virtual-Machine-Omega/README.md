# G–Virtual–Machine–Ω / 萬有圖靈虛擬機與自主經濟實體化研究
**v0.1.0**, 2026-12-28. Immutable 1,317-byte G, bounded offline discrete-event simulator. Not a guest OS, hypervisor, physical time machine, productive income or PayPal account.

## 快速重現（POSIX Shell + Python ≥3.10, zero third-party runtime packages）
Repository root 的 1317-Hz.sh SHA-256 必須為 `94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a`。僅建立合成資料，不登入銀行、PayPal、平台或新增付費服務。

```sh
cd G-Virtual-Machine-Omega
sh install.sh            # offline preflight, no dependency install
sh run.sh verify-core    # actual G
sh run.sh demo           # isolated temp SQLite, auto-cleaned, no real transaction
sh run.sh wheel          # six-slot A–J results, synthetic minor units
python3 -B verify.py --python-only
LEAN=/path/to/lean-4.38.0-rc2-linux/bin/lean python3 -B verify.py
```

For a private local persistent database (operator explicitly chooses file path):
```sh
sh run.sh --db ./lab.sqlite create U0 '{"A":20,"B":0}'
sh run.sh --db ./lab.sqlite snapshot U0
sh run.sh --db ./lab.sqlite apply U0 '[{"op":"transfer","txid":"T1","payer":"A","payee":"B","amount":3,"source":"sim:fixture"}]'
sh run.sh --db ./lab.sqlite view U0
sh run.sh --db ./lab.sqlite restore U0 SNAPSHOT_DIGEST
sh run.sh --db ./lab.sqlite fork U0 SNAPSHOT_DIGEST U1
sh run.sh --db ./lab.sqlite compare U0 U1
sh run.sh --db ./lab.sqlite stop U0
```
Replace SNAPSHOT_DIGEST with the returned 64-character digest (never a fake one). `rollback` aliases restore, `fast-forward` applies a finite event list, `counterfactual` forks, `replay` compares against a snapshot with a supplied event list, `recover` restores a known intact owned snapshot after local corruption without replenishing budget, `schedule` performs one explicit finite virtual-time task batch, and `merge` succeeds only for identical non-stopped states of the same family. Divergent merge fails closed; alternative balances are never summed. State includes virtual clock, isolated text memory/files, synthetic ledger and events; control budget, STOP and audit sequence are outside the snapshot. `stop` persists even when state corrupt; no autonomous resume/reset. No real physical event is reversed.

## ST01–ST12 status and acceptance
| Stage | Implemented and tested | Boundary |
|---|---|---|
| ST01 | SQLite independent VM ID, state hashes, virtual file map, isolated memory, clock, atomic write/restore, STOP and explicit recovery | logical isolation, not guest kernel or hostile-code sandbox; no KVM/QEMU in test environment. |
| ST02 | actual pin+quine for create/fork, 8 generation test, cross codec and actual mark, immutable shared core | source identity, not instance identity or unbounded self-replication. |
| ST03 | snapshot/restore/fork/replay/fast-forward/rollback/compare/merge/counterfactual; persistent budgets and audit; finite causal models inherited from ST19 | divergent merge refused, no physical time reversal. |
| ST04 | 2-sided synthetic ledger, provenance, deterministic reconstruction, no overdraft, duplicate IDs and sources rejected, refunds reverse known payments, branch lineage | not provider certification; distinct alternative states are not aggregate assets. |
| ST05 | six-slot A–J complete finite simulation | positive recipient balances draw down declared reserves or explicit payer; not closed global gain or financial settlement. |
| ST06 | weighted finite worlds, H/I/conditional H, posterior and adaptive minimum worst-cost query tree | bounded input support; statistical association not causation, future real information UNKNOWN. |
| ST07 | prior Anamnesis actual source reused, Horn proof evidence, byte recovery, finite truth-table countermodel, UNKNOWN | model premises not externally authenticated knowledge. |
| ST08 | structured UTF-8 JSON→CSV→exact bytes using actual G decode; input sanitation; timed quality evidence; conditional candidate ranking | all other universal OCR/TTS/media/general AI tasks not implemented in this VM; no market or actual revenue. |
| ST09 | offline mock orders, capture, refunds, subscriptions, fixture signature verification, idempotency, event-ledger integration, documented Sandbox routes | official Sandbox credentials/access not used; fixture HMAC is not PayPal signature; network adapter blocked, no live accounts. |
| ST10 | 30 requested Std Lean theorems, 5 examples; 3 independent Mathlib real-number results; axiom audits | abstract definitions not full refinement of SQLite, shell, ledger, financial provider or OS. |
| ST11 | finite 16 truth-table candidates, 8 actual G checks; OR→XOR discrepancy/candidate, partial data ambiguity, review only; policy and resource caps | bounded 16-job virtual scheduler (one invocation, ordered by virtual time); no autonomous source updates or persistent background schedule, no deployment, no permission changes. |
| ST12 | local and pinned public runner verification path; reports, deployment proposal, all source | real host hypervisor, iPhone controller, real market and official Sandbox remain NOT IMPLEMENTED. |

## Boundaries / 安全界線
Fixed G executes from freshly created private temp file only; hash before execution. No arbitrary executable or shell user input. Logical limits: 8 VM IDs, 128 logical action units per independent root, fork splits remaining budget; 64 total snapshots, 64 history entries per state, 64 KiB canonical state, 16 virtual files and 16 memory keys, 4 KiB entry, 8 KiB event, 2048 audit rows with STOP reservation. SQLite max 8192 pages (default 4 KiB page in fresh DB, about 32 MiB; check actual page size). G processes use 5-second wall timeout and 2 CPU seconds, 1 MiB file limit, Linux address-space cap 256 MiB. macOS no claimed hard OS memory cap; logical limits remain. No network code; policy NETWORK=OFF, but it is not a system firewall or sandbox. Only pinned reviewed G and bounded data are supported. A malicious user with direct database/host access can alter controls and recompute hashes: trusted local operator boundary, no signature/authentication claim. Single writer via SQLite IMMEDIATE transaction; no resistance to hostile concurrent filesystem modification or real power-loss claim. On full/corrupt snapshot storage, fail closed; no invention of memory. STOP is manual, immediate per synchronous model, not an OS kill of arbitrary processes. No persistent service is started.

## Evidence and independent review
See formal/README.md for every required theorem and its scope; MathlibBridge.lean supports independent-uniform entropy and a no-guaranteed-gain counterexample. `docs/` and `reports/` contain繁中使用、英文研究、物理虛擬化部署方案、iPhone interface study and PayPal mock boundary. CI Python 3.12.10, pinned Lean 4.38.0-rc2 and Mathlib v4.24.0 separate environment. Historical ST19 remains ancestor; prior reused source provenance documented. No source changes to root G. A positive synthetic net balance is not FINANCIALLY SETTLED.
