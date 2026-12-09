# TRUTH INDEX (Machine-Generated — Do Not Edit)

<!-- rotguard:fingerprint=7854446ab6f77f83ff70c29e49038f28da37942c73c3f5a66c8affc7341478ad -->
<!-- rotguard:schema=1 -->

> **Agent 必读入口**：本文件由 `rotguard index` 按时间推翻链自动折叠生成，已过滤 0 条已作废历史决策。开工只认本索引与下列唯一活权威，不要翻旧草稿。

## 1. Active Authorities (Single Source of Truth)

| Category | Live File | Notes |
| --- | --- | --- |
| Core Design | `docs/design/2026-12-09-rotguard-v1-design.md` | v1 四层架构与边界契约 |
| Decision Ledger | `governance/DECISIONS.md` | 不可变决策链、放弃清单与待拍板禁区 |
| Parity Contract | `governance/parity.json` | 引擎常量对账与反作弊断言 |
| Engine Implementation | `core/rotguard.py` | 零外部依赖 Python 3 核心引擎 |

## 2. Effective Decisions (Newest First)

- **D-006** (2026-12-09): 不绑死 OpenSpec，将 OpenSpec 作为可选适配模板提供
- **D-005** (2026-12-09): Spec-Code 对账内置零引用反作弊检查，并强制要求引擎支持 `--selftest` 正反例自检
- **D-004** (2026-12-09): 引入机器生成的压缩 `TRUTH-INDEX.md`（带 SHA-256 指纹）作为 Agent 开工首读入口
- **D-003** (2026-12-09): 时间收敛依赖显式 `Supersedes ↔ Superseded By` 决策链与旧文档就地标废，绝不依赖文件 mtime
- **D-002** (2026-12-09): 核心引擎 `core/rotguard.py` 只使用 Python 3 标准库，保持单文件零外部依赖
- **D-001** (2026-12-09): 项目命名为 `rotguard`，定位为面向 AI 编程玩家的低 Token 项目防腐治理层

## 3. Do Not Reintroduce (Rejected Options)

- **R-001**: 内置 6 个常驻多 Agent 编排工厂 — 每次改动全链路跑 6 个 Agent 属于高 Token 消耗模式，与低 Token 定位冲突
- **R-002**: 用文件修改时间（mtime）判断新旧口径权重 — Git 切换分支、重新拉库或批量格式化会让旧文件 mtime 晚于新文件，必然误判
- **R-003**: 引入 PyYAML / Click 等第三方依赖 — 破坏“单文件零依赖即拷即用”的轻量骨架原则
- **R-004**: 将特定业务领域门禁（如公考题库检查）硬编码进核心引擎 — 领域逻辑会污染通用内核；改为通过 `parity.json` 的 `custom_gates` 挂接

## 4. Pending Decisions (Human Only — Stop & Ask)

- **P-001** 后续是否发布到 PyPI / Homebrew 提供全局 `rotguard` 命令: A 仅保留单文件脚本分发；B 增加极简 `pyproject.toml` 打包 CLI

## 5. Locked Parity Invariants (0-Token Enforced)

- **PAR-001**: Engine parity schema version must stay 1 (`core/rotguard.py`)
- **PAR-002**: Supported parity extractors must match v1 design spec (5 extractors) (`core/rotguard.py`)
- **PAR-003**: Decision statuses must stay strictly active or superseded (`core/rotguard.py`)
- **PAR-004**: Authority statuses must stay strictly active or superseded (`core/rotguard.py`)
