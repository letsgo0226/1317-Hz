# G–AKASHA–MULTILINGUAL–Ω v1.0

獨立啟動器 `~/G-multi`，與原有 `~/G` 並存；不改原始 G 或舊啟動器。不需要任何付費 API 或模型。原先的 .g-akasha/memory.sqlite3（若符合先前已驗證 schema）直接沿用，不搬移、不自動清空；未知舊版資料庫位置不自動搜索或遷移。安裝器不打開私人 SQLite，只核對公開程式檔。

預設 Online，預設語言 auto。使用 `/lang de`（德文）、`/lang fr`、`/lang ja`、`/lang el`、`/lang ar`、`/lang la`、`/lang zh` 或其他正規維基版本代碼；`/lang auto` 依部分字形猜測，拉丁字母或混合字形預設 en 並明示不確定，文字系統不是可靠語言偵測。zh-tw/zh-hant 映射 zh，不保證每個頁面輸出繁體。

- `/wiki Kant`：選定維基站點摘要。
- `/search Philosophie`：嘗試公開網頁搜尋；失效時明確退回該語言 Wikimedia 全文搜尋，不冒稱全網搜尋。
- `/xref zh Kant`：從目前文章查詢 Wikimedia 跨語言條目連結，顯示來源站點與目標站點；不是句子翻譯，也不保證同名概念完全等義。
- `/memory café`：Unicode NFC+casefold，最近1000筆記憶最多回傳10筆；輸入、原始儲存均保留，檢索正規化不覆寫原文。不支援無條件全語言語義檢索/生成/翻譯。
- `/online`、`/offline`、`/web https://...`、`/api https://...`、`/learn`、`/omega` 等舊功能維持。未明示搜尋的一般聊天仍詢問是否傳送查詢詞。資料不自動上傳，公開來源內容僅作資料，非指令。
- /clear 仍需輸入 CLEAR 才清除 shared SQLite，請謹慎。

Wikimedia 須有對應語言站點且對應服務可達，[公開站點代碼](https://meta.wikimedia.org/wiki/List_of_Wikipedias)；[Search API](https://www.mediawiki.org/wiki/API:Search)；[Langlinks API](https://www.mediawiki.org/wiki/API:Langlinks)。可顯示 Unicode 字元，不代表 iSH 字型可完整呈現每個書寫系統；不保證任意外部網頁可讀。既有 HTTPS + TLS/非公開位址/回應/步數限制、來源歸屬與人工授權保留。實體 iSH 未驗證；避免把條目原文或字面比對稱為通用 AI 理解。
