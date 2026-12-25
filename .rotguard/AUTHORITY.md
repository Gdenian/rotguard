# Authority Routing Table

每类事实在全仓库只允许有 **1 处 `active` 活权威**。旧文档被推翻后保留历史，但必须改为 `superseded` 并在旧文档顶部就地盖上作废章。

| Category | Authority Path | Status | Superseded By | Notes |
| --- | --- | --- | --- | --- |
| Task Board | `docs/TASKS.md` | active | — | 明面作战总盘：当前一仗、下一步排期与带证据的已交付家底 |
| Core Design | `docs/design/2026-12-09-rotguard-v2-design.md` | active | — | 单 Skill 自动挡 + 明面总盘工单流 + OpenSpec 协同规格 |
| Core Design | `docs/design/2026-12-09-rotguard-v1-design.md` | superseded | D-007 | 已被 v2 单 Skill 自动挡形态取代，仅存档 |
| Decision Ledger | `.rotguard/DECISIONS.md` | active | — | 不可变决策链、放弃清单与待拍板禁区 |
| Parity Contract | `.rotguard/parity.json` | active | — | 引擎常量对账与反作弊断言 |
| Unified Skill | `skills/rotguard/SKILL.md` | active | — | 唯一统一 Skill 入口（含自动维护与对抗审查） |
| Guard Engine | `skills/rotguard/scripts/guard.py` | active | — | 单文件零依赖核心守卫引擎 |
