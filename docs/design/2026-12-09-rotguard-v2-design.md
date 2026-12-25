# rotguard v2 设计规格（Single-Skill Auto-Guard + First-Class OpenSpec）

<!-- rotguard:authority=Core Design -->

- 状态：`active`（取代 v1 设计规格 `D-007`）
- 生效日期：2026-12-09
- 定位：**Vibe Coding 的「标准」与「守卫」（The Guard & Standard for Vibe Coding）**

## 1. v2 核心升级（为什么从 v1 简化到 v2）

v1 的 4 个独立 Skill + 可见 `governance/` + 多条手动命令对小白依然显重；而在真实复杂项目（「小老师」96 次 OpenSpec 归档实测）中又证明：**OpenSpec 的 `proposal → delta → archive` 行为契约演进不可替代，但必须配合 `rotguard` 的真相索引、旧文档作废章、时间链与 `pre-commit` 硬锁门**。

因此 v2 收敛为「**前端极简自动挡，后台硬核零依赖**」：

1. **对外唯一入口：1 个自包含 Skill（`skills/rotguard/`）**
   - 合并原 4 个 Skill 为唯一 `skills/rotguard/SKILL.md`，并直接内置 `scripts/guard.py`；
   - 初始化时自动把引擎复制进目标仓库的隐藏目录 **`.rotguard/`**，自动注入 `AGENTS.md`（及 `CLAUDE.md`）持续维护协议，并安全挂接 **`.git/hooks/pre-commit` 自动刹车**；
   - 人类只需开工说 1 句话，后续正常聊天做产品即可，AI 自动维护标准、提交前由 0 Token 守卫硬拦截。
2. **绝不把漂移合法化的硬红线**
   - AI 仅在人类明确改变方向时自动更新 `.rotguard/DECISIONS.md` / `parity.json` 并用 1 句大白话知会；
   - 严禁为过检查而偷改标准迁就写歪的代码，严禁替人类决定 `Pending Decisions`。
3. **OpenSpec 一等公民协同（自动探测、零强绑）**
   - 小白项目无 `openspec/` 时零额外依赖、零噪音；
   - 仓库一旦存在 `openspec/`：`guard.py index` 自动扫描 `openspec/specs/*/spec.md` 收进 `TRUTH-INDEX.md`（彻底杜绝入口漏列 spec），同时自动激活 **Gate 5: OpenSpec**——拦截“任务已全勾 `[x]` 却忘了 `openspec archive`”的遗忘变更，并在安装 CLI 时自动执行 `openspec validate --all --strict`。
4. **文件归类秩序守卫（Gate 6，D-009）**
   - 强制根目录白名单与 `docs/` 五区规范（`product / design / plans / evidence / archive`），拦截 AI 随手吐在根目录的游离文档、脚本与临时垃圾文件，并给出明确归位提示；
   - `mark-superseded --archive` 支持盖章后一键归档至 `docs/archive/`。
5. **明面作战总盘 `docs/TASKS.md` + 轻工单推进节拍（v3.0，D-010/D-012）**
   - 明面置顶 `docs/TASKS.md`（当前一仗 / 下一步排期 / 带实证的已交付家底 / 近期战报），搭配 `guard.py status` 前进式作战台，让人类打开仓库 10 秒看清家底与方向；
   - 内置 `work-new` 与 `work-archive` 轻工单闭环：无真实 `## Evidence` 拒绝归档，勾满 `[x]` 忘归档由 Gate 6 自动拦截；
   - `"mode": "strict"` 双阈值模式下，单次暂存修改 ≥3 个生产文件或 ≥200 行代码时，必须有 `docs/plans/active/` 活跃工单、活跃 OpenSpec change 或同步更新 `docs/TASKS.md` / 决策记录，否则阻断提交。
6. **向后兼容**
   - 新项目默认写入隐藏 `.rotguard/`；存量使用 `governance/` 的项目由 `resolve_guard_dir` 自动识别兼容。
