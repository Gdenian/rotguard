---
name: record-decision
description: "当新方案推翻旧定义、新增拍板决策、放弃某条路线或关闭待拍板议题时使用。自动维护 DECISIONS.md 双向推翻链、旧文档就地标废、残余引用扫描与 TRUTH-INDEX.md 重建，让人只管拍板、不手工填表。"
---

# record-decision：记录决策并完成时间线收敛

## 原则

- **只有人类拍板入账的决策才推翻旧口径**；未拍板的想法写入 `Pending Decisions`，不得直接覆盖 `active` 决策。
- **不删历史，就地标废**：旧决策改为 `superseded`，旧文档顶部加 `<!-- rotguard:status=superseded by=D-xxx -->`。

## 执行步骤

1. **读取现状**
   - 读取 `governance/DECISIONS.md` 与 `governance/AUTHORITY.md`，确认下一个可用编号（`D-xxx` / `R-xxx` / `P-xxx`）。

2. **写入决策与双向推翻链**
   - 新增决策行：`status = active`，日期用当天 `YYYY-MM-DD`。
   - 若本次决策推翻了旧决策 `D-old`：
     - 新行的 `Supersedes` 填入 `D-old`；
     - 旧行的 `Status` 改为 `superseded`，`Superseded By` 填入新编号 `D-new`。
   - 若明确否决了某个备选方案，补入 `Rejected Options` 表（防以后被 Agent 偷偷加回来）。
   - 若关闭了某条 `Pending` 议题，将其从 `Pending Decisions` 移出并在新决策的 `Rationale` 中引用。

3. **旧文档就地标废与权威表更新（如涉及文档更替）**
   - 更新 `governance/AUTHORITY.md`：将旧文档行改为 `superseded` + `Superseded By = D-new`，新增或更新新的 `active` 活权威行。
   - 对旧文档执行就地标废：
     ```bash
     python3 scripts/rotguard.py mark-superseded --file <old-doc-path> --by <D-new>
     ```
   - 用 `rg` 扫描全库对 `<old-doc-path>` 或旧术语的残余引用，列出需要同步的代码或规范文件（不默默遗漏）。

4. **重建真相索引并跑 0 Token 门禁**
   ```bash
   python3 scripts/rotguard.py index
   python3 scripts/rotguard.py check
   ```

5. **完成判据**
   - `rotguard.py check` 全绿，且 `governance/TRUTH-INDEX.md` 已折叠掉被推翻的旧决策、最新决策排在最前。
