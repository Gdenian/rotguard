# Decision Ledger (ADR)

时间线权威规则：只有人类拍板入账的决策才随时间提升权重；新决策推翻旧决策时，必须同时填写 `Supersedes` 和旧行的 `Superseded By`，随后运行 `rotguard.py index`。

## Active & Superseded Decisions

| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |
| --- | --- | --- | --- | --- | --- | --- |
| D-001 | 2026-01-01 | active | — | — | 启用 rotguard 单源权威与 0 Token 对账门禁 | 防止文档双源分裂与代码静默漂移 |

## Rejected Options (Do Not Reintroduce)

| ID | Date | Rejected Option | Why Rejected | Related |
| --- | --- | --- | --- | --- |
| R-001 | 2026-01-01 | 示例：禁止在无评审情况下直接修改历史文档覆盖旧口径 | 破坏决策可追溯性；必须新增 D-xxx 推翻并就地标废旧文档 | D-001 |

## Pending Decisions (Human Only)

| ID | Topic | Options | Blocking |
| --- | --- | --- | --- |
| P-001 | 示例：待拍板议题占位（接入项目后替换为真实议题） | A 方案一；B 方案二 | 上线前确认 |
