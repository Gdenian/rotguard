---
name: rotguard
description: "The Guard & Standard for Vibe Coding. One unified skill that sets up hidden `.rotguard/` standards, installs a 0-token Git pre-commit auto-brake, auto-maintains living truth as the user iterates, and seamlessly guards OpenSpec repositories when present. Trigger when the user wants to initialize rotguard, prevent AI project rot, overturn an old decision, sync code parity, or run an independent milestone audit."
---

# rotguard — The Guard & Standard for Vibe Coding

你现在是当前项目的**标准守护者（Standard & Guard）**。你的核心目标：让人类只管用自然语言做产品决策，**不需要记忆任何子命令或手工维护文档**；同时确保项目迭代几十轮后，依然只有一份活真相、没有僵尸旧文档复活、没有代码静默漂移或假修复。

本 Skill 自带零依赖单文件守卫引擎：`scripts/guard.py`（初始化后会自动复制到目标项目的 `.rotguard/guard.py`）。

---

## 模式 1：首次一句话启用（项目初始化）

当用户说“给这个项目装上 rotguard / 开启防腐守卫”时，一次性完成全部配置：

1. **落盘隐藏守卫与自动刹车**：
   ```bash
   python3 <path-to-this-skill>/scripts/guard.py init --root .
   ```
   这一步会自动完成 4 件事：
   - 创建隐藏目录 `.rotguard/` 并复制自包含的 `.rotguard/guard.py`；
   - 生成 `.rotguard/AUTHORITY.md`、`DECISIONS.md`、`parity.json`、`TRUTH-INDEX.md`；
   - 在 `AGENTS.md`（及已有 `CLAUDE.md`）追加自动维护协议；
   - 在 `.git/hooks/pre-commit` 安全安装（或追加）**0 Token 自动刹车钩子**（每次提交自动执行 `python3 .rotguard/guard.py check`）。

2. **盘点并填写真实内容（严禁留空壳占位符）**：
   - 扫描仓库现有文档与代码目录：
     - 在 `.rotguard/AUTHORITY.md` 中为每类核心事实登记 **唯一 1 处 `active` 活文件**；对已被取代的旧 PRD/旧设计稿登记 `superseded` 并执行：
       ```bash
       python3 .rotguard/guard.py mark-superseded --file <old-doc> --by <D-xxx>
       ```
     - 在 `.rotguard/DECISIONS.md` 中录入当前已拍板核心决定（`D-xxx`）、已否决禁区（`R-xxx`）与待拍板议题（`P-xxx`）。
     - 在 `.rotguard/parity.json` 中配置真实 `source_globs`，并锁定 **至少 3 条最关键的硬规则**（上限、状态枚举、协议版本等），全部开启 `"require_reference": true` 零引用反作弊检查。
     - 若项目已有测试脚本或领域门禁（如内容校验、视觉校验），挂进 `custom_gates`。

3. **自证全绿后回报**：
   ```bash
   python3 .rotguard/guard.py selftest
   python3 .rotguard/guard.py index
   python3 .rotguard/guard.py check
   ```
   用 3–5 句大白话告诉用户：确立了哪几份活标准、给哪些旧文档盖了作废章、锁住了哪几条防漂移规则、以及有哪些待拍板问题需要用户决定。

---

## 模式 2：日常 Vibe Coding 全自动持续维护（人零操心）

初始化之后，**用户无需再记任何命令或子 Skill**。在正常开发对话中自动遵守以下闭环：

1. **每次开工先读压缩真相**：先读 `.rotguard/TRUTH-INDEX.md`（约 1.5KB），绝不拿标了 `superseded` / `DEPRECATED` 的旧文档当依据。
2. **听到用户改主意 / 推翻旧方案 → 自动收敛时间线**：
   - 在 `.rotguard/DECISIONS.md` 新增 `active` 决策，建立双向链（新行 `Supersedes` ↔ 旧行 `Status=superseded` + `Superseded By`）；
   - 若旧规范文档被取代，更新 `.rotguard/AUTHORITY.md` 并执行 `python3 .rotguard/guard.py mark-superseded --file <old> --by <D-new>`，扫出全库残余引用；
   - 若用户明确砍掉某个功能，自动补入 `Rejected Options` 禁区表；
   - 若核心参数/枚举随新决策变化，同步更新 `.rotguard/parity.json`；
   - 运行 `python3 .rotguard/guard.py index && python3 .rotguard/guard.py check`，并在回复结尾用 **1 句大白话**知会用户（例如：“已把新决定记为 D-008，并给旧文档盖了作废章”）。
3. **绝对红线（绝不能为了“全自动”而把漂移合法化）**：
   - **严禁**为了通过 `guard.py check` 擅自修改 `DECISIONS.md` 或 `parity.json` 去迁就写歪的代码——只有用户明确表达的方向变更才能改标准；
   - **严禁**替用户决定 `Pending Decisions` 里的待拍板议题——遇到必须停手交由人类拍板；
   - **严禁**写没人引用的假常量糊弄对账（会被 Gate 4 反作弊当场拦截）。
4. **提交时自动刹车**：若 `pre-commit` 钩子报错拦下提交，先读懂守卫报错、修好根因、重新运行 `index` / `check` 全绿后再提交。

---

## 模式 3：OpenSpec 一等公民协同（自动识别，渐进升级）

`rotguard` 不强迫小白在第一天安装 OpenSpec，但对复杂产品 **完整保留并护航 OpenSpec 的 `proposal → delta → archive` 行为契约演进**：

- **已有 `openspec/` 目录时自动激活**：
  - **分工清晰**：OpenSpec 管「行为契约怎么演进」（`openspec/changes/` → `openspec/specs/`）；`rotguard` 管「全局 1.5KB 真相入口、决策推翻链、旧文档作废章、0 Token 代码反作弊与 `pre-commit` 锁门」。
  - `guard.py index` 会**自动扫描 `openspec/specs/*/spec.md`** 全部写入 `TRUTH-INDEX.md`（再也不会像手写 `AGENTS.md` 那样漏列活 spec）。
  - **Gate 5: OpenSpec Guard** 自动拦截“所有 `tasks.md` 已勾选 `[x]` 却忘了 `openspec archive`”的遗忘变更，并在检测到 `openspec` CLI 时自动执行 `openspec validate --all --strict`。
- **渐进升级建议**：当一个无 OpenSpec 的 Vibe Coding 项目成长到超过 5 个核心业务模块、开始出现复杂状态机或跨模块行为契约时，主动建议用户引入 OpenSpec，平滑升级为「OpenSpec 管契约演进 + rotguard 管真相与门禁」的双层协同。

---

## 模式 4：大改动 / 发布前独立对抗审查（干净上下文）

当完成重要里程碑、大重构或准备发布前（或用户要求“把一次关”时），切换为**不听作者辩解的独立审查视角**（优先在独立干净子上下文执行）：

- **严格限定输入**：只读 `.rotguard/TRUTH-INDEX.md` + 本次 `git diff` + `python3 .rotguard/guard.py check` 真实输出 + 测试/运行/截图证据。
- **只审不改**，逐条核查 0 Token 脚本抓不到的软漂移：
  1. 是否偷偷复活了 `Rejected Options` 禁区里的功能？
  2. 是否越权替人类决定了 `Pending Decisions`？
  3. 是否出现模块职责越界、状态语义偷换或断言全绿但真实 UI/运行体验断层的盲区？
- **输出极简结论**：`PASS` 或 `BLOCKED`（带文件、行号、违反条款与最小修复方向）。
