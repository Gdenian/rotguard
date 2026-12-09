# rotguard（中文说明）

> **低 Token 的 AI 编程项目防腐治理层——不靠养 6 个常驻 Agent 烧钱，照样拦住文档分裂、口径回流与架构漂移。**

[English README](README.md) · [v1 设计规格](docs/design/2026-12-09-rotguard-v1-design.md) · [本仓库自身真相索引](governance/TRUTH-INDEX.md)

---

## 一、为什么要做 `rotguard`？

AI 写单文件代码已经非常准，但中长期项目依然会飞快腐烂，根因通常是三件事：

1. **后期方案推翻前期定义，旧文档没标废**：项目演进过程中，v3 会推翻 v2、新拍板会推翻旧假设；历史文档一旦没做时间线收敛，Agent 随时读到过期文档，把已放弃的设计又写回代码。
2. **规范与代码静默漂移**：文档写“上限 6”，代码改成 12；或者 Agent 写个没人引用的假常量糊弄检查。靠大模型逐行 review 既烧海量 token，也照样漏看。
3. **重型多 Agent 工厂变成 Token 吞金兽**：每次改一点东西就拉 6 个常驻 Agent 来回评审，个人开发者和小团队根本扛不住成本和流程噪音。

`rotguard` 抽离自真实经历了 **96 个变更归档、52 条 ADR 决策演进** 的 AI 协作工程实践。它不是又一个重型 Agent 编排框架，而是一层**零外部依赖、0 Token 硬门禁 + 按需轻对抗审查**的外挂防腐层，兼容 **Claude Code、Codex、Cursor、Antigravity 与 OpenSpec**。

---

## 二、四块核心积木（极简、低噪音）

打个比方：重型多 Agent 工厂像**雇 6 个监理每天开会查工地**；`rotguard` 更像**一张唯一施工蓝图 + 一本标明作废关系的变更账 + 门口一把 0 成本的机械游标卡尺**。

1. **唯一活权威 + 时间推翻链（`governance/AUTHORITY.md`、`governance/DECISIONS.md`）**
   - 每类事实全库只认 **1 处 `active` 活文件**；
   - 新决策推翻旧决策靠显式双向链（`Supersedes ↔ Superseded By`）和旧文档顶部**就地标废**（`<!-- rotguard:status=superseded by=D-xxx -->`），**绝不依赖容易失效的文件修改时间（mtime）**；
   - 专门维护 **放弃清单（Rejected Options）** 防止 Agent 隔两周偷偷加回来，以及 **待拍板禁区（Pending Decisions）** 禁止 Agent 替人做产品决定。
2. **机器生成「当前真相索引」（`governance/TRUTH-INDEX.md`）**
   - 脚本自动过滤已废旧决策，按时间倒序折叠成 **1 份约 1–2KB 的压缩真相索引**（附 SHA-256 指纹）；
   - Agent 每次开工只需先读这 1 份文件，按需再去翻活权威，大幅砍掉翻历史文档浪费的 token。
3. **0 Token 机械对账门禁（`core/rotguard.py`）**
   - 单文件 Python 3 标准库实现，零 `pip install`，1 秒跑完 4 道硬门禁：
     - **Gate 1 Authority Lint**：单源冲突检查、活文件存在性、旧文档漏标废拦截、未授权权威声明拦截；
     - **Gate 2 Decision Chain Lint**：双向推翻链闭合、时间倒挂检查、环路检测、`TRUTH-INDEX.md` 指纹防过期；
     - **Gate 3 Spec-Code Parity**：读取跨语言声明式 `governance/parity.json`（支持 `regex` / `regex_all` / `json_path` / `python_const` / `contains`），并可挂接项目专属 `custom_gates`；
     - **Gate 4 Zero-Reference Anti-Cheat**：被对账的符号必须在生产代码中被真实引用（注释里提及不算），专治 Agent 写假常量糊弄门禁；自带 `selftest` 正反例自检。
4. **按需低 Token 角色 Skill（`skills/`）**
   - 平时只开 1 个主 Agent；仅在需要时调用：
     - [`init-governance`](skills/init-governance/SKILL.md)：5 分钟给新老项目接上治理层；
     - [`record-decision`](skills/record-decision/SKILL.md)：拍板推翻旧方案时自动挂链、就地标废旧文档、重生成真相索引；
     - [`sync-parity`](skills/sync-parity/SKILL.md)：同步硬参数对账规则与反作弊检查；
     - [`adversarial-review`](skills/adversarial-review/SKILL.md)：里程碑前按需开一次**干净上下文**对抗审查，专抓脚本抓不到的软架构漂移（只审不改）。

---

## 三、5 分钟上手

```bash
# 1. 先跑引擎内置的 7 个正反例自检（证明门禁真能抓腐烂）
python3 core/rotguard.py selftest

# 2. 给你的项目初始化治理骨架（不覆盖已有业务代码）
python3 core/rotguard.py init --root /path/to/your-repo

# 3. 修改 AUTHORITY.md / DECISIONS.md / parity.json 后重建压缩真相索引
python3 core/rotguard.py index --root /path/to/your-repo

# 4. 提交前运行全量 0 Token 门禁（可挂 pre-commit 或 CI）
python3 core/rotguard.py check --root /path/to/your-repo

# 5. 新决策推翻旧文档时，一键给旧文档就地标废
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

---

## 四、内置双栈验证示例

- [`examples/ts-web-app/`](examples/ts-web-app/)：TypeScript Web 服务示例，测试套件会对其注入 **4 类真实腐烂故障**（双源权威、旧文档漏标废、常量漂移、假常量仅注释引用作弊）并验证 100% 0 Token 拦下。
- [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/)：脱敏自真实 iOS 项目的治理切片，展示 `v2 → v3 → Neo` 多代设计推翻链、五级状态与常量反作弊对账。
- [`templates/openspec-adapter.md`](templates/openspec-adapter.md)：如果你同时在用 OpenSpec，按这份适配说明 3 步桥接。

---

## 五、本地全量验证

```bash
python3 core/rotguard.py selftest
python3 core/rotguard.py check
python3 core/rotguard.py check --root examples/ts-web-app
python3 core/rotguard.py check --root examples/xiaolaoshi-extract
python3 -m unittest discover -s tests -v
```
