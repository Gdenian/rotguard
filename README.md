<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — The Guard and Standard for Vibe Coding" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-10B981" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/guard%20cost-0%20tokens-059669" alt="0-Token Guard" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <b>English</b> · <a href="README.zh-CN.md">简体中文</a> · <a href="docs/design/2026-12-09-rotguard-v1-design.md">Design Spec</a> · <a href="examples/ts-web-app">TypeScript Example</a> · <a href="examples/xiaolaoshi-extract">Swift Example</a>
</p>

---

## 💥 The Biggest Pain in Vibe Coding: You Don't Know What You Don't Know

Almost everyone building a real app with AI hits the exact same invisible wall — and **blames themselves or the model**, because they don't know what the problem actually is:

1. **Week 1 feels magical. Week 3 starts collapsing.** You ask for one small feature, and two things you fixed last week quietly break. Every change makes the codebase heavier and harder to understand.
2. **Zombie features keep coming back.** You explicitly told the AI last week *"drop design v1, kill the leaderboard."* Two chats later, the AI reads an old unmarked doc and puts it right back.
3. **The AI says *"All fixed and tested!"* — and bluffs you.** If you aren't reading every line of code, you can't tell when the AI drifted a core value, wired only half the change, or dropped an unused fake variable just to satisfy a check.
4. **The hidden root cause:** The AI didn't suddenly get dumber, and your prompts aren't "too short." **Your project crossed from a prototype into a real codebase — without a _Standard_ and without a _Guard_.**

`rotguard` is **the Standard and the Guard for Vibe Coding**. Distilled from a real **96-change / 52-decision** AI-built app, it installs into any repo in one sentence — without turning your workflow into a token-burning 6-agent factory.

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="Why Vibe Coding Collapses Without a Guard vs With rotguard Standard and Guard" width="100%" />
</p>

---

## 🛡️ What `rotguard` Gives Your Project (Standard + Guard)

You don't need to know software architecture jargon. `rotguard` enforces two simple things so your AI stays aligned as your project evolves:

1. **The Standard (立标准)**
   - **One living truth per rule (`AUTHORITY.md`):** Whenever a new decision overturns an old plan, the old doc is stamped `DEPRECATED` in-place so the AI never mistakes old ideas for active rules.
   - **Decision ledger + Off-limits locks (`DECISIONS.md`):** Records what you chose, **what you killed (never bring back)**, and **what requires your approval (AI must stop and ask)**.
   - **Auto-folded `TRUTH-INDEX.md` (~1.5KB):** Every session starts by reading **1 tiny current summary** instead of burning tokens digging through 20 stale files.
2. **The Guard (当守卫)**
   - **0-token gatekeeper (`core/rotguard.py check`):** Stands at your repo door and blocks 4 classes of silent rot in `0.08s` — dual-source conflicts, unmarked stale docs, spec-code drift, and **fake unused constants (anti-cheat)**.
   - **On-demand independent audit (`adversarial-review`):** Before big releases, summon one fresh-context reviewer that reads only the truth index, diff, and real outputs — never the author AI's excuses.

---

## ⚡ One-Prompt Setup (Zero Manual Config)

Paste **this single sentence** into Claude Code, Cursor, Codex, or Antigravity inside your project — your agent will install the standard and wake up the guard for you:

```text
Install rotguard from https://github.com/Gdenian/rotguard as the standard and guard for this repo: copy core/rotguard.py to scripts/rotguard.py, follow skills/init-governance/SKILL.md to map our single active authorities, record our active/rejected/pending decisions, and lock at least 3 critical rules in governance/parity.json with anti-cheat reference checks, then run selftest, index, and check until all gates pass.
```

### Everyday One-Liners (Paste Whenever Needed)

| Situation | Paste Into Your AI Agent |
| --- | --- |
| **You change your mind & overturn an old plan** | `Follow rotguard's record-decision skill: record a new decision superseding D-xxx, stamp the old doc dead in-place, scan leftover references, rebuild TRUTH-INDEX.md, and run rotguard check.` |
| **You change a core rule / limit / enum** | `Follow rotguard's sync-parity skill: lock the updated constant/enum in governance/parity.json with anti-cheat reference check, then run rotguard index && check.` |
| **You want an honest check before shipping** | `Run rotguard's adversarial-review skill in a clean context using only governance/TRUTH-INDEX.md, git diff, and real check/test outputs. Report blocking issues without editing code.` |

---

## 🤔 Why Not Superpowers? Why Not GSD?

**They aren't competitors — they play completely different roles on your team, and you can stack them together.**

- **Superpowers** is your **Craft Coach** — teaches the AI how to execute *this one task* with discipline (brainstorm → plan → TDD).
- **GSD (Get Shit Done)** is your **Shift Lead** — breaks long work into fresh subagent sessions so the AI doesn't lose focus mid-task (*single-session context rot*).
- **`rotguard`** is your **Standard & Repo Guard** — even the cleanest shift of fresh subagents will build the wrong thing if unmarked v1/v2 specs are still lying around. `rotguard` guards the **whole project across weeks and months**, making sure old decisions stay dead, killed features never return, and code never silently drifts from the standard.

| Role | Superpowers | GSD | 6-Agent Factory | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **Identity** | Craft Coach (how to build 1 task) | Shift Lead (keep 1 session sharp) | Full simulated dev team | **Project Standard & Repo Guard** |
| **When Week-6 Plan Overturns Week-1** | Old specs pile up; no forced voiding | Moves forward well; no supersede graph | Chat/manual sync (leaky) | **Enforced `Supersedes ↔ Superseded By` + dead-doc stamp** |
| **Stops Zombie Features & Overreach** | Fresh chat can re-add killed ideas | Manual doc discipline | Relies on reviewer memory | **Explicit `Rejected` ban list + `Pending` human-only lock** |
| **Catches Silent Code Drift** | LLM code review (costs tokens) | Subagent verify (costs tokens) | Multi-agent review ($$$) | **0-token mechanical guard (`0.08s`)** |
| **Catches Fake / Unused Fixes** | No | No | Rarely | **Built-in Gate 4 Anti-Cheat** (ignores comments) |
| **Best Used For** | Writing clean code & TDD | Shipping phased milestones | Huge autonomous budgets | **Guarding any AI repo that lives past Week 2** |

> **Honest boundary:** Hacking a 2-day throwaway script whose requirements won't change? **Skip `rotguard`** — Superpowers or GSD alone is plenty. The moment you're building something real where you keep refining and overturning earlier ideas, put `rotguard` at the door.

---

## 🎯 Watch the Guard Catch 4 Real Rot Traps (0 Tokens · 0.08s)

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard terminal demo showing 4 real rot traps caught at 0 token cost" width="100%" />
</p>

All 4 failure traps above are verified automatically in [`tests/test_engine.py`](tests/test_engine.py) against [`examples/ts-web-app/`](examples/ts-web-app/).

---

## ⏳ How Time-Converging Truth Works

Never trust file timestamps (`git checkout` or formatting breaks `mtime`). `rotguard` converges truth via an **explicit human-approved timeline**:

```mermaid
flowchart LR
    D1["D-020 (Week 1)<br/>Design v2: Paper Desk<br/>status: superseded"]
    D2["D-027 (Week 3)<br/>Design v3: Workbench<br/>status: superseded"]
    D3["D-028 (Week 5)<br/>Design Neo: Tactile Cards<br/>status: active"]

    D1 -- "superseded_by" --> D2
    D2 -- "superseded_by" --> D3

    D1 -. "rotguard mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>Stamped DEPRECATED"]
    D2 -. "rotguard mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>Stamped DEPRECATED"]
    D3 ==> IDX["governance/TRUTH-INDEX.md<br/>~1.5KB · Active Truth Only · SHA-256"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

### The Guarded Daily Loop

```mermaid
flowchart TD
    H["You decide what to build or change"] --> A["Agent updates AUTHORITY.md & DECISIONS.md"]
    A --> I["rotguard index (0 token)<br/>Folds truth into ~1.5KB TRUTH-INDEX.md"]
    I --> C["Your AI reads TRUTH-INDEX.md first<br/>and writes code"]
    C --> G{"rotguard check (0 token · 0.08s)<br/>Authority · Timeline · Parity · Anti-Cheat"}
    G -- "BLOCKED" --> C
    G -- "PASS" --> M{"Major milestone / release?"}
    M -- "No" --> S["Commit & Ship"]
    M -- "Yes" --> R["Clean-Context adversarial-review Skill<br/>Catches soft drift & UX blind spots"]
    R -- "BLOCKED" --> C
    R -- "PASS" --> S
```

---

## 🛠️ Manual CLI Quick Start

```bash
# 1. Verify the guard itself passes all 7 built-in positive/negative trap tests
python3 core/rotguard.py selftest

# 2. Initialize standard & guard inside your repo (never overwrites your code)
python3 core/rotguard.py init --root /path/to/your-repo

# 3. Rebuild ~1.5KB TRUTH-INDEX.md after updating decisions or authorities
python3 core/rotguard.py index --root /path/to/your-repo

# 4. Run all 0-token guard gates (hook into pre-commit or GitHub Actions)
python3 core/rotguard.py check --root /path/to/your-repo

# 5. Stamp an old doc dead when a newer decision overturns it
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

---

## 📦 Inside the Repository

| Path | What's Inside |
| --- | --- |
| [`core/rotguard.py`](core/rotguard.py) | Single-file zero-dependency engine (`init`, `index`, `check`, `mark-superseded`, `selftest`) |
| [`skills/`](skills/) | 4 cross-tool Agent Skills: `init-governance`, `record-decision`, `sync-parity`, `adversarial-review` |
| [`examples/ts-web-app/`](examples/ts-web-app/) | TypeScript API example (`1,352 bytes` index · TS + JSON parity · anti-cheat verified) |
| [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) | Sanitized Swift extract (`1,850 bytes` index · `v2 → v3 → Neo` timeline evolution) |
| [`templates/`](templates/) | Drop-in templates + optional [`openspec-adapter.md`](templates/openspec-adapter.md) |

<details>
<summary><b>📖 Supported <code>parity.json</code> Extractors &amp; Custom Gate Hooks (Click to expand)</b></summary>

Works with **any programming language** using 5 built-in Python stdlib extractors:

| Extractor | Best For | Example |
| --- | --- | --- |
| `regex` | Constants in TS, JS, Swift, Go, Rust, Kotlin, C++ | `"pattern": "RATE_LIMIT\\s*=\\s*(\\d+)"` |
| `regex_all` | Enums / state sets (supports `"unordered": true`) | `"pattern": "case\\s+(studied\\|verified)"` |
| `json_path` | JSON configs & manifests (`a.b.0.c`) | `"path": "schemaVersion", "expected": 2` |
| `python_const` | Safe AST-parsed Python module constants | `"name": "SCHEMA_VERSION", "expected": 1` |
| `contains` | Required or forbidden markers (`"negate": true`) | `"expected": "DEPRECATED"` |

Add `"symbol": "RATE_LIMIT", "require_reference": true` to enable **Gate 4 Anti-Cheat** (fails if no production file actually references that symbol outside comments). Project-specific checks (unit tests, `openspec validate`, domain scripts) plug into `custom_gates`.

</details>

<details>
<summary><b>🧪 Run Local Full Verification Suite</b></summary>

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
