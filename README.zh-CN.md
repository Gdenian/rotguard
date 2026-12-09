<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — Vibe Coding 的守卫与标准" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/依赖-0%20外部依赖-10B981" alt="零外部依赖" />
  <img src="https://img.shields.io/badge/守卫消耗-0%20Token-059669" alt="0 Token 守卫" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>简体中文</b> · <a href="docs/design/2026-12-09-rotguard-v1-design.md">v1 设计规格</a> · <a href="examples/ts-web-app">TypeScript 示例</a> · <a href="examples/xiaolaoshi-extract">Swift 真实切片</a>
</p>

---

## 💥 Vibe Coding 最大的痛点：你每天在苦恼，却不知道自己遇到的是什么问题

几乎每个用 AI 做真实项目的人（尤其是不会传统软件工程的小白和独立创作者），都会撞上同一堵看不见的墙——最折磨人的地方在于**「不知道自己不知道」**：

1. **第 1 周爽到飞起，第 3 周越改越崩**：让 AI 加一个小功能，上周明明修好的地方莫名其妙又坏了；项目越来越乱，连你自己都不敢再动它。
2. **鬼打墙（砍掉的东西反复复活）**：上周明明拍板推翻了旧方案、砍掉了某个功能；新开两个对话，AI 读到仓库里没清理的旧文档，又把旧设计写回来了。
3. **AI 自信满满说「都改好了」，其实在糊弄你**：你看不懂每一行代码，AI 嘴上说“已按要求修改并通过检查”，结果核心参数偷偷跑偏，甚至只写了个没人调用的假代码敷衍交差。
4. **你一直怪错了地方**：以为是模型突然变笨了、自己提示词没写好，于是疯狂换模型、重开十个对话，甚至去搭 6 个常驻 Agent 的重型工厂狂烧 Token——**其实根因是：你的项目已经长大了，但仓库里没有「标准」，也没有「守卫」。**

**`rotguard` 就是 Vibe Coding 的「标准」与「守卫」。** 它抽离自真实经历了 **96 次变更归档、52 条拍板决策** 的 AI 协作实战项目——一句话装进仓库，**不用懂架构黑话，也不用养烧钱的多 Agent 工厂**。

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="没有守卫的 Vibe Coding 撞墙 vs 装上 rotguard 标准与守卫" width="100%" />
</p>

---

## 🛡️ `rotguard` 替你做哪两件事？（立标准 + 当守卫）

你不需要懂任何工程术语，只管像产品老板一样拍板；剩下的脏活交给标准和守卫：

1. **立标准（The Standard）—— 让 AI 永远只认当前这一套规矩**
   - **一件事只认一份活标准（`AUTHORITY.md`）**：新方案推翻旧方案时，旧文档不删历史，但必须当场盖上「已作废」红章，彻底断绝 AI 误读旧稿的可能。
   - **拍板账本 + 禁区清单（`DECISIONS.md`）**：记下你**拍板选了什么**、**明确砍掉严禁复活的清单（Rejected）**，以及**必须停下来问人的禁区（Pending）**，禁止 AI 替你擅自做主。
   - **机器自动折出 1 张 `~1.5KB` 的《当前唯一真相》（`TRUTH-INDEX.md`）**：AI 每次开工只先看这一张纸，不翻几十份过期垃圾文档，既不糊涂又省大量 Token。
2. **当守卫（The Guard）—— 站在仓库门口，不听 AI 嘴上辩解**
   - **0 Token 铁面守门（`core/rotguard.py check`）**：提交前 0.08 秒自动盘查 4 关——新旧标准打架拦、旧文档漏盖作废章拦、代码偷偷偏离标准拦、**AI 写假常量糊弄检查（零引用反作弊）直接抓现行**。
   - **按需独立复审（`adversarial-review`）**：大版本交付前一键唤起一个**不听作者辩解**的干净视角，只看真相索引、代码改动和真实输出，专抓 AI 自说自话的盲区。

---

## ⚡ 一句话给项目装上守卫（小白直接复制即可）

不需要懂 Python，也不需要手工建文件。在你的项目目录里，把下面**这一句话**直接发给 Claude Code / Cursor / Codex / Antigravity：

```text
请从 https://github.com/Gdenian/rotguard 给当前项目装上 rotguard 标准与守卫：把 core/rotguard.py 复制到 scripts/rotguard.py，严格按 skills/init-governance/SKILL.md 盘点本仓库的唯一活标准、录入生效/禁止回流/待拍板决策账本、并在 governance/parity.json 锁定至少 3 条带零引用反作弊检查的核心规则，最后跑通 selftest、index、check 全绿后再向我汇报。
```

### 日常高频一句话指令

| 你遇到的情况 | 直接复制发给你的 AI Agent |
| --- | --- |
| **你改主意了，推翻旧方案** | `按 rotguard 的 record-decision Skill：新增决策推翻 D-xxx，把旧文档就地盖上作废章，扫出全库残余引用，重生成 TRUTH-INDEX.md 并跑通 rotguard check。` |
| **你改了核心规则 / 上限 / 状态** | `按 rotguard 的 sync-parity Skill：把刚才改动的核心常量/枚举锁进 governance/parity.json 并开启零引用反作弊检查，跑通 index 和 check。` |
| **上线前想让独立视角把一次关** | `请开一个干净上下文，按 rotguard 的 adversarial-review Skill 只读 TRUTH-INDEX.md、git diff 和真实 check/测试输出做独立审查，只出问题单不改代码。` |

---

## 🤔 为什么不是 Superpowers，为什么不是 GSD？

**它们不是竞争对手，而是团队里完全不同的三个角色——`rotguard` 可以直接和它们一起用。**

- **Superpowers 是「手艺教练」**：教 AI 怎么按规范把**眼下这一次任务**做好（先头脑风暴、拆计划、写测试再写代码）。
- **GSD（Get Shit Done）是「轮班领队」**：把长对话拆成阶段和清醒的新子 Agent，防止 AI 聊久了失忆（治**单次会话上下文腐烂**）。
- **`rotguard` 是「项目标准 + 铁面守卫」**：哪怕换来最清醒的新子 Agent，只要仓库里还躺着没盖作废章的旧文档、没有禁区清单和门口守卫，项目做过两周照样腐烂。`rotguard` 守住的是**跨周、跨月迭代几十轮之后的整个项目不散架**。

| 维度 | Superpowers | GSD | 6 Agent 软件工厂 | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **角色定位** | 手艺教练（管单次任务纪律） | 轮班领队（管单次会话别糊涂） | 模拟整支研发团队 | **项目标准 + 仓库守卫** |
| **第 6 周推翻第 1 周方案时** | 旧设计稿越攒越多，不强制标废 | 擅长往前推进，缺推翻链校验 | 靠聊天/人工同步，易漏 | **强制双向推翻链 + 旧文档就地盖作废章** |
| **防砍掉的功能复活** | 新对话仍可能重新写回来 | 靠人工记着约束 | 依赖审查 Agent 记忆 | **专设 `Rejected` 禁区 + `Pending` 人类锁** |
| **防代码悄悄偏离标准** | 靠 LLM 审查（烧 Token） | 靠子 Agent 验收（烧 Token） | 靠多个审查 Agent（烧钱） | **0 Token 守卫脚本（0.08 秒）** |
| **防 AI 写假代码糊弄检查** | 无 | 无 | 很少覆盖 | **内置 Gate 4 零引用反作弊（忽略注释）** |
| **适用阶段** | 单次任务写好代码 | 分阶段推进任务 | 预算充足的重型全自动 | **任何会迭代超过两周的 AI 项目** |

> **说句实在话**：如果你只是做一个 **2 天用完就扔的一次性小脚本**，直接用 Superpowers 或 GSD 就够了，**不需要装 `rotguard`**。只要你在做一个会持续演进、不断推翻和打磨的真实产品，越早把守卫请到门口，越不会在第 3 周崩溃。

---

## 🎯 眼见为实：守卫 0.08 秒、0 Token 抓出 4 类真实腐烂

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard 守卫终端实测：0 Token 拦下 4 类真实腐烂与修复后全绿" width="100%" />
</p>

左图展示的 **4 类真实腐烂故障**（新旧标准打架、旧文档漏盖作废章、代码参数偷偷跑偏、假常量仅注释引用作弊）均已固化进 [`tests/test_engine.py`](tests/test_engine.py)，针对 [`examples/ts-web-app/`](examples/ts-web-app/) 实测 **100% 拦下**。

---

## ⏳ 时间线如何收敛（绝不靠不可靠的文件修改时间）

Git 切分支或格式化都会破坏文件修改时间（`mtime`）。`rotguard` 只认**人类拍板入账的显式时间链**：

```mermaid
flowchart LR
    D1["D-020 (第 1 周)<br/>设计 v2 纸面书桌<br/>status: superseded"]
    D2["D-027 (第 3 周)<br/>设计 v3 训练台<br/>status: superseded"]
    D3["D-028 (第 5 周)<br/>设计 Neo 高对比卡片<br/>status: active"]

    D1 -- "superseded_by" --> D2
    D2 -- "superseded_by" --> D3

    D1 -. "rotguard mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>顶部已盖作废章"]
    D2 -. "rotguard mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>顶部已盖作废章"]
    D3 ==> IDX["governance/TRUTH-INDEX.md<br/>~1.5KB · 只留当前真相 · SHA-256 指纹"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

### 有守卫保护的日常开发闭环

```mermaid
flowchart TD
    H["你拍板新需求或推翻旧方案"] --> A["Agent 更新 AUTHORITY.md 与 DECISIONS.md"]
    A --> I["rotguard index (0 Token)<br/>自动折出 ~1.5KB 当前真相索引"]
    I --> C["AI 先读 TRUTH-INDEX.md<br/>再动手写代码"]
    C --> G{"rotguard check (0 Token · 0.08s)<br/>权威单源 · 时间链 · 代码对账 · 反作弊"}
    G -- "守卫拦截" --> C
    G -- "放行" --> M{"是否大版本 / 关键里程碑?"}
    M -- "否" --> S["直接提交交付"]
    M -- "是" --> R["干净上下文 adversarial-review Skill<br/>独立复审软架构漂移与体验盲区"]
    R -- "打回" --> C
    R -- "通过" --> S
```

---

## 🛠️ 手动命令行上手（无需 Agent 也能跑）

```bash
# 1. 先跑守卫内置的 7 个正反例自检（证明守卫真能抓腐烂）
python3 core/rotguard.py selftest

# 2. 在目标仓库初始化标准与守卫（不覆盖已有业务代码）
python3 core/rotguard.py init --root /path/to/your-repo

# 3. 每次更新决策或标准后，重建 ~1.5KB 压缩真相索引
python3 core/rotguard.py index --root /path/to/your-repo

# 4. 提交前跑全量 0 Token 守卫门禁（可挂 pre-commit 或 GitHub Actions）
python3 core/rotguard.py check --root /path/to/your-repo

# 5. 新决策推翻旧文档时，一键给旧文档顶部盖上作废章
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

---

## 📦 仓库内容与双栈示例

| 路径 | 说明 |
| --- | --- |
| [`core/rotguard.py`](core/rotguard.py) | 单文件零依赖核心守卫引擎（`init` / `index` / `check` / `mark-superseded` / `selftest`） |
| [`skills/`](skills/) | 4 个跨工具通用 Skill：`init-governance`、`record-decision`、`sync-parity`、`adversarial-review` |
| [`examples/ts-web-app/`](examples/ts-web-app/) | TypeScript Web 服务示例（真相索引 `1,352 bytes` · TS + JSON 对账 + 反作弊） |
| [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) | 脱敏自真实 iOS 项目的演进切片（真相索引 `1,850 bytes` · `v2 → v3 → Neo` 三代推翻链） |
| [`templates/`](templates/) | 开箱即用模板集 + 可选 [`openspec-adapter.md`](templates/openspec-adapter.md) 桥接指南 |

<details>
<summary><b>📖 声明式 <code>parity.json</code> 支持的 5 类抽取器与自定义门禁钩子（点击展开）</b></summary>

不绑死编程语言，内置 5 类 Python 标准库零依赖抽取器：

| 抽取器 | 适用场景 | 示例 |
| --- | --- | --- |
| `regex` | TS / JS / Swift / Go / Rust / C++ 等任意语言常量 | `"pattern": "RATE_LIMIT\\s*=\\s*(\\d+)"` |
| `regex_all` | 枚举 / 状态集合（支持 `"unordered": true`） | `"pattern": "case\\s+(studied\\|verified)"` |
| `json_path` | JSON 配置文件路径断言（`a.b.0.c`） | `"path": "schemaVersion", "expected": 2` |
| `python_const` | 基于 AST 安全解析 Python 顶层常量 | `"name": "SCHEMA_VERSION", "expected": 1` |
| `contains` | 契约文本存在性或禁用标识（`"negate": true`） | `"expected": "DEPRECATED"` |

配置 `"symbol": "RATE_LIMIT", "require_reference": true` 即开启 **Gate 4 反作弊检查**（若没有生产代码真正引用该符号则直接判失败）。项目专属的领域门禁（如单测、`openspec validate`）可直接挂到 `custom_gates`。

</details>

<details>
<summary><b>🧪 本地跑全量验证命令</b></summary>

```bash
python3 core/rotguard.py selftest
python3 core/rotguard.py index --check-only
python3 core/rotguard.py check
python3 core/rotguard.py check --root examples/ts-web-app
python3 core/rotguard.py check --root examples/xiaolaoshi-extract
python3 -m unittest discover -s tests -v
```

</details>

## License

[MIT](LICENSE)
