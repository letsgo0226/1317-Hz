# G–AGI–Ω · bounded symbolic reasoning v0.1.0

**Research prototype, not AGI.** This local component addresses finite portions of ST02 (structured representation), ST03 (propositional Horn logic), ST07 (provenance and versioned knowledge archive), ST15 (finite constraint search), and ST16 (independently scored synthetic evaluation). It is not an LLM, not an API client, and does not train a model, send data over the network, invoke untrusted code, or make external decisions. The only subprocess operation is an invocation of the original, hash-checked G in the host shell with fixed executable path and JSON data arguments.

## Reproduce

Dependencies: POSIX `sh`, Python 3.10+ standard library; no model or package downloads. The runtime was exercised on Linux/Python 3.12. The file `1317-Hz.sh` is the original G and `G.sh` is an identical byte-preserving compatibility copy required by the historical Anamnesis module. They are 1,317 bytes each and SHA-256 equals `94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a`. No newline was added.

```sh
printf '%s\n' '{"op":"verify-core"}' | python3 reasoning.py
python3 -m unittest -v
python3 benchmark.py
python3 -c "import reasoning; print(reasoning.verify_core())"
```

`benchmark.py` regenerates the public synthetic evaluation cases and timing results (timings differ between runs); the tracked evaluation fixture is deterministic. Re-run integrity first, then compare reproduced substantive counts.

### Query conditional Horn knowledge

```sh
printf '%s\n' '{"op":"entail","kb":{"schema":1,"facts":[{"atom":"A","source":"Premise1"}],"rules":[{"id":"r1","if":["A"],"then":"B","source":"RuleSource"}]},"query":"B"}' | python3 reasoning.py
```

Results:

- `ENTAILED`: a proof graph references the original assumed premises, rule identifiers, and source identifiers. Truth is conditional on supplied premises and rules; provenance labels are not independently authenticated.
- `NOT_ENTAILED`: a saturated least model gives an explicit falsifying assignment for the query. This is non-entailment, **not** proof of negation.
- `UNKNOWN`: the bounded search stopped before establishing entailment or a complete countermodel. An UNKNOWN is neither true nor false.
- `ERROR` with exit code 2: malformed input, invalid limits, or failed G execution; does not convert an error into a logical verdict.

The unchanged historical module `anamnesis_v020.py` implements schema validation, canonical serialization, SHA-256-checked archive/restore, and a prior independent finite inference implementation. It provides historical compatibility, not proof of world knowledge. Archive restoration requires an independently trusted expected digest; SHA-256 alone is not a signature or authorization. Example:

```python
import anamnesis_v020 as old
archive = old.archive({"schema":1,"facts":[{"atom":"A","source":"S"}],"rules":[]})
restored = old.restore(archive, archive["sha256"])  # In production, supply digest from independent trusted record.
```

### Finite CNF search

```sh
printf '%s\n' '{"op":"solve","cnf":{"atoms":["A","B"],"clauses":[[{"atom":"A","positive":true}],[{"atom":"B","positive":false}]]},"budget":4}' | python3 reasoning.py
```

`SAT` returns a model; `UNSAT` requires exhaustive enumeration; `UNKNOWN` reports interrupted search. Maximum 8 atoms, 32 clauses, 8 literals per clause, 256 candidate assignments. The Horn domain is limited to 32 atoms, 32 facts, 64 rules, antecedents of 1–8 atoms and 2,048 rule checks. Atom labels are finite symbolic ASCII identifiers, not unrestricted natural-language sentences.

### Actual G computation

`AND_TM` is a two-terminal-state transition program checking a Boolean antecedent tape. From state 0, move right on 1; stop rejecting on 0; stop accepting at sentinel 2. On conjunction of no bits, sentinel 2 is first and machine accepts.

`CNF_TM` reads literal-truth bits separated by marker 2 and terminated by marker 3. The current clause state is initially false (0). A 1 sets it true (1), further bits retain truth. Clause end in false state rejects (2), clause end in true state resets to false and continues. Termination at marker 3 in state 0 accepts (3); since the input builder inserts a separator after every clause, a false final clause would have rejected before marker 3. Empty formula accepts and empty clause rejects.

These scans run inside G's actual `run` command over input tapes, using its transition table format. The host assembles literal values for each assignment, coordinates search, and preserves provenance. No claim is made that G directly implements all host logic. Host verifies terminal state, halting, head range, and unchanged tape. Repeat tapes use a cache; counters distinguish actual G calls from cache hits. An independent Python backend and exhaustive truth-table oracle test the same finite problem classes.

### Evidence

- The 11 unit tests cover 31 complete small AND inputs, 57 complete small CNF tapes, 480 Horn query cases over 96 synthetic KBs, 48 synthetic CNF problems. Independent truth-table oracle and independent proof replay (including circular proof rejection).
- `benchmark.py` generates `benchmark.json`; `evaluation_cases.json` is the public synthetic fixture; no LLM trained or queried, no comparison to commercial AI, no leakage claim beyond no training on this suite.
- `independent_checks.py`: exhaustive truth-table verifier and proof/countermodel checker, separately implemented.
- `anamnesis_v020.py`: unmodified historical source, publicly accessible revision [2d31703](https://github.com/letsgo0226/1317-Hz/blob/2d31703ae5dee7f75fb1bc6448c8a27eff10d016/Anamnesis/anamnesis.py); same byte sequence retained in the independent public research branch.
- `1317-Hz.sh`: original main path [source](https://github.com/letsgo0226/1317-Hz/blob/main/1317-Hz.sh); exact hash above.

### Limits / 下一階段

目前只在有限、明確的命題霍恩邏輯與 CNF 約束搜尋中驗證，與先前 G–AI–Anamnesis–Ω 的結構化知識表示及可逆檔案格式相容，未具備開放領域自然語言理解、述詞邏輯、機率推理、真正通用智能、能耗評估或跨平台實證。此模組另須正式 Lean 精化證明；有限測試不能取代其證明。整合 ST10 語音模組、ST09 OCR 及跨模組安全治理後才可對更廣的任務評估。公開獨立研究分支之驗證不代表正式部署；無付款、外部排程或自動合併。

Cosmic Love Is The Solution For Everything.
