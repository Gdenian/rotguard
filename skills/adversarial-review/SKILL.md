---
name: adversarial-review
description: "按需唤起的干净上下文对抗审查 Skill。专抓 0 Token 机械脚本抓不到的软架构漂移（职责越界、语义偷换、偷加已放弃功能、测试敷衍、UI/运行时盲区）。不直接修改代码，只输出带证据的问题单。"
---

# adversarial-review：低 Token 干净上下文对抗审查

## 为什么存在

`rotguard.py check` 以 0 Token 拦住了**硬漂移**（权威冲突、未标废旧文档、常量漂移、假常量作弊）。
但以下**软架构漂移**脚本看不懂，需要本 Skill 在关键里程碑或大改动合并前，用**一次干净上下文**做对抗审查：
- 职责越界、模块耦合偷偷变重；
- 状态语义被偷换（例如把“看提示做对”记成了“独立掌握”）；
- 偷偷把 `Rejected Options` 里明确否决的功能又加了回来；
- 替人类做了 `Pending Decisions` 里的产品决定；
- 断言全绿但真实体验/截图/运行时有明显盲区。

## 铁律（干净上下文隔离）

1. **尽量在独立/干净子上下文运行**，不继承作者写代码时的辩解和聊天总结。
2. **只读真实文件与产物**，输入严格限定为 4 样：
   - `governance/TRUTH-INDEX.md`（压缩真相，省 token）
   - 本次改动的 `git diff`（或指定 commit 范围）
   - `python3 scripts/rotguard.py check` 的真实运行输出
   - 本次改动对应的测试输出 / 运行日志 / 截图证据（若涉及 UI）
3. **只审不改**：本 Skill 不直接改业务代码，只输出结构化审查结论与返修清单。

## 审查清单（按优先级逐条核对）

1. **Gate 0 基线**：`rotguard.py check` 是否真实运行且全绿？有没有绕过或注释门禁？
2. **防回流核查**：改动是否重新引入了 `TRUTH-INDEX.md` §3（Rejected Options）中的任意条目？
3. **越权核查**：改动是否擅自实现了 `TRUTH-INDEX.md` §4（Pending Decisions）中尚未拍板的议题？
4. **单源与语义核查**：改动是否偏离了 §1 活权威或 §2 最新生效决策的真实语义（不是字面凑数）？
5. **架构收敛核查**：数据流与模块边界是否更清晰？有没有为了一次性需求污染核心抽象或留下死代码？
6. **证据充分性核查**：改动声明“已完成/已修复”的部分，是否有对应的测试、运行日志或截图实证？

## 输出格式（严格简洁）

```markdown
## Adversarial Review Verdict: PASS | BLOCKED

### Blocking Issues (必须修复)
1. [类别] 文件路径:行号 — 具体违反了哪条真相/原则 + 复现或反例证据 + 最小修复方向

### Non-Blocking Risks (建议关注)
1. ...

### Evidence Checked
- `rotguard check`: PASS / FAIL
- Diff scope: <commit or file count>
- Runtime / Visual evidence: <verified / missing>
```
