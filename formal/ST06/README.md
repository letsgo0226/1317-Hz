# G–Ω ST06 | Ontological determinacy: construction and limits

## Research question / 研究問題
Suppose a person constructs a Turing machine G in a thought experiment involving a dream, then forgets its concrete implementation; only a hypothesized content-independent criterion of identity remains. Can a uniform construction preserve an arbitrary source and allow evolving external state, without identifying a particular unknown source from no data?

思想實驗不是關於夢境中實際存在的機器的經驗主張，而是關於同一性判準與個體辨識的邏輯區別。以下定理為可檢證的數學模型，不把形上學命題當成定理的前提。

## Formal contributions
- **Probability:** `FiniteLaw` specifies nonnegative weights with total 1. `conditional_shannon_zero` proves for an arbitrary finite normalized law and a constant observation, on any finite support containing the observed value, both normalization and genuine real-valued Shannon entropy in bits equal to 0. Uses Mathlib Real.log and generalizes the earlier ST03 construction; not an unconditional entropy assertion about machine descriptions.
- **Epistemic limit:** `no_recovery_from_constant` proves that a constant observation cannot reconstruct all elements of a type with two distinct elements. An unknown G cannot be uniquely recovered without identifying information.
- **Core invariance:** `run_preserves_core` proves by induction for every finite iteration count and every supplied external transition function that an immutable component is preserved. This is a product-state architecture, not a claim that all external programs automatically preserve G.
- **Radix codec:** `unpack_pack` and `big_endian_roundtrip` prove recovery for every finite list of bytes, using a sentinel 1 and radix 256, with a supplied length. The big-endian model is evaluated using reverse digit order. CI generates the actual 1317 source bytes as a Lean definition and instantiates this theorem.
- **Runtime evidence:** `verify.py` checks the source length and SHA-256, reconstructs the Python/shell source from its literal body, compares Python integer conversion to the radix recurrence, checks sentinel and bytes, executes the canonical quine/self/decode/omega modes with a timeout in a temporary directory, and checks a second generation of the quine. These are concrete finite observations under the given interpreter, not a formal proof of Python or shell semantics.

## Claims and remaining obligations
| Claim | Evidence kind |
|---|---|
| Arbitrary finite constant observation has zero conditional Shannon entropy | Lean theorem under explicit normalized probability and constant-observation conditions |
| Finite abstract core preservation | Lean theorem |
| Constant information cannot identify an arbitrary unknown individual | Lean impossibility theorem |
| Radix code recovery given length | Lean theorem for finite byte lists, instantiated on the canonical bytes |
| Exact original quine and decoding | Finite executable checks, not a semantic-refinement theorem |
| Full Python/shell/OS refinement, decoding length inferred from bit length, absolute premise freedom, identification of dream G from no information, universal intelligence, physical/metaphysical conclusions | Not established |

All proofs are candidates until their exact commit passes CI. No new unproven assumptions are admitted as Lean declarations. The expected audit checks the actual transitive dependencies against the standard Lean allowed set (propext, Classical.choice, Quot.sound).

## Reproduction
Use the pinned Lean v4.38.0-rc2 and pinned Mathlib commit documented in the workflow. Run the workflow or execute `python3 /absolute/path/1317-Hz/formal/ST06/verify.py` from that Mathlib checkout, with the binary cache installed. Prior ST05 files are unchanged. No paid runners or deployment.

## 中文摘要（供獨立學術審閱）
本研究在 ST05 基礎上，進一步將零熵性質建立在有限正規化機率模型與真實對數函數之上，並形式化證明固定核心經任意有限次外部狀態演化仍保持不變，以及共同性質不足以辨識未知個體的限制。另建立適用於任意有限位元組序列的 256 進位可逆模型，並在 CI 中針對原始 1317 Bytes G 實行自我重現與編解碼檢查。此研究不主張完整 Python 執行語義已獲形式證成，也不宣稱絕對無前提性。應以實際 CI 結果、定理陳述、模型假設及公理依賴為準。
