# G–Infinity–Ω finite timeline / resource / economic demonstration
This module is an offline bounded research prototype. Signed integer labels (−1,000,000..1,000,000) are simulated indices, not physical time. Negative/positive movement changes label only, not external history or cash. Snapshots can restore and fork alternative state; a single resource meter consumed by operations/unique scheduled work lives outside snapshots. A restore cannot replenish it. Equal full alternatives may merge by identity only; divergent states reject. No sum of alternate ledger balances is defined. A synthetic transaction id and funding reference remain reserved across restores and forks; exact same hypothetical event may replay in another alternative, but not duplicated within an individual ledger. Conflicting use is rejected. This is an in-process single-threaded supervisor interface, not durable or hostile-code sandbox; STOP irreversible for that instance. New independent instances are separate experiments, not extra copies of real resources.

## Local multi-process compute
Only bounded fixed mark, quine, omega tasks with explicit authorization and unique job ID execute; the actual immutable original G (1317 bytes / SHA-256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a) is independently verified by the prior GVM core. Before execution, a bounded aggregate batch cost is reserved; any admitted failed attempt remains charged and has no automatic retry. Exact cached request costs no further work; changed request with same ID is rejected. Worker count 1–4, max 16 jobs per batch, max 128 total resource units for the entire timeline instance. Uses concurrent.futures.ProcessPoolExecutor with spawn and exact result ordering. A fixed allowlist of pinned G subprocesses with time/CPU/memory guards from GVM executes locally; no network, external node discovery, access keys, hardware changes or remote deployment. This is local parallel simulation of distributed work coordination, not globally distributed computation or infinite physical computing capacity. Modeled resource units are not real CPU/wall-time/energy measurements. Supervisor is cooperative single-instance control, not concurrent asynchronous cancellation of running jobs; an admitted batch completes/fails before the STOP method is invoked.

## Economic counterexamples
- Zero available opening balance + no external receipt cannot fund a positive transfer.
- Every credit corresponds to an equal debit in prior synthetic ledger, aggregate fixed; root and branch are distinct alternatives, not additive assets.
- Assumed external production payment 4 from fixture-funded buyer with cost 5 to fixture supplier gives conditional net −1, not assured positive profit.
- Scheduling tasks, storing snapshots, moving indices, perfect information or local process results do not constitute settlement.
No live finance, actual payment provider, payment credentials, real earnings, foreign account, deployed network service or claims of time travel/physical infinite resources.

## Evidence and repetition
Python standard library only. Run from this module:

    python3 -B -m unittest -v
    python3 -B experiment.py
    sha256sum -c SHA256SUMS

11 test methods, including 49 signed-label combinations; resource cap/identity, snapshot/fork/merge, authorization, idempotency and cross-branch reference conflicts, local actual pinned-G execution & cache, STOP and zero/negative net countermodels. Experiment uses signed labels −3, 4 and restored 0; 10 scheduled jobs (eight mark, two-generation quine, omega), observed two distinct local worker PIDs, results ordered deterministically, cached retry does not consume budget; final 20/40 spent, 20 left. Distinct PID count may vary with scheduling; actual execution log is not a universal claim of speedup. Result JSON contains only synthetic fixture data. Prior source snapshots are exact bytes from GVM commit e42a7f971a61e6898a2d268fa3da6a0cd92c7ba5, verified with git tree/readback, no prior branch changes.
