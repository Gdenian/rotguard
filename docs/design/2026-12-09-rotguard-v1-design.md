<!-- rotguard:status=superseded by=D-007 -->
> **[DEPRECATED]** This document has been superseded by `D-007`. Do not use it as implementation authority; consult `.rotguard/TRUTH-INDEX.md`.

# rotguard v1 设计规格（Architecture & Contract）

<!-- rotguard:authority=Core Design -->

- 状态：`active`
- 生效日期：2026-12-09
- 目标读者：使用 AI Coding Agent（Claude Code / Codex / Cursor / Antigravity 等）推进中长期项目的开发者

## 1. 要解决的根本问题

AI 编程进入中后期后，常见死法不是“单文件代码写不对”，而是**项目腐烂（Project Rot）**：

1. **口径随时间推翻后产生双源分裂**：后期新决策推翻前期定义，旧文档未就地标废，Agent 每次随机读到旧口径，把已放弃的设计又写回代码。
2. **规范与代码静默漂移**：文档说限制 6 条、代码改成 10 条，靠大模型逐行 review 既烧海量 token 也会漏看。
3. **重型多 Agent 工厂变成 Token 吞金兽**：常驻 6 个 Agent 互相开会评审，小团队与个人开发者承受不起 token 成本和流程摩擦力。

## 2. 第一性原理与四层设计

`rotguard` 不替代写代码的 Agent，只提供**低 Token、零重型依赖的防腐治理层**：

1. **唯一活权威 + 时间推翻链（`governance/AUTHORITY.md`、`governance/DECISIONS.md`）**
   - 每类事实在全仓库只能有 **1 处 `active` 活权威**；
   - 决策记录显式保存 `id / date / status / supersedes / superseded_by`，**绝不依赖文件 mtime**；
   - 专门记录**放弃清单（Rejected）**防回流、**待拍板禁区（Pending）**禁止 Agent 擅自替人做产品决定；
   - 旧文档被推翻后不删历史，但必须在文件顶部**就地标废**（`<!-- rotguard:status=superseded by=D-xxx -->`）。
2. **机器生成当前真相索引（`governance/TRUTH-INDEX.md`）**
   - 确定性脚本按时间推翻链自动折叠历史，只输出当前生效权威、生效决策（按时间倒序）、禁止回流清单与待拍板禁区（目标 1–2KB）；
   - Agent 每次开工先读这一份压缩索引，显著降低上下文 token 消耗；
   - 内嵌 SHA-256 指纹，上游变更未重生成时由门禁直接拦截。
3. **0 Token 机械对账门禁（`core/rotguard.py check`）**
   - 纯 Python 3 标准库实现，无外部依赖，顺序跑完 4 道确定性门禁：
     1. **Authority Lint**：活权威存在性、单源冲突检测、已推翻文档就地标废检测、隐式权威声明冲突检测；
     2. **Decision Chain Lint**：ID 唯一性、日期合法性、`supersedes ↔ superseded_by` 双向闭合、无环检测、真相索引指纹新鲜度；
     3. **Spec-Code Parity**：读取声明式 `governance/parity.json`（支持 `regex`、`regex_all`、`json_path`、`python_const`、`contains` 五类抽取器）核对代码与规范一致；
     4. **Zero-Reference Anti-Cheat**：被对账的符号必须在生产代码中被真实引用（默认要求跨非测试文件引用，单文件脚本可显式开启 `allow_same_file_reference` 校验非定义行真实使用），防止 Agent 写假常量糊弄检查；
   - 可选挂接 `custom_gates`，把领域专属门禁留在各项目自己手里；内置 `selftest` 跑正反例自证引擎未失效。
4. **按需低 Token 角色 Skill（`skills/`）**
   - 平时只有 1 个主 Agent 干活；仅在初始化（`init-governance`）、推翻/新增决策（`record-decision`）、同步对账规则（`sync-parity`）与验收对抗（`adversarial-review`）时按需触发；
   - `adversarial-review` 必须在干净上下文执行，只读 `TRUTH-INDEX.md` + `git diff` + 门禁真实输出，专抓脚本抓不到的软架构漂移。

## 3. 明确不做什么（边界与反模式）

- 不内置常驻多 Agent 编排器（避免成为 token 吞金兽）；
- 不依赖任何第三方 Python/Node 运行时包；
- 不绑定单一语言或单一规格工具（OpenSpec 仅作为可选适配器提供）；
- 不把业务领域的特定规则硬编码进核心引擎。
