# 1317-Hz (G–Ω)

## A 1,317-Byte Self-Referential Computational Core: An Experimental Research Prototype

**Hengyu Shih (石恆宇) · Independent Research Project**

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
