# Decision Ledger (ADR)

时间线权威规则：只有人类拍板入账的决策才拥有时间权重；新决策推翻旧决策时，必须建立双向 `Supersedes ↔ Superseded By` 链接，并重生成 `governance/TRUTH-INDEX.md`。

## Active & Superseded Decisions

| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |
| --- | --- | --- | --- | --- | --- | --- |
| D-001 | 2026-12-09 | active | — | — | 项目命名为 `rotguard`，定位为面向 AI 编程玩家的低 Token 项目防腐治理层 | 直击 AI 长期开发中“文档分裂 + 架构漂移 + 多 Agent 烧 token”的核心痛点 |
| D-002 | 2026-12-09 | active | — | — | 核心引擎 `core/rotguard.py` 只使用 Python 3 标准库，保持单文件零外部依赖 | 任何仓库复制单文件即可跑通，消除环境安装摩擦力 |
| D-003 | 2026-12-09 | active | — | — | 时间收敛依赖显式 `Supersedes ↔ Superseded By` 决策链与旧文档就地标废，绝不依赖文件 mtime | `git checkout`、格式化或搬迁都会破坏 mtime，显式图谱可被机器确定性校验 |
| D-004 | 2026-12-09 | active | — | — | 引入机器生成的压缩 `TRUTH-INDEX.md`（带 SHA-256 指纹）作为 Agent 开工首读入口 | 把每次开工阅读成本压到 1–2KB，避免翻阅过期文档造成上下文污染与 token 浪费 |
| D-005 | 2026-12-09 | active | — | — | Spec-Code 对账内置零引用反作弊检查，并强制要求引擎支持 `--selftest` 正反例自检 | 防止 Agent 写无人引用的假常量糊弄门禁，也防止门禁脚本本身静默失效 |
| D-006 | 2026-12-09 | active | — | — | 不绑死 OpenSpec，将 OpenSpec 作为可选适配模板提供 | 覆盖所有使用 Claude Code / Codex / Cursor / Antigravity 的项目 |

## Rejected Options (Do Not Reintroduce)

| ID | Date | Rejected Option | Why Rejected | Related |
| --- | --- | --- | --- | --- |
| R-001 | 2026-12-09 | 内置 6 个常驻多 Agent 编排工厂 | 每次改动全链路跑 6 个 Agent 属于高 Token 消耗模式，与低 Token 定位冲突 | D-001 |
| R-002 | 2026-12-09 | 用文件修改时间（mtime）判断新旧口径权重 | Git 切换分支、重新拉库或批量格式化会让旧文件 mtime 晚于新文件，必然误判 | D-003 |
| R-003 | 2026-12-09 | 引入 PyYAML / Click 等第三方依赖 | 破坏“单文件零依赖即拷即用”的轻量骨架原则 | D-002 |
| R-004 | 2026-12-09 | 将特定业务领域门禁（如公考题库检查）硬编码进核心引擎 | 领域逻辑会污染通用内核；改为通过 `parity.json` 的 `custom_gates` 挂接 | D-001 |

## Pending Decisions (Human Only)

| ID | Topic | Options | Blocking |
| --- | --- | --- | --- |
| P-001 | 后续是否发布到 PyPI / Homebrew 提供全局 `rotguard` 命令 | A 仅保留单文件脚本分发；B 增加极简 `pyproject.toml` 打包 CLI | v1 开源后观察社区反馈 |
