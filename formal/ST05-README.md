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

## Integrated research dossier / 九階段研究說明
| Stage | Formal result or open obligation |
|---|---|
| 1 | Compatible: epistemic candidate set; no_unique_candidate shows non-identifiability. |
| 2 | recovery and unique_given_code: uniform criterion, conditional identification. |
| 3 | self_reconstruction: explicit data representation only; executable quine semantics open. |
| 4 | point_weight_self and endpoint_entropy_zero: Boolean endpoint model only; real Shannon entropy and normalization proof remain open. |
| 5 | evolve_preserves and distinct_extensions: arbitrary supplied external state map preserves core by construction. |
| 6 | underdetermination and constant_no_decoder: counterexamples to recovery from property alone. |
| 7 | byte_roundtrip: generic byte-list codec; CI checks actual original file size and digest. Full Python semantic refinement remains open. |
| 8 | Pinned Lean, warning-as-error, explicit axiom audit; inspect latest run. |
| 9 | This bilingual dossier and source are available for independent review; no claim of completed metaphysical proof. |

中文摘要：研究區分同一性判準與未知個體辨識。可逆表徵及核心保存具有明確的有限資料模型；反例說明僅憑共同性質不能唯一確定夢中 G。零熵部分目前僅為端點模型，不能取代實數 Shannon 熵證明；原始程式之完整語義對應亦尚未完成。請獨立審查定義、定理、公理與驗證紀錄。
