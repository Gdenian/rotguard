# TRUTH INDEX (Machine-Generated — Do Not Edit)

<!-- rotguard:fingerprint=5ed91b88ad49c7451dfbf3ccc0bbf4a4a8bfd483651c36122928e58fbe330b86 -->
<!-- rotguard:schema=1 -->

> **Agent 必读入口**：本文件由 `rotguard index` 按时间推翻链自动折叠生成，已过滤 2 条已作废历史决策。开工只认本索引与下列唯一活权威，不要翻旧草稿。

## 1. Active Authorities (Single Source of Truth)

| Category | Live File | Notes |
| --- | --- | --- |
| Daily Plan & Evidence | `specs/daily-plan.md` | 每日上限、积压封顶与五级状态唯一活口径 |
| Design System | `docs/DESIGN-NEO.md` | 当前生效设计方向（Neo） |
| Decision Ledger | `governance/DECISIONS.md` | 决策推翻链、放弃清单与待拍板禁区 |

## 2. Effective Decisions (Newest First)

- **D-028** (2026-11-04) _(supersedes D-027)_: 设计方向演进为 Neo 高对比卡片风格，保留单屏唯一主操作
- **D-016** (2026-11-02): 每日到期上限 6、积压展示封顶 12
- **D-014** (2026-11-02): 五级状态 `notStarted/studied/helped/independent/verified`，严格区分“看提示做对”与“独立做对”

## 3. Do Not Reintroduce (Rejected Options)

- **R-006**: 掌握百分比与雷达图 — 小样本下是伪精确，把“做过”包装成“会了”
- **R-008**: 排行榜与打卡返现 — 与是否真正掌握无关，把时长变成虚荣指标

## 4. Pending Decisions (Human Only — Stop & Ask)

- **P-001** 本地复习提醒策略: A 系统推送可开关；B 不做；C 仅应用内角标

## 5. Locked Parity Invariants (0-Token Enforced)

- **XL-001**: Daily due review limit must stay 6 (D-016) (`ios/Scheduler.swift`)
- **XL-002**: Backlog display cap must stay 12 (D-016) (`ios/Scheduler.swift`)
- **XL-003**: Five-level mastery enum must match D-014 (`ios/Scheduler.swift`)
