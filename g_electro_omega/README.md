# G–ELECTRO–Ω: offline synthetic arithmetic-only prototype
This folder demonstrates finite deterministic computation on abstract dimensionless integers. It contains no clinical dataset, device API, hardware driver, physiological model, stimulation program, treatment advice, or clinical inference. The name is a research label only. The HardwareOutput class is an immutable denial report, not a control interface; its enabled property always reports false. No external actions occur. The only subprocess invokes the exact immutable G interpreter to run a fixed finite gate.

## Model
SyntheticRecord(value, artifact) is a toy number plus explicit Boolean exclusion flag; synthetic(center, errors, artifacts) generates artificial numbers by addition. The sequence has no physical unit or chronology. The estimator uses exact Fraction arithmetic to calculate the mean of retained numbers and maximum absolute deviation from that mean. That spread is descriptive, not a probabilistic confidence interval, hidden-state error guarantee, physiology or evidence of effectiveness. All-artifact/empty inputs produce NO_ESTIMATE. Bound: 256 records and absolute integer values <=1000.

The counterexample has two different artificial centers and different additive offsets yielding identical records and zero observed spread. The hidden center cannot be identified from these records. The output cannot ground any general clinical or physical assertion.

## Native safety predicate
The six exact reported bits represent synthetic-only, read-only, permitted-reported, budget-reported, hardware-request and revoked-reported. Only 111100 may reach native terminal state 6 after six transitions. A hardware-request or revoked bit set to 1 cannot accept for any six-bit combination or step budget 0..6. There are twelve table transitions, with rejecting terminal state 7. The host wrapper fixes initial state/head/table, rejects malformed data and verifies expected terminal state, head and exact tape. All verdicts report external authority/execution/hardware output as false. Reported booleans are not independently established facts or real-time authorization.

Raw G, like any interpreter with this default blank semantics and bounded input scanning, may accept a four-cell tape 1111 (missing trailing zeros) or a valid six-cell prefix with extra tail. Strict wrapper rejects both; reproducible evidence in boundary_counterexamples.py. This is not a complete security proof or an isolated device deployment. Python host code is not a native TM table.

## Verify
python3 test_safety_gate.py -v
python3 boundary_counterexamples.py
python3 offline_simulator.py
sha256sum -c SHA256SUMS

The standalone copy resolves 1317-Hz.sh in this directory; repository layout uses its immutable parent-root file when present. The original is verified by SHA-256 on every native invocation; no source modifications.
