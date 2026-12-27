# G–Ω ST05 — Ontological determinacy / 本體確定性
思想實驗：夢中創造 G，醒後忘記其內容，只保留其同一性或可不依賴特定內容而確立的構想。
We distinguish a uniform identity criterion from identification of an unknown individual.
The model uses finite lists of natural numbers, not full Turing machine semantics.
- recovery: a concrete uniform prefix codec has a left inverse.
- unique_given_code: a supplied representation uniquely identifies its source.
- underdetermination: two distinct sources satisfy recovery, so that property alone does not identify G.
- core_invariant / distinct_extensions: a fixed core can coexist with distinct external data.
- constant_observation: a fixed core observation is constant; under a normalized probability law its distribution is a point mass. Shannon entropy zero is an interpretation, not a new entropy theorem here.
No claim of absolute premise freedom, autonomous quine execution, arbitrary computational extension, or metaphysical proof. The original source is checked separately by byte length and SHA-256, not by a semantic refinement proof.
Reproduce: pinned Lean v4.38.0-rc2; run `lean -DwarningAsError=true formal/GOntologyST05.lean` from repository root. Inspect all printed axiom dependencies and the ST05 Actions job. CI status must be checked independently.
