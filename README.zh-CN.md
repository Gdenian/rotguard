<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — Vibe Coding 的守卫与标准" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/skill-1%20个自包含%20Skill-38BDF8" alt="1 个自包含 Skill" />
  <img src="https://img.shields.io/badge/依赖-0%20外部依赖-10B981" alt="零外部依赖" />
  <img src="https://img.shields.io/badge/守卫消耗-0%20Token-059669" alt="0 Token 守卫" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>简体中文</b> · <a href="skills/rotguard/SKILL.md">唯一 Skill 说明</a> · <a href="docs/design/2026-12-09-rotguard-v2-design.md">v2 设计规格</a> · <a href="examples/xiaolaoshi-extract">OpenSpec 协同示例</a>
</p>

---

## 💥 Vibe Coding 最大的痛点：你每天在苦恼，却不知道自己遇到的是什么问题

几乎每个用 AI 做真实项目的人，都会撞上同一堵看不见的墙——最折磨人的是**「不知道自己不知道」**：

1. **第 1 周爽到飞起，第 3 周越改越崩**：让 AI 加一个小功能，上周明明修好的地方莫名其妙又坏了；项目越来越乱，连你自己都不敢再动它。
2. **鬼打墙（砍掉的东西反复复活）**：上周明明拍板推翻了旧方案、砍掉了某个功能；新开两个对话，AI 读到没盖作废章的旧文档，又把旧设计写回来了。
3. **AI 自信满满说「都改好了」，其实在糊弄你**：你看不懂全部代码，AI 嘴上说“已按要求修改并通过检查”，结果核心参数偷偷跑偏，甚至只留了个没人引用的假变量敷衍交差。
4. **你一直怪错了地方**：以为是模型变笨了、自己提示词没写好，于是重开十个对话，甚至搭 6 个常驻 Agent 的重型工厂狂烧 Token——**其实根因是：项目已经长大了，但仓库里没有「标准」，也没有「守卫」。**

**`rotguard` 就是 1 个自包含 Skill + 隐形 0 Token 自动守卫。** 开工前说 **1 句话**装好，后面你只管正常聊天做产品——**不用记任何命令，也不用人工手工维护文档**。

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="没有守卫的 Vibe Coding 撞墙 vs 装上 rotguard 标准与守卫" width="100%" />
</p>

---

## ⚡ 1 个 Skill · 1 句话 · 后台全自动免维护

把唯一的自包含技能目录 [`skills/rotguard/`](skills/rotguard/) 装进你的 Agent（或直接让 Agent 读这个仓库），在你的项目里发下面**这一句话**：

```text
请按 https://github.com/Gdenian/rotguard 的 skills/rotguard/SKILL.md 给当前项目装上 rotguard 标准与守卫：初始化隐藏的 .rotguard/ 目录与 Git pre-commit 自动刹车，盘点本仓库的唯一活标准与决策账本，锁定至少 3 条带反作弊检查的核心规则，跑通 selftest、index、check 全绿后再向我汇报。
```

### 装完之后，后台怎么「自动挡」持续运转？

后续你**不需要记住任何命令或子 Skill**，正常 Vibe Coding 即可：

1. **明面 `docs/TASKS.md` 作战总盘 + 五区目录秩序**：初始化自动建立明面置顶的 **`docs/TASKS.md`**（当前这一仗 / 下一步排期 / 带实测证据的已交付家底 / 近期战报）与 `docs/{product,design,plans,evidence,archive}/`——哪怕隔半个月重新打开项目，**10 秒内一眼看清家底、上次停在哪、下一步打哪仗**。
2. **一仗一工单推进节拍（AI 自动维护，告别散漫裸改）**：凡是非错别字的功能或重构，AI 自动运行 `work-new` 在 `docs/plans/active/` 立一张 ≤30 行的小工单，逐条打 `[x]`、在 `## Evidence` 填入真实测试/巡检结果后运行 `work-archive` 归档（没勾完或没填真证据守卫直接拒绝归档！），并同步在 `docs/TASKS.md` 留下一行战报。
3. **一屏前进式作战台（`guard.py status`）**：随时打印当前进行中工单进度、已交付模块家底、`docs/TASKS.md` 排在最前的下一步任务、6 关健康度与待拍板人类锁。
4. **Git `pre-commit` 自动刹车 — 6 道硬守卫（0 Token · 0.08 秒）**：每次提交自动过 6 关——活权威（含 `active_docs_forbid` 跨活文档旧口径禁词扫描）、时间链、代码对账、零引用反作弊、OpenSpec（自动拦截空壳 `openspec/` 与忘归档变更）、**Gate 6 文件归类与僵尸计划拦截**。开启 `"mode": "strict"` 后，单次暂存改 **≥3 个文件 OR ≥200 行生产代码** 却绕过规范的裸提交直接拦截！`status` 还会显性告警未入库守卫与缺失的自动测试门禁，杜绝假绿。

---

## 🧩 完整保留 OpenSpec（小白零负担，复杂项目一等公民护航）

很多复杂产品都在用 **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** 做行为契约演进（`proposal → delta → archive` → `openspec/specs/`）——**千万别丢掉它！** `rotguard` 不是取代 OpenSpec，而是**精准补齐 OpenSpec 之外的腐烂盲区**：

- **轻量小白项目（无 `openspec/` 目录）**：零额外依赖、零噪音，开箱即用。
- **复杂项目（检测到 `openspec/` 目录）**：自动激活 **OpenSpec 一等协同模式**：
  1. **活 Spec 永不漏列**：`guard.py index` 自动扫描 `openspec/specs/*/spec.md` 全部折进 `TRUTH-INDEX.md`（带 SHA-256 指纹），彻底终结手写 `AGENTS.md` 漏列一半 spec 的发霉问题。
  2. **Gate 5 自动防忘归档**：自动扫描 `openspec/changes/`，只要发现某个 change 的 `tasks.md` 已经全部勾选 `[x]` 却忘了 `openspec archive`，直接红灯拦住；系统装有 `openspec` CLI 时还会自动运行 `openspec validate --all --strict`。
  3. **清晰分工**：**OpenSpec** 管「行为契约怎么演进」；**`rotguard`** 管「1.5KB 全局真相入口、决策推翻链、旧文档作废章、0 Token 代码反作弊与 `pre-commit` 锁门」。

参考 [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) 查看真实的 Swift + OpenSpec + `rotguard` 五关全绿示例。

---

## 🤔 为什么不是 Superpowers，为什么不是 GSD？

**它们不是竞争对手，而是团队里完全不同的三个角色——可以直接叠着用：**

| 维度 | Superpowers | GSD | 6 Agent 软件工厂 | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **角色定位** | **手艺教练**（管单次任务：计划 → TDD） | **轮班领队**（治单次长会话失忆） | 模拟整支研发团队 | **项目标准 + 自动刹车守卫** |
| **第 6 周推翻第 1 周方案时** | 旧设计稿越攒越多，不强制标废 | 擅长往前推进，缺推翻链校验 | 靠聊天/人工同步 | **强制双向推翻链 + 旧文档就地盖作废章** |
| **防僵尸功能复活与越权** | 新对话仍可能写回已砍点子 | 靠人工记着约束 | 依赖审查 Agent 记忆 | **专设 `Rejected` 禁区 + `Pending` 人类锁** |
| **防代码漂移与假修复** | 靠 LLM 审查（烧 Token） | 靠子 Agent 验收（烧 Token） | 多 Agent 审查（烧钱） | **0 Token `pre-commit` 自动刹车 + Gate 4 反作弊** |
| **OpenSpec 护航** | 手动 | 手动 | 手动 | **自动索引全部活 Spec + Gate 5 防忘归档与 `strict` 防绕过** |
| **目录与文件归类秩序** | 无 | 无 | 无 | **内置 Gate 6 根目录白名单 + `docs/` 五区强约束** |
| **全局项目掌控感** | 无 | 阶段进度 | 零散日志 | **一键 `status` 全局总控看板（健康度 + 待拍板人类锁）** |

> **说句实在话**：如果你只是做一个 **2 天用完就扔的一次性小脚本**，直接用 Superpowers 或 GSD 就够了，**不需要装 `rotguard`**。只要你在做一个会持续演进超过两周的真实产品，越早请守卫站门口，越不会在第 3 周崩溃。

---

## 🎯 眼见为实：守卫 0.08 秒、0 Token 抓出 4 类真实腐烂

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard 守卫终端实测：0 Token 拦下 4 类真实腐烂与修复后全绿" width="100%" />
</p>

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

    D1 -. "mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>顶部已盖作废章"]
    D2 -. "mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>顶部已盖作废章"]
    D3 ==> IDX[".rotguard/TRUTH-INDEX.md<br/>~1.5KB · 活真相 + OpenSpec 自动索引"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

---

## 📦 仓库结构（极简、零冗余）

```text
rotguard/
├── skills/rotguard/                 # 唯一自包含 Skill（装这一个文件夹就够了）
│   ├── SKILL.md                     # 一句话安装 + 日常全自动维护 + OpenSpec 协同 + 独立复审
│   └── scripts/guard.py             # 单文件零依赖守卫引擎（init 时自动复制到 .rotguard/）
├── .rotguard/                       # 本仓库狗食自证（已现场演示 v1 → v2 决策推翻链！）
├── examples/
│   ├── ts-web-app/                  # 轻量 Vibe Coding 示例（隐藏 .rotguard/，Gates 1–4）
│   └── xiaolaoshi-extract/          # 复杂 Swift + OpenSpec 协同示例（Gates 1–5 全绿）
└── tests/test_engine.py             # 12 项自动化测试（含 pre-commit 刹车与 OpenSpec 忘归档拦截）
```

<details>
<summary><b>🛠️ 进阶手动命令行与 <code>parity.json</code> 抽取器参考（点击展开）</b></summary>

```bash
# 引擎内置 9 个正反例自检（证明 6 关守卫本身没坏）
python3 skills/rotguard/scripts/guard.py selftest

# 初始化隐藏 .rotguard/、五区 docs/、AGENTS.md 自动规则与 Git pre-commit 自动刹车
# 加 --strict 开启严控模式（≥3 个生产文件改动不得绕过 OpenSpec/决策）
python3 skills/rotguard/scripts/guard.py init --root /path/to/your-repo

# 一屏全局总控看板（6 关健康度、OpenSpec、目录卫生与待拍板清单）
python3 .rotguard/guard.py status

# 重建 .rotguard/TRUTH-INDEX.md（若含 openspec/ 会自动收录全部活 spec）
python3 .rotguard/guard.py index

# 手动跑全量 0 Token 门禁（Gates 1–6 + custom_gates）
python3 .rotguard/guard.py check

# 开启与归档轻量工单（防敷衍：未全勾 [x] 或未填真实 ## Evidence 拒绝归档）
python3 .rotguard/guard.py work-new fix-ocr-flow --title "精简拍卷三步向导"
python3 .rotguard/guard.py work-archive fix-ocr-flow

# 一键给旧文档盖上作废章（加 --archive 顺手归档到 docs/archive/）
python3 .rotguard/guard.py mark-superseded --file docs/design/old.md --by D-002 --archive
```

内置 5 类跨语言零依赖抽取器：`regex`、`regex_all`、`json_path`、`python_const`、`contains`。配置 `"symbol": "<符号名>", "require_reference": true` 即开启 **Gate 4 零引用反作弊**（先剥除注释再检查生产代码引用）。

</details>

## License

[MIT](LICENSE)
