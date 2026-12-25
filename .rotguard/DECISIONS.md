# Decision Ledger

时间线权威规则：只有人类拍板入账的决策才拥有时间权重；新决策推翻旧决策时，必须建立双向 `Supersedes ↔ Superseded By` 链接，并重生成 `.rotguard/TRUTH-INDEX.md`。

## Active & Superseded Decisions

| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |
| --- | --- | --- | --- | --- | --- | --- |
| D-001 | 2026-12-09 | active | — | — | 项目命名为 `rotguard`，定位为 Vibe Coding 的「标准」与「守卫」 | 直击 AI 长期开发中“不知道自己不知道”的项目腐烂痛点，不靠重型多 Agent 烧钱 |
| D-002 | 2026-12-09 | superseded | — | D-007 | v1 采用 `core/rotguard.py` + `templates/` + 4 个独立 Skill + 可见 `governance/` 目录 | 首版结构清晰，但对小白显重、需记多个 Skill 名 |
| D-003 | 2026-12-09 | active | — | — | 时间收敛依赖显式 `Supersedes ↔ Superseded By` 决策链与旧文档就地盖作废章，绝不依赖文件 mtime | `git checkout`、格式化或搬迁都会破坏 mtime，显式图谱可被机器确定性校验 |
| D-004 | 2026-12-09 | active | — | — | 引入机器生成的压缩 `TRUTH-INDEX.md`（带 SHA-256 指纹）作为 Agent 开工首读入口 | 把每次开工阅读成本压到 ~1.5KB，彻底杜绝入口文档自身发霉 |
| D-005 | 2026-12-09 | active | — | — | Spec-Code 对账内置剥除注释后的零引用反作弊检查，并强制引擎内置 `selftest` 正反例自检 | 防止 Agent 写无人引用的假常量或仅用注释糊弄门禁，也防止守卫本身静默失效 |
| D-006 | 2026-12-09 | superseded | — | D-008 | v1 仅通过文档模板 `templates/openspec-adapter.md` 弱桥接 OpenSpec | 复杂产品实测证明 OpenSpec 极其关键，仅靠文档桥接仍会漏列活 spec 和忘归档 change |
| D-007 | 2026-12-09 | active | D-002 | — | 收敛为 1 个自包含 Skill（`skills/rotguard/` 内嵌 `scripts/guard.py`），初始化自动落盘隐藏 `.rotguard/`、注入 `AGENTS.md` 自动维护规则并挂接 Git `pre-commit` 自动刹车 | 把复杂度从人身上拿走，实现“开工一句话、平时零手工维护、提交自动硬拦截” |
| D-008 | 2026-12-09 | active | D-006 | — | 将 OpenSpec 升级为自动探测的一等公民协同层：`index` 自动收录全部 `openspec/specs/*/spec.md`，新增 Gate 5 拦截已完成却忘归档的 change 并自动调用 `openspec validate` | 保留复杂项目的 OpenSpec 行为契约演进优势，同时对无 OpenSpec 的轻量项目保持 0 依赖 0 噪音 |
| D-009 | 2026-12-14 | active | — | — | 新增 Gate 6 文件归类与目录卫生守卫（根目录白名单、`docs/` 五区 `product/design/plans/evidence/archive`、禁止散落临时文件，并支持 `mark-superseded --archive`） | 只管文档内容不管目录秩序时，AI 仍会在根目录和 `docs/` 乱扔杂文件导致项目失控 |
| D-010 | 2026-12-14 | active | — | — | 新增一键 `status` 全局总控看板、`TRUTH-INDEX.md` 顶部总控快照与可选 `strict` 防绕过模式（≥3 个生产文件暂存改动必须关联决策或活跃 OpenSpec change） | 兼顾低启动成本与「小老师」级强把控秩序感，防止大改动绕过规范直接裸提交 |
| D-011 | 2026-12-14 | active | — | — | 堵住真实项目试跑暴露出的 4 类假绿盲区：Gate 1 跨活文档旧口径禁词（`active_docs_forbid`）、Gate 5 拦截空壳 `openspec/`、`strict` 升级为文件数+行数（≥200 行）双阈值、Gate 6 拦截僵尸超大计划与 `status` 显性告警未入库守卫/缺失测试门禁 | 实测表明仅查单文件重名或文件数仍会产生“表面 6/6 全绿、实际文档打架与单文件重写绕过”的假绿 |
| D-012 | 2026-12-25 | active | — | — | 引入 v3.0「明面 `docs/TASKS.md` 作战总盘 + `work-new`/`work-archive` 轻工单节拍 + 前进式 `status` 作战台」：每次非琐碎改动走“立单 → 打勾 → 填实测证据 → 归档记战报”，无真证据禁归档、勾完忘归档由 Gate 6 拦截 | 纯隐藏门禁只能当“门口保安查违规”，缺少面向人类的可见家底沙盘与一仗一归档推进节奏时，项目依然没有被有序管理的掌控感 |

## Rejected Options (Do Not Reintroduce)

| ID | Date | Rejected Option | Why Rejected | Related |
| --- | --- | --- | --- | --- |
| R-001 | 2026-12-09 | 内置 6 个常驻多 Agent 编排工厂 | 每次改动全链路跑 6 个 Agent 烧海量 Token，与低 Token 定位冲突 | D-001 |
| R-002 | 2026-12-09 | 用文件修改时间（mtime）判断新旧口径权重 | Git 切换分支、重新拉库或批量格式化会让旧文件 mtime 晚于新文件，必然误判 | D-003 |
| R-003 | 2026-12-09 | 引入 PyYAML / Click 等第三方依赖 | 破坏“单文件零依赖即拷即用”的轻量原则 | D-007 |
| R-004 | 2026-12-09 | 将特定业务领域门禁（如公考题库检查）硬编码进核心引擎 | 领域逻辑会污染通用守卫；统一通过 `parity.json` 的 `custom_gates` 外挂 | D-001 |
| R-005 | 2026-12-09 | 彻底删掉 Python 守卫脚本、只保留纯文字 SKILL.md | 纯 Prompt 退化成“软劝告”，长周期与换会话必然出现 AI 偷懒与假检查 | D-007 |

## Pending Decisions (Human Only)

| ID | Topic | Options | Blocking |
| --- | --- | --- | --- |
| P-001 | 后续是否发布到 PyPI / Homebrew 或 Skills 市场一键安装 | A 仅靠 GitHub 仓库 + `skills/rotguard/` 分发；B 增加极简 `pyproject.toml` 打包 CLI | v2 开源后观察真实反馈 |
