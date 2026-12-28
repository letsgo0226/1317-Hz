# G–Knowledge–Life–Ω — v0.1.0
萬有知識自由與生命延續系統｜2026-12-28 (UTC+08)

公開研究原型，基於 G–Infinity–Ω。原始 G 與 main 不變；73 具名 Lean 定理（Lean/Mathlib 4.24.0）、25 個本地 Python 測試已通過；這次提交的公開 CI 結果須另行查核。非臨床療效、永生或全球部署證明。

- [研究報告（本地驗收歷史快照）](reports/RESEARCH.md)
- [G–Infinity 唯讀稽核](audit/READONLY-AUDIT.md)
- [學術出版制度](knowledge/POLICY-REPORT.md)、[地區比較](knowledge/COUNTRY-COMPARISON.md)
- [人體證據與哲學](life/README.md)，[資料庫](life/evidence.json)
- [形式化數學](formal/README.md)
- [多語無障礙有界原型](access/README.md)
- [本地驗收紀錄](integrated-final.log)、[正式 CI](../.github/workflows/knowledge-life-omega.yml)

公開內容不含完整書籍、模型權重、音檔、私人資料或本機快取；保留合成測試程式、摘要、失敗與成功紀錄。歷史報告中的未獲授權/未執行 CI 標記反映其撰寫當時而非本提交狀態。未量測音質、未建立臨床最優方案，未證實生物永生。

```sh
cd KnowledgeLifeOmega
python3 -B verify_all.py --skip-media
# pinned Lean/Mathlib ready:
python3 -B verify_all.py --lean /ABSOLUTE/bin/lean --mathlib /ABSOLUTE/mathlib --skip-media --core ../1317-Hz.sh
```

公開 CI 僅驗證數學及合成離線測試。媒體/全文重現須自行核對授權、依賴與檔案；未包含的資料不視為通過公開 CI。
