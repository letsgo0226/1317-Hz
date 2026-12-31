# G–AKASHA–ONLINE–Ω 1.0

iSH / Alpine Linux 的私人本機檢索助手。原始 G 仍為 1317 bytes，不是 LLM、不是已取得阿卡莎紀錄；AFCC 未證。網頁、API、SQLite 與自然語言檢索皆屬外部 Python 介面，不是已編譯的純圖靈機。原始 G 的有限運算才直接使用 G。

## 安裝
從已審查的固定 Git commit 取得 install-ish.sh，並以獨立公布的 SHA-256 核對後才執行：`sh install-ish.sh COMMIT`。**不可用 curl | sh 或浮動分支網址。** 安裝器自帶清冊 SHA-256，逐檔檢查，另驗原始 G 的長度、SHA、quine、codec、omega。缺少 Python/SSL/SQLite 時在 Alpine 使用 apk 安裝簽署套件；軟體版本以 Alpine 當前倉庫為準。若無 root 或 Alpine 套件來源不可用，清楚失敗。不需付費 API，不需要 pip。

啟動：`~/G`。預設上線，輸入 /help 查看全部指令。一般文字先找私人 SQLite，無匹配時明示並詢問是否將文字送給公開搜尋網站；/search、/web、/wiki、/api 是使用者直接要求的唯讀 GET。搜尋先試 DuckDuckGo HTML，無結果或遭拒時改用維基搜尋並標明（不是全網搜尋）。/wiki 使用 Wikimedia 公開 API，中文查詢選中文維基。無一般 LLM 推論，回答是來源明確的摘錄；Python compose_answer 可傳入自訂本機 callable，但 CLI 不自動配置或呼叫任何模型。非通用答案，事實仍須自己核實。

## 網路與資料
只接受公開 HTTPS（不支援明文 HTTP）、443、無內嵌認證或敏感常見查詢鍵。解析所有位址並排除非公開位址，直接連已檢查的 IP、驗證 TLS 憑證與主機名；重新檢查每一重導向。無代理、無 cookies、無 API token。每個 socket 8 秒，命令最長 30 秒；最多 3 次重導向及 512 KiB 每個回應，每次 GET 間隔至少 1.25 秒。網站可以拒絕或改版，搜尋結果不是獨立閱讀的文獻；禁止以網頁內容執行指令。沒有背景網路、付費或資料自動上傳。不要將秘密輸入網路指令。

/learn 文字手動保存，/learn last 明確保存上一輪檢索，/memory 搜尋。唯讀查詢本身不寫記憶；本機筆記永久保存在 ~/.g-akasha/memory.sqlite3（權限 0600，非加密），版本更新不會觸碰它。/clear 須逐字輸入 CLEAR，僅清除本機筆記，不會刪除備份，不能保證底層媒體資料無法復原。使用者可以自行備份該檔案（先退出應用）。

/run [q,h,t,r,n] 使用原始 G，有步數（100000）、初始帶與轉移數（各4096）、整數、命令長度與執行時間上限；不保證所有機器能在預算內停機。/encode 與 /decode 對 UTF-8 文字作與 G 同型 sentinel 編碼，並非壓縮/加密。/self、/quine、/omega、/seed 是原始 G 實際命令。

## 更新與復原
`sh ~/.g-akasha/current/update-ish.sh NEW_COMMIT NEW_INSTALLER_SHA256` 只接受固定 SHA，下載核對後執行安裝器，重新核對每檔。舊版本與記憶保留，最後以原子連結切換 current。若失敗則保留現有版本。回滾：`sh ~/.g-akasha/current/update-ish.sh --rollback`（已有上一版本才可用）。同版重裝不改資料；若 ~/G 已有非本程式內容，拒絕覆寫。若意外中斷留下 install.lock，先確認沒有執行中的安裝程序再由使用者自行移除該空目錄。

## 移除
`sh ~/.g-akasha/current/uninstall-ish.sh`，輸入 UNINSTALL 確認，移除可辨識的 ~/G 及 current/previous 連結；保留私人記憶及舊程式檔備份，避免未經同意刪除資料。此後可以重新安裝並恢復記憶。

Linux/POSIX、Alpine 相容性測試與真實 iPhone iSH 實機測試不同。請依驗證報告所列實測範圍判讀。
