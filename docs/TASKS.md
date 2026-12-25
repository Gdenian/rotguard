<!-- rotguard:authority=Task Board -->

# rotguard · 作战总盘（Project Command Board）

## 1. 当前这一仗（Active Work Packet）

- 当前无进行中工单 — 从下方「下一步排期」挑选下一仗，运行 `work-new` 立单开工。

## 2. 下一步排期（Next Up）

| ID | 要解决什么 | 验收标准（做到什么算完） |
| --- | --- | --- |
| N-01 | 多项目实战打磨（收集 3 个真实仓库两周反馈） | 真实工单归档 ≥ 5 单，确认零漏水与零冗余摩擦 |
| N-02 | 评估一键安装分发（`P-001` 待人类拍板） | 人类在 `P-001` 拍板后按选定方式发布 |

## 3. 已交付家底（Shipped Capabilities — 无真实证据不入账）

| 模块 / 能力 | 状态 | 代码与测试/巡检证据 |
| --- | --- | --- |
| 单 Skill 自包含守卫引擎 | 已上线 | `skills/rotguard/scripts/guard.py`（零外部依赖 Python 3 标准库，`selftest` 13/13） |
| 明面 `docs/TASKS.md` 总盘 + 轻工单引擎 | 已上线 | `work-new` / `work-archive`（强校验 `[x]` 与 `## Evidence`）+ 前进式 `status` 作战台 |
| Gate 1–4 权威、时间链、代码对账与反作弊 | 已上线 | `active_docs_forbid` 跨文档禁词 + `tokenize` 剥注释零引用反作弊（`test_engine.py`） |
| Gate 5 OpenSpec 协同与双阈值 `strict` 防绕过 | 已上线 | 自动收录活 spec、拦空壳与忘归档 change；`strict` 拦 ≥3 文件或 ≥200 行裸改 |
| Gate 6 目录归类秩序与僵尸计划拦截 | 已上线 | 根目录白名单 + `docs/` 五区 + 忘归档工单拦截 |
| Git `pre-commit` 自动刹车与双版本 CI | 已上线 | `install-hook` 安全追加 + `.github/workflows/ci.yml`（Python 3.10 / 3.12 全绿） |

## 4. 近期战报（Recent Archive Log）

- **2026-12-25（v3.0，D-012）**：从“纯门口保安”升级为“明面 `docs/TASKS.md` 作战总盘 + `work-new`/`work-archive` 轻工单节拍 + 隐形门禁”三位一体，`selftest` 13/13、单测 18/18 全绿。
- **2026-12-14（v2.2，D-011）**：根据「申论严审官」实测堵住 4 类假绿盲区（`active_docs_forbid`、空壳 OpenSpec、双阈值 `strict`、僵尸计划与测试门禁显性可见）。
- **2026-12-09（v1.0 → v2.0，D-001~D-008）**：完成自包含单 Skill 重构、隐藏 `.rotguard/` 与 OpenSpec 一等公民护航并开源至 GitHub。
