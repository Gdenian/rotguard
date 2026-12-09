---
name: init-governance
description: "在新建或存量代码库中 5 分钟初始化 rotguard 低 Token 防腐治理层（AUTHORITY.md、DECISIONS.md、parity.json、TRUTH-INDEX.md 与 AGENTS.md 入口）。当用户说“接入 rotguard”“初始化项目治理”“防项目腐烂”时使用。"
---

# init-governance：初始化低 Token 防腐治理层

## 目标

在不破坏现有业务代码的前提下，为目标仓库建立「唯一活权威 + 时间推翻决策链 + 0 Token 机械门禁 + 压缩真相索引」骨架。

## 执行步骤

1. **快速盘点仓库事实**
   - 列出顶层目录、现有文档（`README.md`、`docs/`、`openspec/`、`AGENTS.md`）与主代码目录（`src/`、`app/`、`ios/`、`core/`）。
   - 识别 3–6 类核心事实（例如：产品范围、数据契约、核心算法/业务规则、设计系统），以及已经存在但相互矛盾的历史文档。

2. **落盘核心脚本与初始骨架**
   - 将 `rotguard.py` 复制到目标仓库的 `scripts/rotguard.py`（若未全局安装）。
   - 运行：
     ```bash
     python3 scripts/rotguard.py init --root .
     ```

3. **填充真实内容（严禁留假占位符）**
   - **编辑 `governance/AUTHORITY.md`**：每类事实只登记 **1 处 `active` 活文件**；若发现旧草稿/历史 PRD，标为 `superseded` 并用 `mark-superseded` 就地打标。
   - **编辑 `governance/DECISIONS.md`**：
     - 录入当前已经拍板的核心决定（`D-001` 起）；
     - 录入明确放弃过的路线（`R-001` 起，防回流）；
     - 录入尚未拍板的议题（`P-001` 起，严禁替人类猜答案）。
   - **编辑 `governance/parity.json`**：
     - 配置真实 `source_globs` 与 `exclude_globs`；
     - 至少挑选 **2–3 条最容易漂移的硬参数/枚举** 写成声明式对账规则，并开启 `"require_reference": true` 反作弊校验；
     - 若仓库使用 OpenSpec 或已有测试脚本，可按 `templates/openspec-adapter.md` 挂到 `custom_gates`。

4. **生成真相索引并验证全绿**
   ```bash
   python3 scripts/rotguard.py selftest
   python3 scripts/rotguard.py index
   python3 scripts/rotguard.py check
   ```

5. **汇报给用户**
   - 只汇报：已确立的活权威清单、被标记作废的旧文档、已锁定的硬对账规则数量、以及仍需人类拍板的 `Pending` 议题。
