# Governance Rules (rotguard)

> 将本片段追加到目标仓库的 `AGENTS.md`（或 `CLAUDE.md` / `.cursorrules`）中即可启用。

## 1. 先读真相索引，不翻历史草稿
- 任何任务开始前，先读机器生成的 `governance/TRUTH-INDEX.md`（约 1–2KB），再按 `governance/AUTHORITY.md` 跳转到对应类别的唯一活权威文件。
- 凡顶部带有 `<!-- rotguard:status=superseded ... -->` 或标记「已作废」的历史文档，仅作存档，**严禁作为实现依据**。

## 2. 决策权边界（防回流、防越权）
- `governance/DECISIONS.md` 中的 **Rejected Options（放弃清单）** 禁止私自重新引入。
- **Pending Decisions（待拍板禁区）** 中的议题，Agent 遇到必须停手交由人类拍板，不得替人做决定。
- 若新需求推翻旧决策，必须先更新 `DECISIONS.md`（双向挂链 `Supersedes ↔ Superseded By`）、对旧文档执行 `mark-superseded`，再重生成 `TRUTH-INDEX.md`。

## 3. 提交前 0 Token 门禁（必须全绿）
```bash
python3 scripts/rotguard.py check
```
- 禁止用“写一个没人引用的假常量”来糊弄对账门禁（会被 Gate 4 反作弊拦截）。
- 禁止手工修改 `governance/TRUTH-INDEX.md`；任何上游变更后必须运行 `python3 scripts/rotguard.py index`。
