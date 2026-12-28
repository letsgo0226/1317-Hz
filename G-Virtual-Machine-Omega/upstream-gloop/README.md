# G-Loop 1.0 ｜離線美元餘額觀察器

解壓後在 macOS 或 Linux 終端機切換到本資料夾。需要 Bash 與 Python 3.10 以上，無需第三方套件、金鑰或網路。

    python3 loop.py
    python3 loop.py snapshots sample1.json sample2.json
    python3 -m unittest -v

第一行跑五期模擬，第二行比較兩個虛構的 PayPal 格式快照，第三行重跑測試。tests.txt 是開發時的測試結果。

## 自訂資料
複製 demo.json，保留最外層的期間陣列。每期可為空陣列或多筆 [唯一事件編號, 類別, 正整數美分]。receipt 加款，fee、refund、cost 扣款。每筆扣款另用獨立編號。不得將已扣手續費的淨收款再扣一次費用。以 python3 loop.py my.json 讀取完整歷史。重播相同事件只計一次，衝突則停止。每次從頭重建，不儲存上次狀態。費用純屬假設。

快照模式按時間先後讀取本機 PayPal List Balances JSON，需同一 account_id、帶時區的 as_of_time 及唯一的 USD available_balance。只比較快照差額，不會驗證真偽、歸因利潤或與模擬資料合併。請將私人資料留在本機。格式參考 https://developer.paypal.com/api/transaction-search/v1/balances-get/

## 回饋
每期執行原始 G 的 quine，檢查雜湊與逐位元組相等，再由下一代 G 的 run 依轉移表更新提示。下降時提示核對，持平延續原提示，上升回到觀察。提示僅供參考，上升不代表前次異常已解決。Python 計算變動，G 不更動帳款。此工具不常駐、不連網，無法收款、保證獲利或代替 PayPal 帳本。

G 來源 https://github.com/letsgo0226/1317-Hz/blob/main/1317-Hz.sh
