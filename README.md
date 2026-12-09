<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — Low-Token Anti-Rot Governance Layer for AI-Assisted Repos" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/dependencies-0%20(stdlib%20only)-10B981" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/gate%20cost-0%20tokens-059669" alt="0-Token Gates" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <b>English</b> · <a href="README.zh-CN.md">简体中文</a> · <a href="docs/design/2026-12-09-rotguard-v1-design.md">Design Spec</a> · <a href="examples/ts-web-app">TypeScript Example</a> · <a href="examples/xiaolaoshi-extract">Swift Example</a>
</p>

---

> **Week 1 with an AI coding agent feels magical. By Week 6, you've changed your mind five times** — now your agent keeps reading old v1/v2 docs, resurrecting features you already killed, and silently drifting code constants away from your specs.
>
> **`rotguard`** stops that rot without burning tokens on a 6-agent factory. It keeps **1 machine-folded truth index (~1.5KB)** for your agent to read first, stamps overturned docs dead in-place, and runs **0-token Python checks** before every commit. Distilled from a real **96-change / 52-ADR** AI-built codebase.

---

## ⚡ One-Prompt Setup (Let Your Agent Configure Everything)

Copy and paste **this single prompt** into Claude Code, Codex, Cursor, or Antigravity inside your project:

```text
Integrate rotguard from https://github.com/Gdenian/rotguard into this repository: copy core/rotguard.py to scripts/rotguard.py, follow skills/init-governance/SKILL.md to map our single-source authorities, record active/rejected/pending ADRs, and lock at least 3 critical code invariants in governance/parity.json with anti-cheat reference checks, then run selftest, index, and check until all gates pass.
```

### Everyday One-Liners (Paste Whenever Needed)

| What You Want | Paste Into Your Coding Agent |
| --- | --- |
| **Overturn an old design** | `Follow rotguard's record-decision skill: record a new ADR superseding D-xxx, stamp the old doc in-place, scan leftover references, rebuild TRUTH-INDEX.md, and run rotguard check.` |
| **Lock a new core rule** | `Follow rotguard's sync-parity skill: add a parity rule with anti-cheat reference check to governance/parity.json for the constant/enum we just changed, then run rotguard index && check.` |
| **Clean-context review** | `Run rotguard's adversarial-review skill in a clean context using only governance/TRUTH-INDEX.md, git diff, and real check/test outputs. Report blocking drift without editing code.` |

---

## 🤔 Why Not Just Use Superpowers or GSD?

**Short answer: they solve different problems — and you can stack `rotguard` right on top of them.**

Imagine constructing a building over 3 months while revising the blueprints 5 times:

- **Superpowers** is the **craft manual** — it forces your agent to brainstorm, plan, and write tests before touching code (**how to execute one task cleanly**).
- **GSD (Get Shit Done)** is **fresh shift rotation** — it splits long sessions into phases and fresh subagents so the model doesn't lose focus (**how to beat single-session context rot**).
- **`rotguard`** is the **archive "VOID" stamp + a 0-token laser caliper at the door** — even the freshest GSD subagent will build the wrong wall if old v1/v2 blueprints are still sitting unmarked in the folder. `rotguard` forces old docs to be stamped dead, folds only active truth into one `~1.5KB` index, blocks killed features from coming back, and verifies code constants deterministically at **0 token cost**.

| Dimension | Superpowers | GSD | 6-Agent Factory | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **Core Job** | Single-task execution discipline (plan → TDD) | Single-session context-rot prevention | End-to-end multi-agent simulation | **Cross-time truth convergence & 0-token anti-drift** |
| **When v3 Overturns v2** | Old specs accumulate; no forced deprecation | Great moving forward; no supersede graph | Chat / manual sync (easy to miss) | **Enforced `Supersedes ↔ Superseded By` + in-place marker** |
| **Killed-Feature Regression** | Fresh session may re-propose rejected ideas | Relies on manual doc hygiene | Depends on reviewer memory | **Explicit `Rejected` blocklist + `Pending` human lock** |
| **Spec-Code Constant Drift** | Caught via LLM code review (costs tokens) | Caught via subagent verify (costs tokens) | Caught via reviewer agents ($$$) | **0-token deterministic engine (`0.08s`)** |
| **Fake Unused Constants** | Not checked | Not checked | Rarely checked | **Built-in Gate 4 Anti-Cheat** (ignores comments) |
| **How to Use Together** | Keep for task TDD & planning | Keep for clean phased execution | — | **Drop underneath as your repo's truth & gate layer** |

> **Honest rule of thumb:** Building a 3-day throwaway script whose requirements won't change? **You don't need `rotguard`** — Superpowers or GSD alone is plenty. Reach for `rotguard` once your project spans weeks and newer decisions start overturning older ones.

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="Heavy 6-Agent Factory vs rotguard 4-Layer Low-Token Governance" width="100%" />
</p>

---

## 🎯 See It Catch 4 Real Rot Traps at 0 Token Cost

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard terminal demo showing 4 rot traps caught and all gates passing" width="100%" />
</p>

All 4 failure cases above are automated in [`tests/test_engine.py`](tests/test_engine.py) against [`examples/ts-web-app/`](examples/ts-web-app/) and run in **0.08s** with **0 LLM tokens**.

---

## ⏳ How Time-Weighted Convergence Works

Never trust file `mtime` (`git checkout` or formatting breaks it). `rotguard` converges truth through an **explicit, machine-checked superseding chain** that folds dead history out of your agent's context:

```mermaid
flowchart LR
    D1["D-020 (2026-11-02)<br/>Design v2: Paper Desk<br/>status: superseded"]
    D2["D-027 (2026-11-03)<br/>Design v3: Workbench<br/>status: superseded"]
    D3["D-028 (2026-11-04)<br/>Design Neo: Tactile Cards<br/>status: active"]

    D1 -- "superseded_by" --> D2
    D2 -- "superseded_by" --> D3

    D1 -. "rotguard mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>DEPRECATED header"]
    D2 -. "rotguard mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>DEPRECATED header"]
    D3 ==> IDX["governance/TRUTH-INDEX.md<br/>~1.5KB · Newest First · SHA-256"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

### The Daily Low-Token Workflow

```mermaid
flowchart TD
    H["Human approves decision / scope"] --> A["Agent updates AUTHORITY.md & DECISIONS.md"]
    A --> I["rotguard index (0 token)<br/>Rebuilds ~1.5KB TRUTH-INDEX.md"]
    I --> C["1 Working Agent reads TRUTH-INDEX.md<br/>and implements changes"]
    C --> G{"rotguard check (0 token · <0.1s)<br/>Authority · Chain · Parity · Anti-Cheat"}
    G -- "FAIL" --> C
    G -- "PASS" --> M{"Milestone / Major Change?"}
    M -- "No" --> S["Commit & Ship"]
    M -- "Yes" --> R["Clean-Context adversarial-review Skill<br/>Catches soft drift & UX blind spots"]
    R -- "BLOCKED" --> C
    R -- "PASS" --> S
```

---

## 🛠️ Manual CLI Quick Start (No Agent Needed)

```bash
# 1. Self-test the engine (proves all 7 positive & negative anti-rot traps work)
python3 core/rotguard.py selftest

# 2. Initialize rotguard inside your repository (non-destructive)
python3 core/rotguard.py init --root /path/to/your-repo

# 3. Rebuild compressed TRUTH-INDEX.md after updating governance docs
python3 core/rotguard.py index --root /path/to/your-repo

# 4. Run all 0-token gates (wire into pre-commit or GitHub Actions)
python3 core/rotguard.py check --root /path/to/your-repo

# 5. Stamp an old doc when a new ADR overturns it
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

---

## 📦 Real Cross-Stack Examples & Skills

| Path | What's Inside |
| --- | --- |
| [`core/rotguard.py`](core/rotguard.py) | Single-file zero-dependency engine (`init`, `index`, `check`, `mark-superseded`, `selftest`) |
| [`skills/`](skills/) | 4 cross-tool Agent Skills: `init-governance`, `record-decision`, `sync-parity`, `adversarial-review` |
| [`examples/ts-web-app/`](examples/ts-web-app/) | TypeScript API example (`1,352 bytes` index · TS + JSON parity · anti-cheat verified) |
| [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) | Sanitized Swift extract (`1,850 bytes` index · `v2 → v3 → Neo` superseding chain) |
| [`templates/`](templates/) | Drop-in `AGENTS.snippet.md`, `AUTHORITY.md`, `DECISIONS.md`, `parity.json`, and optional `openspec-adapter.md` |

<details>
<summary><b>📖 Supported <code>parity.json</code> Extractors &amp; Custom Gate Hooks (Click to expand)</b></summary>

`governance/parity.json` works with **any programming language** using 5 built-in stdlib extractors:

| Extractor | Best For | Example |
| --- | --- | --- |
| `regex` | Constants in TS, JS, Swift, Go, Rust, Kotlin, C++ | `"pattern": "RATE_LIMIT\\s*=\\s*(\\d+)"` |
| `regex_all` | Enums / state sets (supports `"unordered": true`) | `"pattern": "case\\s+(studied\\|verified)"` |
| `json_path` | JSON configs & manifests (`a.b.0.c`) | `"path": "schemaVersion", "expected": 2` |
| `python_const` | Safe AST-parsed Python module constants | `"name": "SCHEMA_VERSION", "expected": 1` |
| `contains` | Required or forbidden markers (`"negate": true`) | `"expected": "DEPRECATED"` |

Add `"symbol": "RATE_LIMIT", "require_reference": true` to enable **Gate 4 Anti-Cheat** (fails if no production file actually references that symbol outside comments).

Keep domain-specific checks in your own repo via `custom_gates` (e.g., `openspec validate --all --strict` or unit tests). See [`templates/openspec-adapter.md`](templates/openspec-adapter.md).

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
