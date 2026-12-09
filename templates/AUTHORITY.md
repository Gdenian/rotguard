# Authority Routing Table

每类事实在全仓库只允许有 **1 处 `active` 活权威**。旧文档被推翻后保留历史，但必须改为 `superseded` 并在旧文档顶部运行 `rotguard.py mark-superseded` 就地标废。

| Category | Authority Path | Status | Superseded By | Notes |
| --- | --- | --- | --- | --- |
| Product Scope | `docs/PRODUCT.md` | active | — | 产品定位、目标人群与成功标准 |
| Decision Ledger | `governance/DECISIONS.md` | active | — | 不可变决策链、放弃清单与待拍板禁区 |
| Parity Contract | `governance/parity.json` | active | — | 代码与规范的 0 Token 对账规则 |
