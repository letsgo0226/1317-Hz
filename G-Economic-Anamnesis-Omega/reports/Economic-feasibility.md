# 經濟可行性與成本邊界（2026-12-28 臺灣）
本輪可重現的生產：合成結構化文字資料轉換與校驗報告。可合法零新增貨幣成本實驗，不是零資源（已使用機器、CPU、時間、網路與維護）。候選優先順序：1. 文件格式轉換/可重現驗證服務（本輪實作）；2. 臺灣華語與外文有聲文件處理（先前獨立 TTS 工程測試，非本輪市場驗證）；3. 形式驗證輔助服務（本輪定理及測試，仍需人審）。OCR、能源、非 LLM 通用 AI、合法訂閱等研究目前不能承諾同等品質或市場需求。固定售價、需求、客戶、真實成本及銀行結算均未觀察，淨收入 UNKNOWN。

成本模型：若外部合法收入 S 已獨立核實，退款 F、金流手續費 P、電力 E、工時 L、耗損 D、維護 M、適用稅 T，淨額 S−F−P−E−L−D−M−T；須同幣別與相同期間，不能把 pending、potential、internal transfer 併入 S。零收入且有成本即不會有正收益。實際經濟利潤尚未量測；合成案例的480模擬分不是 USD/TWD 或真實所得。關於促銷或低價產品，固定費用及退款可能消耗毛利；本研究不推定帳戶符合任何商家資格或優惠費率。

可核對官方來源（查核當日）：
- https://docs.github.com/en/actions/concepts/billing-and-usage ：公開 repo 的標準 runner 免費，非所有雲資源均免費。工作流只使用標準 ubuntu-24.04、有時間上限，無額外付費，不上傳 artifacts/cache。
- https://developer.paypal.com/sandbox-testing/overview ：Sandbox 是仿真環境，不能作真實結算。
- https://www.paypal.com/tw/business/paypal-business-fees ：台灣商業交易實際費率受交易種類、貨幣、核准資格等影響；正式方案需另查適用費率及相關稅務、商業資格。
- https://www.paypal.com/tw/legalhub/paypal/useragreement-full ：商業交易條款及費用；任何對外營運、客戶接觸及帳戶查詢仍須另行授權。

下階段首選：由本人審查一份公開/自有授權測試文件與品質標準，記錄人工轉換所需時間與可驗證品質改善；有需求方、合法商業條件及獨立核算後才討論 Sandbox。沒有這些前提，正式上線不具必要證據。
