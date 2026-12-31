# G–ECONOMY–Ω v1.0 — financial/governance research only
中文：免費社群核心為治理目標，不是已完成開源授權或永續營運保證。無外部動作、付款、帳戶查詢、部署、授權修改。公開程式碼研究資料不含私人資料或憑證。所有模型為離線虛構資料，真實市場需求、成本、交易及可用資產均 UNKNOWN。

## Reproduce
Python standard library: `python3 -B -m unittest -v test_economy.py`; `python3 -B build_scenarios.py` regenerates the static model. Lean 4.19.0: `lean -DwarningAsError=true g_economy_omega.lean`. The six names concern a one-step abstract policy state, not byte integrity, access enforcement, confidentiality, real billing or legal compliance. Axiom log gives actual dependencies.
Cost model includes fixed, per-free-user and per-paid-user components for compute, model, storage, network, security, maintenance, legal and research; explicit expected refund, gross fee, risk reserve and fixed withdrawal assumptions. USD cents are exact rationals, no real currency conversion/rounding. Accountability is algebraic across a simplified synthetic month; buffer is not computed taxes. No empirical data. Per-paid-unit margin is after variable paid costs and assumed fee/refund/reserve, excluding fixed costs/free units. Break-even for given fixed assumptions uses ceiling where positive. Negative net is preserved, zero demand and nonpositive margin tested.

| Fictional monthly scenario | Paid / free | Net after reserve USD | Break-even paid |
|---|---:|---:|---:|
| Conservative | 10 / 1000 | -75.52 | 51 |
| Base | 100 / 1000 | 126.80 | 43 |
| Optimistic | 300 / 2000 | 547.40 | 59 |

These are mathematical examples, not forecasts. Demand is unknown; fee and operating assumptions not verified actual bills. The reserve is a synthetic risk buffer (refund separate); actual dispute, foreign exchange, tax or maintenance costs may differ. Withdrawal $1 synthetic even if zero paid units is a deliberately conservative fixed stress cost, not an actual transfer. A free installation may use zero incremental cash expense, but device/energy/time/network costs are not proven zero. Public CI is not a production hosting entitlement.

## Provider and cost research (observed 2026-12-31, recheck before decisions)
See pricing_research.py for exact source URLs. GitHub standard public CI compute is free [official](https://docs.github.com/en/actions/concepts/billing-and-usage); larger runners/meters may charge. Render free is quota-limited, not production [official](https://render.com/docs/free); listed starter 512MB $7/mo [pricing](https://render.com/pricing), not actual infrastructure cost.
PayPal Taiwan intl seller rate 4.40% + USD 0.30 per USD payment (TWD 10 for TWD) [official](https://www.paypal.com/tw/business/paypal-business-fees?locale.x=en_US), eligibility and actual settlement UNKNOWN. Identity verification and possible documentation requirements [official](https://www.paypal.com/tw/cshelp/article/how-do-i-confirm-my-identity-cip-help606). E.SUN [fees](https://www.esunbank.com/zh-tw/about/faq/content?q=paypal%2F024), [minimums](https://www.esunbank.com/zh-tw/about/faq/content?q=paypal%2F026) and [withdrawals](https://www.esunbank.com/zh-tw/business/e-commerce/cross-border/paypal) are account/currency dependent. Stripe Taiwan was absent from standard merchant supported-country list [official](https://stripe.com/global); local merchant onboarding and pricing unestablished, not inferred from buyer access. Taiwan MOF [domestic online seller notice](https://www.etax.nat.gov.tw/etwmain/tax-info/network-transaction-taxtation-area/seller/notice): goods 100,000 TWD/mo, services 50,000 starting 2025 threshold, registration and income tax differ; cross-border and exact status require separate qualified review.
No account access, payout, purchases, payment setup, tax advice, outreach or production activation.
