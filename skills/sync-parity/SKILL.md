---
name: sync-parity
description: "在新增或修改核心规范参数、状态枚举、协议版本后，同步更新 governance/parity.json 声明式对账规则，并确保开启零引用反作弊校验与门禁全绿。"
---

# sync-parity：同步 Spec-Code 机械对账规则

## 适用场景

当你修改了活规范里的关键数值、状态集合、路由常量或配置结构时，不要把配置表抄进文档，而是把“代码必须等于规范”写成 `governance/parity.json` 的 0 Token 断言。

## 执行步骤

1. **识别值得锁定的硬不变量**（克制，不锁易变 UI 微调）
   - 核心业务阈值（上限、间隔、版本号、超时）；
   - 状态机枚举集合与协议字段名；
   - 必须保持一致的跨模块常量。

2. **选择合适的内置抽取器（0 外部依赖）**
   - `regex`：单值抽取（适用于 TS / JS / Swift / Go / Rust / Python 等任意语言）；
   - `regex_all`：集合抽取（可配 `"unordered": true`）；
   - `json_path`：JSON 配置文件路径断言（如 `schema.version`）；
   - `python_const`：基于 AST 安全解析 Python 模块顶层常量；
   - `contains`：关键契约文本存在性（或 `"negate": true` 禁止出现某废弃标识）。

3. **开启反作弊校验**
   - 凡是对账代码常量或枚举的规则，必须设置 `"symbol": "<真实符号名>"` 与 `"require_reference": true`，确保它在生产代码里被真实使用而非摆设。
   - 仅单文件工具脚本允许显式设置 `"allow_same_file_reference": true`。

4. **重建索引并验证**
   ```bash
   python3 scripts/rotguard.py index
   python3 scripts/rotguard.py check
   ```
   - 确认输出中 `Gate 3: Parity` 与 `Gate 4: Anti-Cheat` 均为 `PASS` 且校验数量按预期增加。
