# rotguard · Agent 工作指南

本仓库自身遵循 `rotguard` 防腐治理协议（狗食验证）。任何开发、重构或文档修改前，先读 [TRUTH-INDEX.md](governance/TRUTH-INDEX.md)。

## 1. 权威路由（唯一活口径）

- 开始任何任务前，先读机器生成的 [TRUTH-INDEX.md](governance/TRUTH-INDEX.md)，再按 [AUTHORITY.md](governance/AUTHORITY.md) 跳转到对应的唯一活权威文件。
- 禁止把已被标记 `superseded` 的历史文档或聊天摘要当作实现依据。
- 遇到 [DECISIONS.md](governance/DECISIONS.md) 中「待拍板禁区（Pending Decisions）」的议题时，必须停下交由人类拍板，不得自行猜测实现。

## 2. 变更纪律

1. 修改核心约束或推翻旧方案前，先更新 [DECISIONS.md](governance/DECISIONS.md)，给旧决策标注 `superseded_by`，并对旧文档执行就地标废（`python3 core/rotguard.py mark-superseded ...`）。
2. 修改 `AUTHORITY.md`、`DECISIONS.md` 或 `parity.json` 后，必须重生成索引：`python3 core/rotguard.py index`。
3. 严禁手工修改 `governance/TRUTH-INDEX.md`。

## 3. 提交前 0 Token 门禁（必须全绿）

```bash
python3 core/rotguard.py selftest
python3 core/rotguard.py check
python3 -m unittest discover -s tests -v
```
