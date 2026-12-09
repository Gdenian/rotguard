# OpenSpec 可选适配器（Optional Adapter）

`rotguard` 默认**不依赖 OpenSpec**，可独立运行于任意 Markdown 规范仓库。如果你的项目同时使用 OpenSpec（`openspec/specs/` + `openspec/changes/`），按以下三步无痛桥接：

## 1. 在 `governance/AUTHORITY.md` 中将规范事实路由到 `openspec/specs/`

```markdown
| Category | Authority Path | Status | Superseded By | Notes |
| --- | --- | --- | --- | --- |
| Evidence Ledger | `openspec/specs/evidence-ledger/spec.md` | active | — | 权威归 OpenSpec，由 change 归档生成 |
| Daily Plan | `openspec/specs/daily-plan/spec.md` | active | — | 权威归 OpenSpec |
| Legacy PRD | `docs/PRD-v0.8.md` | superseded | D-022 | 已迁入 openspec/specs/，仅存档 |
```

## 2. 在 `governance/parity.json` 的 `custom_gates` 中挂接 `openspec validate`

```json
{
  "custom_gates": [
    {
      "name": "openspec-strict",
      "command": "openspec validate --all --strict"
    }
  ]
}
```

## 3. 分工边界（避免双源）

- **OpenSpec** 负责：行为规格的 `change → delta → archive` 演进；
- **rotguard** 负责：跨文档单源权威检查、时间推翻链（`DECISIONS.md`）、旧文档就地标废检查、压缩真相索引（`TRUTH-INDEX.md`），以及 0 Token 代码常量/反作弊对账。
