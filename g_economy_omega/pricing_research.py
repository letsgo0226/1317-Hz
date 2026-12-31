"""Static observed official source references, not live pricing or eligibility checks."""
SOURCES={
 "free_ci":"https://docs.github.com/en/actions/concepts/billing-and-usage",
 "render_free":"https://render.com/docs/free",
 "render_price":"https://render.com/pricing",
 "paypal_tw_fees":"https://www.paypal.com/tw/business/paypal-business-fees?locale.x=en_US",
 "paypal_kyc":"https://www.paypal.com/tw/cshelp/article/how-do-i-confirm-my-identity-cip-help606",
 "esun_fee":"https://www.esunbank.com/zh-tw/about/faq/content?q=paypal%2F024",
 "esun_min":"https://www.esunbank.com/zh-tw/about/faq/content?q=paypal%2F026",
 "esun_transfer":"https://www.esunbank.com/zh-tw/business/e-commerce/cross-border/paypal",
 "stripe_availability":"https://stripe.com/global",
 "tax_tw":"https://www.etax.nat.gov.tw/etwmain/tax-info/network-transaction-taxtation-area/seller/notice",
}
AS_OF="2026-12-31"
OBSERVATIONS={
 "github_actions":"Public standard hosted runner compute free; larger runners and other storage/usage not blanket free.",
 "render":"Free instance limited and explicitly not recommended for production; listed 512 MB starter compute USD 7/month, beyond other charges.",
 "paypal":"Taiwan seller receiving international commercial payments: 4.40% + USD 0.30 per USD received transaction (TWD 10 for TWD). Not domestic eligibility or exact settlement guarantee; refunds/disputes/FX separate.",
 "esun":"Taiwan linked-account withdrawal subject to eligibility, proof of origin and fees. Cross-bank minimum incoming TWD 500 per FAQ; distinct E.SUN minimum TWD 100. FX conversion includes fee; recheck before action.",
 "stripe":"Taiwan absent from accessible official supported merchant country list; no local standard Stripe account availability established; do not apply US prices or evade country constraints.",
 "tax":"Taiwan MOF general domestic online seller threshold from 2025: goods TWD100000/month; services TWD50000/month, exemption from registration conditions do not imply income tax exemption. Fact-specific, cross-border treatment requires separate qualified review.",
 "actual_account_eligibility":"UNKNOWN",
 "actual_cost":"UNKNOWN",
}
