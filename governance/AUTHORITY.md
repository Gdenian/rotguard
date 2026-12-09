# Authority Routing Table

每类事实在全仓库只允许有一处 `active` 活权威。旧文档被推翻后保留历史，但必须改为 `superseded` 并在旧文档顶部就地标废。

| Category | Authority Path | Status | Superseded By | Notes |
| --- | --- | --- | --- | --- |
| Core Design | `docs/design/2026-12-09-rotguard-v1-design.md` | active | — | v1 四层架构与边界契约 |
| Decision Ledger | `governance/DECISIONS.md` | active | — | 不可变决策链、放弃清单与待拍板禁区 |
| Parity Contract | `governance/parity.json` | active | — | 引擎常量对账与反作弊断言 |
| Engine Implementation | `core/rotguard.py` | active | — | 零外部依赖 Python 3 核心引擎 |
