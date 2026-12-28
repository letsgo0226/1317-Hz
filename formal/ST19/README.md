# G–Ω ST19 · Dream Machine, Ontological Identity and Temporal Embodiment
Version 1.0 research checkpoint, 2026-12-28. A bounded computational and formal investigation. Canonical 1317-byte G remains unchanged.

## 摘要、判準與研究結果
夢境內容只作思想實驗的假設，而非現實物理資料。將 Gᵈ=Gʳ 的「可能」理解為有相容的抽象模型，不等於真的有跨世界連結。實驗已反駁共享固定點、長度、種子、可逆自編碼、鏡像傳遞性足以唯一識別源碼或全部行為。G′ 只把 p*p 換成 p+p；兩個程式皆 1317 bytes，G 的 SHA-256 為 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a，G′ 為 07c43427d42650425bf233c0b3ab108c3e90465d0bd7aa12e16e539b2b240e8f。mark 2 1 同為 4，mark 3 1 分別 9 與 6。不能由共同性質判定夢境 G 究竟是其中哪一個。

| 同一層次 | 定義與充分條件／不足 |
|---|---|
| Byte identity | 相同位元組序列；完整可信觀測比較充分，單憑固定長度、摘要不是數學上充分（摘要非全域單射）。 |
| Source-code identity | 約定語言、解碼與文字正規化後的來源文字相等；正規化可能丟失原始位元組差異。 |
| Behavioral equivalence | 在指定輸入、環境及完整觀測語義上有相同結果／終止行為；有限抽樣一般不夠。 |
| Observational equivalence | 對選定觀測函數族點對點相等；不是任意計算本體相等。 |
| Computational equivalence | 相同偏函數或明定的模擬關係及資源語義，並不等於同一物理執行個體。 |
| Structural isomorphism | 存在保留指定結構與運算的雙射；可以是兩個不同對象。 |
| Fixed-point identity | 各自為同一 Q 的固定點不推出彼此等同；Q 的唯一性須獨立證明。 |
| Ontological identity | 同一被指稱對象的同一性準則須先確立；型別相等、結構同構與 token 同一性分開，同一字串可以有不同程序個體。 |

萊布尼茲律（同一者不可分辨）與不可分辨者同一性的逆命題不可混用。對全域性質的結論也不能由有限觀測族推出；一般程式行為等價與終止不存在通用可決程序。若限定候選集合為 {G,G′}，且指定可信 mark 介面，單一二選一的 mark(3,1) 足以區分；0 個辨識位元不足，並不表示所有可能程式均可由一位元辨識。若候選世界之觀測 O 和待識別目標 T，目標可恢復當且僅當 O(w)=O(v)⇒T(w)=T(v)，等價存在解碼 f 使 T=f∘O；Lean 證明 target_factorization 涵蓋此充要條件。跨世界觀測所指稱的物理個體還需可驗證的橋接、來源和識別準則，目前 UNKNOWN。

## A–J coverage
- A/B: 兩個有限候選與強化抽象模型；實測 460 個程序呼叫、64 個 quine、2,178 個有序世代對、4 次交叉解碼、192 組 mark 輸入（63 組差異）。#print axioms 審閱另列於驗證輸出。Lean 模型並非 Python/Shell 解譯器語義精化。
- C: 同一固定點及左逆推出任何有限 i,j 的 D(E(G_i))=G_j；不能由相同資料辨識世代、完整歷史、過程中介狀態或物理時間。G′ 自編碼不同；相同解碼器不是相同內容。
- D: □P→P 在反身可達框架成立；◇P→P 即使反身仍有二世界反例。反模型：actual=false, dream=true, R universal, P(w)=(w=true)；◇P 真、P(actual) 假。語義真值樹同時展開 ◇P 與 ¬P，開分支，不能歸謬證成 P。若所有可達世界均相等才有 □identity；本文不假設此事。
- E/I: 若每一 n 個二元獨立選擇等機率，N=2^n，Hartley/Shannon H=log₂N=n；一成不變的 G 樣本 H=0（指定退化分布），H(U)>0 並不矛盾。無已知觀測的獨立新位元條件熵仍 1，互資訊 0；正支持有限模型下 H(T|O)=0 等同可確定 T，非全支持僅幾乎處處成立。外部觀測成本、可用性、誤差及候選完備性另外評估。UNKNOWN 在同一觀測纖維仍有不同目標時保留。
- F: T 作為假設性讀取算子；自洽方程需要明確 F,T,Φ 與定域。Bool 反轉無解、identity 多解、halving 有唯一解、Fin 3 的 1↔2 週期與唯一固定點 0 共存。迭代可逆並不意味物理時間倒流。後選模型必須保留失敗樣本；見 Primary-Literature.md。
- G: n 從 0 起，跨第 n+1→n 的流 f(n+1)=(n+1)a，f(0)=0。截取前 N 項（0..N-1），Σ(f(n+1)-f(n))=f(N)-f(0)=Na。內部轉移相消，淨流來自最外部邊界，不是無源守恆閉環。有限封閉系統非負餘額與有限資源不能無條件支持永久淨增；同時結算也先需要已授權的信用／資金條件，依序結算零餘額無第一筆正額支付。無限預存、外部補充、無透支、原子結算與有限資源是不同假設。正資訊增量不必然造成外部收入。
- H: |z|<1 時仿射序列 B_n=B₀+nr 之生成函數由歷史 ST10 證；(1-z)²ℬ(z)=B₀(1-z)+rz，極限讀出 r，對 r<0、0、>0 皆成立；不存在由此強迫 r>0。ST11 的 Abel 正規化常數反例說明丟失局部資訊，完整冪級數係數恢復則另需適用假設。史瓦西類比、Stirling、類黎曼譜與酉演化僅作數學研究；本輪不新增物理時空解或無條件金融映射。
- J: 25 指定定理全部為有明確定義的有限／抽象模型及條件推論；8 強化定理與 2 具體 examples。新增 Mathlib 實數分析獨立模組（4 定理，另行工具鏈）。定義、前提、證明可直接檢查 Lean；詳見 THEOREMS.md。現實夢境、因果橋、時間傳遞、金流及完整實體化仍 UNKNOWN／NOT IMPLEMENTED。

## Reproduction
From repository root, using Python 3 standard library only:
```sh
sha256sum 1317-Hz.sh
LEAN=/path/to/lean-4.38.0-rc2-linux/bin/lean sh formal/ST19/run.sh
```
Lean 4.38.0-rc2 Linux SHA-256 b812fbdacc61221f732a61f451e5a67a334e271a634272d4fca2f537a2e4f84a. Separate Mathlib module uses Lean 4.24.0 Linux SHA-256 b14f5e5159219dd1a1956c3b806813319f5e94ccd5bdfd56f54520609a5bb5ec, Mathlib v4.24.0 commit f897ebcf72cd16f89ab4577d0c826cd14afaafc7, pinned manifest. See CI workflow. The counterexample script creates temporary source copies only; the canonical file is verified before and after. No network, finance, service or persistent state in Python tests. No real bridge, no funds. Every observed execution is bounded; no unbounded guarantee.
