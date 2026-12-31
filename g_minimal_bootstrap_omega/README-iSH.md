# G–MINIMAL–BOOTSTRAP–Ω v1.0

原始 G 1317 bytes 不變。緊縮 POSIX 自舉膠囊嵌入全文，先驗長度與 SHA-256，核對原生 quine、self/decode，再驗重建副本 SHA-256，才實際執行；臨時副本清理，沒有自我複製至外部。新膠囊 1698 bytes = 1317+381，先前 1805 bytes 保留；不是全球最短證明，也不是將外部模型和資料庫壓縮進 2 KB。

固定一行命令見已驗證的 VerifiedOneLiner.txt。新模組位於 ~/.g-bootstrap/minimal/current；舊 ~/.g-bootstrap/current（如存在）不修改。沿用既有 ~/.g-akasha 的固定相容版本與 ~/G，以 SQLite 保存私人記憶、公開 HTTPS 唯讀檢索；不會覆寫原記憶。若存在不同版或不相容啟動器，失敗而保留。全新安裝從膠囊本地重建 G，並委派已驗證的 Akasha 安裝器，外部 Python、資料庫、模型、作業系統不是膠囊的一部分。來源驗證不等於內容正確；通用 LLM 未配置。AFCC 未證。

啟動：`~/G`。輸入 /offline 預設的線上模式切成離線（沒有背景網路）；一般文字外部搜尋前明示/確認。單獨原生自舉：`sh ~/.g-bootstrap/minimal/current/capsule.sh omega`。同樣的固定命令可重裝，僅接受獨立公布的 commit/安裝器 SHA，禁止浮動 branch 執行。

原生 G 的有限磁帶轉碼使用 1/2 表資料、3/4 表編碼、0 表空白。實際轉移表將位元符號逐格改寫並逆轉，另有七描述符標記，不等同生成自然語言、真實網路請求或外部授權。Lean 只證明抽象符號/序列與數值界限；G 真實執行由測試獨立查核。

A 原生有限生成、不需網路；B 已驗證網路載入；C 混合本地膠囊重建與驗證下載。size_report 分開列安裝指令、載入器、種子、膠囊、下載 payload、安裝後檔案、時間及宿主峰值 RSS。實機 iPhone 尚需驗證；Alpine i386 是 Linux 相容環境。
