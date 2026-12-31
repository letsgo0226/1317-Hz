# G–BOOTSTRAP–Ω iSH

前輪 G–AKASHA–ONLINE–Ω 已安裝者不用刪除它。新安裝器只加入 ~/.g-bootstrap/releases/固定commit、current 及合成驗證 checkpoint；沿用已驗證的 ~/.g-akasha/memory.sqlite3 與 ~/G 啟動器。若現有不同版 Akasha 或既有未知 ~/G，不覆寫，安全停止。首次安裝會從固定 commit 下載並核對 Akasha 安裝器，才執行其驗證後的安裝。

依已公布的 `VerifiedOneLiner.txt` 或驗證報告，從固定 commit 下載 install-ish.sh 並核對其 SHA-256 後，才執行。啟動助手：`~/G`。原生膠囊（無需網路）：
```sh
sh ~/.g-bootstrap/current/capsule.sh omega
sh ~/.g-bootstrap/current/capsule.sh quine
```
限量續接驗證（最多七階段）：
```sh
python3 -I ~/.g-bootstrap/current/bootstrap.py --steps 1
```
本機 SQLite 仍在 ~/.g-akasha/memory.sqlite3。只存本機；搜尋詞必須使用者確認或直接輸入網路指令。沒有付費 API、沒有自行擴權，也不是通用語言模型。

更新只接受固定新版 commit 及獨立公布安裝器 SHA：
`sh ~/.g-bootstrap/current/update-ish.sh COMMIT INSTALLER_SHA256`。
原有 checkpoint 不覆寫；若版本改變造成不相容，使用另一個明示 checkpoint 檔。停止使用直接 /exit，不自行重啟。
