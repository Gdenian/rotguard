<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — 面向 AI 编程仓库的低 Token 防腐治理层" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/依赖-0%20外部依赖-10B981" alt="零外部依赖" />
  <img src="https://img.shields.io/badge/门禁消耗-0%20Token-059669" alt="0 Token 门禁" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>简体中文</b> · <a href="docs/design/2026-12-09-rotguard-v1-design.md">v1 设计规格</a> · <a href="examples/ts-web-app">TypeScript 示例</a> · <a href="examples/xiaolaoshi-extract">Swift 真实切片</a>
</p>

---

> **用 AI 写项目第 1 周爽到飞起，到第 6 周往往开始失控**：你中途推翻了 5 次旧方案，但旧文档还躺在仓库里——Agent 动不动读到过期的 v1/v2 设计、把你早就砍掉的功能又写回来、把核心参数悄悄改漂移。
>
> **`rotguard`** 专门解决这件事，而且**不靠养 6 个常驻 Agent 烧海量 Token**。它把当前生效的规则折成 **1 份约 1.5KB 的真相索引** 给 Agent 首读，强制给被推翻的旧文档就地盖「作废章」，并在每次提交前用 **0 Token 的 Python 机械脚本**核对代码与规范。抽离自真实经历了 **96 个变更归档、52 条 ADR 决策** 的 AI 协作仓库。

---

## ⚡ 一句话让你的 Agent 自动配置（复制即用）

在你的项目目录里，把下面**这一句话**直接发给 Claude Code / Codex / Cursor / Antigravity：

```text
请从 https://github.com/Gdenian/rotguard 给当前项目接入 rotguard 防腐治理层：把 core/rotguard.py 复制到 scripts/rotguard.py，严格按 skills/init-governance/SKILL.md 盘点本仓库的唯一活权威、录入生效/放弃/待拍板决策账本、并在 governance/parity.json 锁定至少 3 条带零引用反作弊检查的核心不变量，最后跑通 selftest、index、check 全绿后再向我汇报。
```

### 日常高频一句话指令

| 场景 | 直接发给你的 Coding Agent |
| --- | --- |
| **新方案推翻旧定义** | `按 rotguard 的 record-decision Skill：新增决策推翻 D-xxx，把旧文档就地标废，扫出全库残余引用，重生成 TRUTH-INDEX.md 并跑通 rotguard check。` |
| **锁住新改的核心参数** | `按 rotguard 的 sync-parity Skill：把刚才改动的核心常量/枚举补进 governance/parity.json 并开启零引用反作弊检查，跑通 index 和 check。` |
| **里程碑对抗审查** | `请开一个干净上下文，按 rotguard 的 adversarial-review Skill 只读 TRUTH-INDEX.md、git diff 和真实 check/测试输出做对抗审查，只出问题单不改代码。` |

---

## 🤔 为什么不是 Superpowers，为什么不是 GSD？

**一句话说清：不是谁替代谁，而是它们治的是三种不同的病——`rotguard` 可以直接叠在它们下面一起用。**

把做项目想象成**花 3 个月建一栋楼，中途改了 5 次图纸**：

- **Superpowers 是「施工操作手册」**：强迫 Agent 先头脑风暴、拆计划、写失败测试再写代码——管的是**这一面墙怎么砌得规范**。
- **GSD（Get Shit Done）是「轮班交接制度」**：把长会话拆阶段、每次换刚睡醒的干净子 Agent 干活——管的是**这一班别聊久了犯糊涂（单次 Context Rot）**。
- **`rotguard` 是「档案馆的作废红章 + 门口的 0 Token 激光卡尺」**：哪怕 GSD 换来最清醒的新子 Agent，只要档案柜里还躺着没盖作废章的 v1/v2 旧图纸，新工人照样拿旧图纸施工。`rotguard` 负责**跨周、跨月迭代几十轮后，全仓库的口径依然只有一份活真相**，并把硬对账全降维到 0 Token 脚本。

| 维度 | Superpowers | GSD | 6 Agent 软件工厂 | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **核心治什么病** | 单次干活太随意（计划 → TDD） | 单次长对话变糊（分阶段 + 子 Agent） | 模拟整支研发团队 | **跨时间线项目腐烂与口径漂移** |
| **后期 v3 推翻 v2 时** | 历史 spec 越攒越多，不强制标废 | 擅长向前推 roadmap，缺推翻链校验 | 靠对话/人工同步，易漏 | **强制双向推翻链 + 旧文档就地标废** |
| **防砍掉的功能回流** | 新会话仍可能重新提出已否点子 | 依赖人工维护文档 | 依赖审查 Agent 记忆 | **专设 `Rejected` 防回流 + `Pending` 人类锁** |
| **规范与代码常量漂移** | 靠 LLM Review（烧 Token） | 靠子 Agent Verify（烧 Token） | 靠多个审查 Agent（烧钱） | **0 Token 机械对账引擎（0.08 秒）** |
| **防 Agent 写假常量糊弄** | 无 | 无 | 很少覆盖 | **内置 Gate 4 零引用反作弊（忽略注释）** |
| **搭配方式** | 管单次任务写代码纪律 | 管长任务分段防失忆 | — | **外挂底层，管全库真相收敛与硬门禁** |

> **说句实在话**：如果你只是写一个 **3 天完工、需求基本不推翻的一次性小工具**，直接用 Superpowers 或 GSD 就够了，**不需要上 `rotguard`**。只有项目会持续演进几周以上、新决定会反复推翻旧假设时，它才真正帮你省下大量返工和 Token。

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="重型多 Agent 工厂 vs rotguard 低 Token 四层防腐架构" width="100%" />
</p>

---

## 🎯 实测：0.08 秒、0 Token 抓出 4 类真实项目腐烂

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard 终端实测：0 Token 拦下 4 类真实腐烂与修复后全绿" width="100%" />
</p>

左图展示的 **4 类真实腐烂故障**（双源权威冲突、旧文档漏标废、TS 代码常量漂移、仅在注释里提及的假常量反作弊）均已写入 [`tests/test_engine.py`](tests/test_engine.py)，针对 [`examples/ts-web-app/`](examples/ts-web-app/) 实测 **100% 拦截，耗时 0.08 秒，0 Token**。

---

## ⏳ 核心机制：时间权重如何收敛（绝不依赖文件 mtime）

Git 切分支或批量格式化都会破坏文件修改时间（`mtime`）。`rotguard` 用**人类拍板的显式推翻链**来收敛真相：旧文档不删，但必须就地标废；机器自动折叠历史，让 Agent 开工只需读 1 份 `~1.5KB` 的 `TRUTH-INDEX.md`。

```mermaid
flowchart LR
    D1["D-020 (2026-11-02)<br/>设计 v2 纸面书桌<br/>status: superseded"]
    D2["D-027 (2026-11-03)<br/>设计 v3 训练台<br/>status: superseded"]
    D3["D-028 (2026-11-04)<br/>设计 Neo 高对比卡片<br/>status: active"]

    D1 -- "superseded_by" --> D2
    D2 -- "superseded_by" --> D3

    D1 -. "rotguard mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>顶部已标废"]
    D2 -. "rotguard mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>顶部已标废"]
    D3 ==> IDX["governance/TRUTH-INDEX.md<br/>~1.5KB · 最新在前 · SHA-256 指纹"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

### 日常低 Token 开发闭环

```mermaid
flowchart TD
    H["人类拍板需求或推翻旧决策"] --> A["Agent 更新 AUTHORITY.md 与 DECISIONS.md"]
    A --> I["rotguard index (0 Token)<br/>自动生成 ~1.5KB 真相索引"]
    I --> C["1 个主 Agent 先读 TRUTH-INDEX.md<br/>按需开发修改代码"]
    C --> G{"rotguard check (0 Token · <0.1s)<br/>权威单源 · 推翻链 · 对账 · 反作弊"}
    G -- "红灯拦截" --> C
    G -- "全绿" --> M{"是否关键里程碑 / 大改?"}
    M -- "否" --> S["直接提交交付"]
    M -- "是" --> R["干净上下文 adversarial-review Skill<br/>专抓软架构漂移与体验盲区"]
    R -- "打回" --> C
    R -- "通过" --> S
```

---

## 🛠️ 手动命令行 5 分钟上手

```bash
# 1. 先跑引擎内置的 7 个正反例自检（证明门禁真能抓腐烂）
python3 core/rotguard.py selftest

# 2. 在目标仓库初始化治理骨架（不覆盖已有业务代码）
python3 core/rotguard.py init --root /path/to/your-repo

# 3. 修改 AUTHORITY.md / DECISIONS.md / parity.json 后重建压缩真相索引
python3 core/rotguard.py index --root /path/to/your-repo

# 4. 提交前跑全量 0 Token 门禁（可挂 pre-commit 或 GitHub Actions）
python3 core/rotguard.py check --root /path/to/your-repo

# 5. 新决策推翻旧文档时，一键给旧文档顶部打标作废
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

---

## 📦 仓库内容与双栈示例

| 路径 | 说明 |
| --- | --- |
| [`core/rotguard.py`](core/rotguard.py) | 单文件零依赖核心引擎（`init` / `index` / `check` / `mark-superseded` / `selftest`） |
| [`skills/`](skills/) | 4 个跨工具通用 Skill：`init-governance`、`record-decision`、`sync-parity`、`adversarial-review` |
| [`examples/ts-web-app/`](examples/ts-web-app/) | TypeScript Web 服务示例（真相索引 `1,352 bytes` · TS + JSON 对账 + 反作弊） |
| [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) | 脱敏自真实 iOS 项目的治理切片（真相索引 `1,850 bytes` · `v2 → v3 → Neo` 三代推翻链） |
| [`templates/`](templates/) | 开箱即用模板集 + 可选 [`openspec-adapter.md`](templates/openspec-adapter.md) 桥接指南 |

<details>
<summary><b>📖 声明式 <code>parity.json</code> 支持的 5 类抽取器与自定义门禁钩子（点击展开）</b></summary>

无需写死特定语言，内置 5 类零依赖抽取器：

| 抽取器 | 适用场景 | 示例 |
| --- | --- | --- |
| `regex` | TS / JS / Swift / Go / Rust / C++ 等任意语言常量 | `"pattern": "RATE_LIMIT\\s*=\\s*(\\d+)"` |
| `regex_all` | 枚举 / 状态集合（支持 `"unordered": true`） | `"pattern": "case\\s+(studied\\|verified)"` |
| `json_path` | JSON 配置文件路径断言（`a.b.0.c`） | `"path": "schemaVersion", "expected": 2` |
| `python_const` | 基于 AST 安全解析 Python 顶层常量 | `"name": "SCHEMA_VERSION", "expected": 1` |
| `contains` | 契约文本存在性或禁用标识（`"negate": true`） | `"expected": "DEPRECATED"` |

配置 `"symbol": "RATE_LIMIT", "require_reference": true` 即开启 **Gate 4 反作弊检查**（若没有生产代码真正引用该符号则直接判失败）。

项目专属的领域门禁（如 `openspec validate --all --strict`、业务题库校验或单测）可直接挂在 `custom_gates`，详见 [`templates/openspec-adapter.md`](templates/openspec-adapter.md)。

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
