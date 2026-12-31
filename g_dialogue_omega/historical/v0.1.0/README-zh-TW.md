# G–ASSIST–Ω 0.1.0
本私人研究原型參考頂尖 AI 助理的功能介面，**完全不呼叫 LLM、不載入模型及不使用付費 API**。這不是通用自然語言生成或 AGI，且不宣稱所有能力由原始位元自發生成。

固定底層來源：letsgo0226/1317-Hz commit f8afbd5e7ab10a45358c4e0a76b1ea0656bbb86b / g_lang_omega/online。31 個檔案依已固定 SHA-256 manifest 回讀驗證；1317-Hz.sh 仍為 1317 bytes、SHA-256 94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a；原生 quine 與 codec 重建相等。包內新增 assistant.py 為 **host 實作**，不是 G 內建智慧。Boolean gate 真值表實際由 G.run 運算，宿主只組合、枚舉及比較；G-LANG 原有有限型別編譯器保留。

## 在 iSH 使用（本次未真機驗收）
1. 將 ZIP 存到 iSH 實際可讀的資料夾。使用既有 Python3（建議 3.9+）與 unzip、sha256sum。若沒有 unzip，可使用 iSH 已有的 apk 免費套件；不要執行不明遠端腳本。
2. 先核對交付訊息提供的 ZIP SHA-256；在 ZIP 所在的終端目錄執行：

       test ! -e "$HOME/.g-assist-v0.1.0" && unzip -q G-ASSIST-OMEGA-v0.1.0.zip -d "$HOME/.g-assist-v0.1.0" && sh "$HOME/.g-assist-v0.1.0/G-assist" --selftest && sh "$HOME/.g-assist-v0.1.0/G-assist"

3. 後續啟動：

       sh "$HOME/.g-assist-v0.1.0/G-assist"

不改動既有 ~/G、不替換既有 ~/.g-online/current。沿用 ~/.g-online 記憶與使用者已保存的 ONLINE/OFFLINE 選擇，已有資料庫不清除。先以另行迭代的啟動器使用，若要合併正式 ~/G 需另外進行安全遷移與真機驗收。
初次未設定者仍預設 ONLINE；若網路探測失敗實際顯示原因。本次雲端測試 DNS 解析失敗（ONLINE_UNAVAILABLE），不可視為已連網；iPhone 執行 /testnet 自行驗收。原有 /web /wiki /search 會依隱私政策逐次確認公開查詢，網路資料為資料不是指令。原有搜尋引擎及全網覆蓋並未驗證，Wiki 只是備援。

## 範例
- /tools — 功能及執行來源
- /calc 0.1+0.2 或 計算 1/3+1/6 — 精確有理數，host；不是 G 原生算術
- /logic p or not p — G 原生 AND/OR/NOT、有界真值表；最多3個命題變數
- /run return 1+2 — 既有 G-LANG 編譯器；實際 G 原生轉移
- /workspace — 建立並顯示 ~/G-workspace，將自己授權的可信任檔案放入
- /inspect demo.txt — 檔案行數、字元及雜湊
- /find demo.txt | 康德 — 最近相關文字摘錄、行號和檔案 SHA，僅詞彙匹配
- /csvstats data.csv | price — 精確計算數值列總和、平均、最小最大，明確列出缺值及無效值
- /plan research 或 /plan data — 固定檢查清單，不自主執行
- /status /testnet /online /offline /help /stop
原有的知識庫、/learn、/memory、/ontology、/axis、/provenance、/lang、/compile、/tm 等保留。自然語言只支援明確規則（計算、真值表、calculate）及已保留的檢索，不假裝全面理解任意語言。

## 安全界限
不使用 eval、exec 執行輸入、不自動執行 shell、不呼叫 LLM、不讀任意路徑；新增本機文件工具限定工作區下單一檔名、最多2MiB、UTF-8 TXT/MD/CSV/JSON、拒絕 symlink；CSV 20,000行上限。這不是針對惡意本機使用者的完整沙箱。只使用自己有權限的資料。新增工具不發送文件內容。既有網路介面預設唯讀並保留對普通外部查詢的確認邊界。
## 驗收
10 個 Python unittest 全數成功；實際入口演示精確有理數3/10、命題矛盾、CSV mean 5/2、G-LANG 1+2=3（4 次 G.run）與 /stop。31 既有檔案回讀雜湊通過，原始 G 未變。雲端 Linux Python 3.12.16；iSH Alpine 3.14 x86 實機未測；未新增 Lean 形式證明。原始網路實測本輪失敗（DNS），需真機驗收。
本原型私下交付，不發布新 GitHub commit，不涉及付費。
參考的功能類型：https://help.openai.com/en/articles/9260256-chatgpt-capabilities-overview
