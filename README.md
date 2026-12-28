# 1317-Hz (G–Ω)

## A 1,317-Byte Self-Referential Computational Core: An Experimental Research Prototype

**Hengyu Shih (石恆宇) · Independent Research Project**

## Lean verification · 形式驗證

**Two successful runs on 2026-12-26** · 兩次驗證均通過。以下紀錄對應各自的固定版本，並非 `main` 的即時驗證狀態。

| Stage | Verified scope | Evidence |
| --- | --- | --- |
| ST02 · 原始碼長度 | CI checked the source SHA-256. Lean proved `publicG_byte_count` for the embedded string (1,317 UTF-8 bytes) without axioms. | [Passed · 51935340152](https://github.com/letsgo0226/1317-Hz/actions/runs/51935340152) · [Workflow at b2b3215](https://github.com/letsgo0226/1317-Hz/blob/b2b3215ec2ae273d34db865baeb379dc14e0c2d6/.github/workflows/g-omega-lean-st02.yml) |
| ST03 · 34 項定理 | CI matched the embedded source byte for byte. Lean compiled 34 theorems and the verifier checked their axiom dependencies. | [Passed · 51937251835](https://github.com/letsgo0226/1317-Hz/actions/runs/51937251835) · [Lean source at 7aa271c](https://github.com/letsgo0226/1317-Hz/blob/7aa271c20acfc8e887ea07cd463bb09bb46223ab/formal/ST03/G-Omega-Omega-01-Fix%282%29.lean) |

**What the proofs cover.** ST03 includes byte encoding, bounded execution in a Lean model, and entropy of a point mass. The [audit script](https://github.com/letsgo0226/1317-Hz/blob/7aa271c20acfc8e887ea07cd463bb09bb46223ab/formal/ST03/verify.py) permits only `propext`, `Classical.choice`, and `Quot.sound` as dependencies. The [ST03 workflow](https://github.com/letsgo0226/1317-Hz/blob/7aa271c20acfc8e887ea07cd463bb09bb46223ab/.github/workflows/g-omega-lean-st03.yml) pins Lean 4.38.0-rc2 and the Mathlib revision and gives the reproduction steps.

ST02 證明嵌入字串的長度。ST03 涵蓋位元組編解碼、有限步執行模型與點質量分布的熵等性質。兩次驗證均未證明實際 Shell／Python 程式與 Lean 模型在所有輸入下等價。下文的解析延拓仍待形式化。

## Abstract

This repository presents a compact, self-referential computational research prototype implemented in exactly 1,317 bytes using a shell-compatible Python 3 program.

The prototype integrates source-code reproduction, reversible integer encoding, integrity verification, numerical mappings, and bounded Turing machine simulation within a single computational core.

The purpose of this project is to investigate the relationships between self-reference, computability, program representation, and reproducible computational verification.

The present implementation is an experimental research artifact rather than a claim of a novel universal computational model or artificial general intelligence.

## 中文摘要

本研究提出一份精確為 1317 Bytes 的自指計算原型，整合程式自我復現、可逆整數編碼、完整性驗證、數值映射與有限圖靈機模擬等功能。

研究旨在探討自指性、可計算性、程式表示及可重現計算驗證之間的關係，並作為計算哲學與電腦科學跨領域研究的實驗性基礎。

## 1. Research Objectives

- Investigate computational self-reference through exact source reproduction.
- Examine reversible representations of finite byte sequences.
- Explore bounded execution of Turing machine transition systems.
- Establish reproducible computational verification procedures.
- Investigate potential relationships between computational theory and philosophy.

## 2. Computational Architecture

```mermaid
flowchart TD
    G["G–Ω · 1,317-byte computational core"] --> S["Self-reference"]
    G --> E["Reversible encoding"]
    G --> I["Integrity verification"]
    G --> T["Bounded computation"]
```

## 3. Mathematical Representation

Let $b$ be a finite byte sequence. The encoding function is defined by:

$$
E(b)=\operatorname{int}_{BE}(01_{\mathrm{hex}}\Vert b)
$$

For integers within the image of the encoding function, the decoding operation removes the leading sentinel byte:

$$
D(E(b))=b
$$

The computational representation supports reversible encoding without requiring the original byte length as a separate parameter.

### From byte recovery to analytic continuation · 解析延拓（待形式化）

The ST03 theorem `encode_decode_general` recovers a byte list given its encoding and length. A separate mathematical question is whether the same bytes can be recovered from Taylor coefficients.

Let $N=1317$ and let $g_n$ be byte $n$ of the source, starting at zero. **Choose periodic repetition** of these bytes. For $|z|<1$, summing the geometric series gives

$$
\mathcal G(z)=\sum_{j=0}^{\infty}g_{j\bmod N}z^j
=\frac{\sum_{n=0}^{N-1}g_nz^n}{1-z^N}.
$$

The rational expression gives a single-valued meromorphic continuation. Along a closed path based at zero that avoids its poles, continuation returns the original germ. Its first $N$ Taylor coefficients recover the source in order.

$$
g_n=\frac{\mathcal G^{(n)}(0)}{n!},\qquad 0\le n<N.
$$

週期重複是此模型的假設。沿避開極點的閉合路徑回到原點後，可由前 1,317 個泰勒係數取回原始位元組。這項推導適用於任意固定長度的非空位元組序列，尚未納入上述 Lean 驗證。

## 4. Command Interface

| Command | Description |
| --- | --- |
| `quine` | Exact source-code reproduction |
| `self` | Encoded integer representation of source |
| `decode` | Decoding of valid encoded values |
| `omega` | Encoding-decoding consistency check |
| `seed` | Project's philosophical statement |
| `mark` | Numerical mapping |
| `run` | Bounded Turing machine simulation |

## 5. Reproducibility

Requirements: a POSIX-compatible shell and Python 3.

```sh
wc -c 1317-Hz.sh
sh 1317-Hz.sh omega
sh 1317-Hz.sh quine | cmp - 1317-Hz.sh
```

**Verified observations**

- Source length: exactly 1,317 bytes.
- Exact self-reproduction: passed.
- Self/decode round-trip: passed.
- Encoding consistency: True.
- Bounded execution example: passed.

These are observations from finite tests, not universal proofs of computational behavior.

## 6. Source Integrity

Algorithm: SHA-256

```text
94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a
```

[Fixed source revision and provenance](https://github.com/letsgo0226/1317-Hz/blob/429aa569c3b3a43d4e85219b62c1f46e9129e14d/1317-Hz.sh)

## 7. Research Limitations

The current implementation does not establish:

- A decision procedure for the general halting problem.
- A proof of computational superiority over existing systems.
- Artificial general intelligence.
- Novelty or eligibility for patent protection.

Further theoretical analysis, independent verification, and prior-art investigation are required.

## 8. Academic Discussion

Constructive criticism, independent verification, and interdisciplinary academic discussion are welcome.

## Research Philosophy

*Cosmic Love Is The Solution For Everything.*
