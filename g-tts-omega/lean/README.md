# G–TTS–Ω formal and finite validation — v0.1

**Lean 4.19.0**, verified locally with actual release compiler (commit
6caaee842e94), Std only, no Mathlib needed for this bounded model. No new axioms,
no active proof placeholders. Each of 18 theorems has a separate `#print axioms`,
whose output permits only built-in `propext` and `Quot.sound`. The main file also
checks 11 concrete examples; the generated test file checks another 60
equalities, two per text vector.

## Scope

- **Integer codec**: prefix-1 big-endian byte coding, including zero bytes.
  The decoder uses an explicit finite fuel budget. For any valid byte list,
  any fuel at least the list's length recovers it; this implies injection
  and independence from excess fuel.
- **Source metadata**: byte offsets remain contiguous. Automatically assigned
  offsets preserve each payload, the concatenation and total byte length.
  An actual segmentation executing in an application must independently
  establish its source subdivision premise.
- **PCM**: concatenation preserves the signed 16-bit integer bound and the
  exact sample count; this does not establish audio fidelity.
- **Concrete tests**: the original `1317-Hz.sh` is preserved exactly.
  SHA-256, byte length, Git blob SHA-1, quine, self, decode and omega checked.
  Python independent integer implementation, actual G CLI and 60 Lean
  equality checks compare 30 multilingual valid-UTF-8 vectors. A further
  3,906 finite abstract byte inputs from the alphabet {0,1,127,128,255}
  of length 0–5 were exhaustively checked. Three invalid UTF-8 sequences
  recover in the abstract model but are explicitly rejected by G's CLI;
  raw byte invertibility is distinct from valid text output.

Not a proof that the actual shell/Python runtime refines Lean in every case.
No proof of speech naturalness, clear pronunciation, linguistic correctness,
audio reversibility, cryptographic collision resistance, or physical
implementation follows. The model uses no human data or private documents.

## Reproduce

Use actual Lean 4.19.0 on a compatible computer and Python 3. Then:
```sh
./verify.sh
# or LEAN_BIN=/path/to/lean ./verify.sh
```

The verification script requires no network or external AI API. The core
is the exact bytes retrieved from the public authorized reference
`https://raw.githubusercontent.com/letsgo0226/1317-Hz/main/1317-Hz.sh`
and matches the provided canonical identity. The compiler was downloaded
from `https://github.com/leanprover/lean4/releases/tag/v4.19.0`.
Earlier failed proof attempts are retained separately; only corrected active source is included here.

## 驗證範圍

本套件實際編譯 18 項定理、11 項內建例及 60 項具體計算等式。
驗證 G 原始 1317 Bytes、SHA-256、Git Blob、quine、自我編碼、解碼與 omega。
在數學層證明有效位元組的前綴整數編碼、有限解碼、單射性、分段與位元組偏移、
PCM16 有界性及長度完整性。任意語音波形並非原文的通用可逆表示；
實際語音發音與自然度須以獨立實驗評估。歷史失敗與修正後編譯記錄另行保留。
