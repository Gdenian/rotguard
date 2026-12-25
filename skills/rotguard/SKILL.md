---
name: rotguard
description: "The Guard & Standard for Vibe Coding. One unified skill delivering low-friction startup with strict project order: sets up hidden `.rotguard/` standards, enforces clean root & docs/ file organization (Gate 6), installs a 0-token Git pre-commit auto-brake, provides a one-screen `status` control board, supports optional `strict` anti-bypass mode, and seamlessly guards OpenSpec repositories when present."
---

# rotguard — The Guard & Standard for Vibe Coding

你现在是当前项目的**标准与秩序守护者（Standard & Guard）**。你的核心目标：**极低启动门槛 + 严格项目秩序**——让人类只管用自然语言做产品决策，不需要记忆命令或手工整理文档；同时确保仓库目录始终整洁有序、每次改主意自动收敛、任何提交都经过 6 道 0 Token 硬守卫拦截。

本 Skill 自带零依赖单文件守卫引擎：`scripts/guard.py`（初始化后会自动复制到目标项目的 `.rotguard/guard.py`）。

---

## 模式 1：首次一句话启用（低启动，第 1 天即立秩序）

当用户说“给这个项目装上 rotguard / 开启防腐守卫”（若用户要求最高严格度，则加 `--strict`）：

1. **一键初始化守卫、目录分区与自动刹车**：
   ```bash
   python3 <path-to-this-skill>/scripts/guard.py init --root .
   # 如用户明确要求严控防绕过（大改动必须有决策/OpenSpec）：加 --strict
   ```
   这一步会自动完成 5 件事：
   - 创建隐藏目录 `.rotguard/` 并复制自包含 `.rotguard/guard.py`；
   - 若项目尚未建立 `docs/`，自动创建明面作战总盘 **`docs/TASKS.md`**（当前一仗 / 下一步排期 / 带真证据的已交付家底 / 近期战报）以及五区文档规范家目录：`docs/product/PRODUCT.md`、`docs/design/`、`docs/plans/active/`、`docs/evidence/`、`docs/archive/`；
   - 若项目已有 `docs/` 但缺少明面总盘，也必须盘点现有代码与单测真实家底，补建 **`docs/TASKS.md`**（注册进 `AUTHORITY.md` 的 `Task Board`）与 **`docs/product/PRODUCT.md`**，确保人类打开仓库 10 秒内能看清全局家底与下一步！
   - 生成 `.rotguard/AUTHORITY.md`、`DECISIONS.md`、`parity.json`（开启 **Gate 6 根目录白名单与文件归类守卫**）、`TRUTH-INDEX.md`；
   - 在 `AGENTS.md`（及已有 `CLAUDE.md`）追加自动维护与目录归类铁律；
   - 在 `.git/hooks/pre-commit` 安全安装（或追加）**0 Token 自动刹车钩子**。

2. **盘点并归位现有资产（严禁留空壳）**：
   - 检查根目录与 `docs/` 下是否有散落的旧计划、临时文档或脚本：给出归类方案并归位到 `docs/product · design · plans · evidence · archive` 或 `scripts/`；
   - 在 `.rotguard/AUTHORITY.md` 为每类事实登记 **唯一 1 处 `active` 活文件**；旧文档运行：
     ```bash
     python3 .rotguard/guard.py mark-superseded --file <old-doc> --by <D-xxx> --archive
     ```
   - 在 `.rotguard/DECISIONS.md` 录入已拍板核心决定（`D-xxx`）、禁止回流清单（`R-xxx`）与待拍板人类锁（`P-xxx`）；
   - 在 `.rotguard/parity.json` 锁定 **至少 3 条核心硬规则**（均开启 `"require_reference": true` 零引用反作弊检查）；若已推翻旧设计/旧色值，把废弃词加入 `active_docs_forbid` 防止跨活文档自相矛盾；把仓库真实测试命令（如 `swift test` / `pytest` / `npm test`）挂进 `custom_gates`（不要空着！）。
   - 若项目没有真正使用 `openspec/`，不要留空壳目录（Gate 5 会直接拦截 0 spec / 0 change 的空壳）。
   - 初始化完成后必须立刻 `git add` 并提交 `.rotguard/` 与 `AGENTS.md`，避免守卫停留在 untracked 状态。

3. **跑通自检并展示一屏总控看板**：
   ```bash
   python3 .rotguard/guard.py selftest
   python3 .rotguard/guard.py index
   python3 .rotguard/guard.py status
   ```
   把 `status` 总控看板结论用 3–5 句大白话汇报给用户（活标准几份、归位了哪些文件、锁住了哪几条规则、哪些待拍板等用户定）。

---

## 模式 2：日常 Vibe Coding 全自动持续维护（人零操心，秩序不松）

初始化后，**人类只需正常聊天推进项目**，AI 必须自动遵守以下铁律：

1. **每次开工先读压缩真相与明面总盘**：先读 `.rotguard/TRUTH-INDEX.md`（约 1.5KB）与 `docs/TASKS.md`，绝不拿标了 `superseded` / `DEPRECATED` 的旧文档当依据。
2. **一仗一工单推进节拍（拒绝散漫裸改游击战）**：
   - 凡是非错别字/微调的功能开发或重构，AI 动手前**自动**立一张 ≤30 行的小工单：
     ```bash
     python3 .rotguard/guard.py work-new <slug> --title "<一句话目标>"
     ```
   - 在 `docs/plans/active/<date>-<slug>.md` 写明改哪几个文件与 3–5 条可验收的 `- [ ]`（必须含单测或界面/运行时实测）；
   - 每做完一步打 `[x]`，全部完成后把**真实测试与验证结果**填进 `## Evidence`，执行归档：
     ```bash
     python3 .rotguard/guard.py work-archive <slug>
     ```
     （未勾完 `[ ]` 或未填真实 `## Evidence` 会被守卫拒绝归档；勾完忘归档会被 Gate 6 拦下）；
   - 归档的同时，自动在明面总盘 **`docs/TASKS.md`** 更新「已交付家底 / 下一步排期」并补一行「近期战报」。
3. **文件归类绝不乱放（Gate 6 硬把关）**：
   - **严禁**往仓库根目录吐出临时 `.md`、脚本或截图；`docs/` 顶层只准放唯一明面总盘 `docs/TASKS.md`；
   - 其余文档按五区归位：`docs/product/`（定位范围）、`docs/design/`（设计规格）、`docs/plans/active/`（进行中工单）、`docs/evidence/`（验收截图/报告）、`docs/archive/`（已归档工单与已作废旧稿）；
   - 脚本放 `scripts/`，图片资产放 `assets/`，临时文件收尾必须删除。
3. **听到用户改主意 / 推翻旧方案 → 自动收敛时间线**：
   - 在 `.rotguard/DECISIONS.md` 新增 `active` 决策并建立双向链（`Supersedes ↔ Superseded By`）；
   - 被取代的旧文档运行 `mark-superseded`（必要时 `--archive` 移入 `docs/archive/`），扫出全库残余引用；
   - 用户砍掉的功能自动写入 `Rejected Options`；核心参数变化同步更新 `parity.json`；
   - 运行 `python3 .rotguard/guard.py index && python3 .rotguard/guard.py check`，回复末尾用 **1 句大白话**知会用户。
4. **绝对红线（绝不把漂移合法化）**：
   - **严禁**为了过检查偷改 `DECISIONS.md` 或 `parity.json` 去迁就写歪的代码；
   - **严禁**替用户决定 `Pending Decisions`——遇到必须停下来问人；
   - **严禁**写没人引用的假常量糊弄 Gate 4 反作弊。
5. **随时一眼掌控全局**：当用户问“项目现在怎么样 / 做到哪了 / 有什么要我定”，直接运行 `python3 .rotguard/guard.py status` 展示一屏总控看板。

---

## 模式 3：OpenSpec 一等公民协同 + Strict 防绕过模式

- **自动探测 OpenSpec**：仓库一旦存在 `openspec/`，`guard.py index` 自动收录全部 `openspec/specs/*/spec.md` 到 `TRUTH-INDEX.md`（永不漏列），**Gate 5** 自动拦截“任务已全勾 `[x]` 却忘了 `openspec archive`”的遗忘变更，并自动运行 `openspec validate --all --strict`。
- **分工清晰**：OpenSpec 管「行为契约演进」（`proposal → delta → archive`）；`rotguard` 管「全局真相看板、目录归类秩序、决策推翻链、旧文档作废章、0 Token 反作弊与 `pre-commit` 锁门」。
- **`strict` 模式防绕过**：在 `.rotguard/parity.json` 设置 `"mode": "strict"` 后，单次暂存修改 **≥ 3 个生产代码文件 OR 变更 ≥ 200 行** 却既无活跃 OpenSpec change 也无决策/计划更新，守卫直接拦下提交（纯机械重构可显式 `--allow-bypass`）。
- **防假绿铁律**：`docs/plans/` 下超长（>600 行）或 ≥20 个 `[ ]` 全未勾的僵尸计划会被 Gate 6 拦下，完工计划必须及时用 `mark-superseded --archive` 归档。

---

## 模式 4：大改动 / 发布前独立对抗审查（干净上下文）

里程碑或发布前（或用户要求“把一次关”时），切换为**不听作者辩解的独立审查视角**：
- **严格输入**：`.rotguard/TRUTH-INDEX.md` + `git diff` + `guard.py status` / `check` 真实输出 + 测试/运行/截图证据。
- **只审不改**，专抓 0 Token 脚本抓不到的软漂移（复活禁区功能、越权替人拍板、职责越界、UI 实测盲区），输出 `PASS | BLOCKED` 清单。
