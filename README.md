<p align="center">
  <img src="assets/hero-banner.svg" alt="rotguard — The Guard and Standard for Vibe Coding" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml"><img src="https://github.com/Gdenian/rotguard/actions/workflows/ci.yml/badge.svg" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/skill-1%20self--contained%20skill-38BDF8" alt="1 Self-Contained Skill" />
  <img src="https://img.shields.io/badge/dependencies-0%20(Python%20stdlib)-10B981" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/guard%20cost-0%20tokens-059669" alt="0-Token Guard" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-64748B" alt="MIT License" /></a>
</p>

<p align="center">
  <b>English</b> · <a href="README.zh-CN.md">简体中文</a> · <a href="skills/rotguard/SKILL.md">The Skill</a> · <a href="docs/design/2026-12-09-rotguard-v2-design.md">v2 Design Spec</a> · <a href="examples/xiaolaoshi-extract">OpenSpec + Swift Example</a>
</p>

---

## 💥 The Biggest Pain in Vibe Coding: You Don't Know What You Don't Know

Almost everyone building a real app with AI hits the same invisible wall — and **blames themselves or the model**, because they don't know what the problem is:

1. **Week 1 feels magical. Week 3 starts collapsing.** You ask for one small feature, and two things you fixed last week quietly break.
2. **Zombie features keep coming back.** You explicitly told the AI last week *"drop design v1, kill the leaderboard."* Two chats later, the AI reads an unmarked old doc and puts it right back.
3. **The AI says *"All fixed and tested!"* — and bluffs you.** When you aren't reading every line of code, you can't tell if the AI drifted a core rule or dropped an unused fake constant to look compliant.
4. **The hidden root cause:** The AI didn't suddenly get dumber. **Your project grew past chat memory — with no _Standard_ and no _Guard_.**

**`rotguard` is 1 self-contained Skill + an invisible 0-token auto-guard.** Say **one sentence** at the start of your project, and then just Vibe Code normally — no manual commands to memorize, no token-burning 6-agent factory.

<p align="center">
  <img src="assets/architecture-comparison.svg" alt="Why Vibe Coding Collapses Without a Guard vs With rotguard Standard and Guard" width="100%" />
</p>

---

## ⚡ One Skill · One Sentence · Zero Ongoing Maintenance

Install the single self-contained skill folder [`skills/rotguard/`](skills/rotguard/) (or just point your agent to this repo) and paste **this one sentence** inside your project:

```text
Set up rotguard from https://github.com/Gdenian/rotguard (skills/rotguard/SKILL.md) in this repo: initialize the hidden .rotguard/ guard and Git pre-commit auto-brake, map our active authorities and decisions, lock at least 3 critical rules with anti-cheat reference checks, and make selftest, index, and check pass.
```

### What Happens Automatically After That (Automatic Transmission)

You don't need to remember any CLI flags or sub-skills ever again:

1. **Visible `docs/TASKS.md` Command Board + Clean 5-Zone Docs**: `init` creates a visible `docs/TASKS.md` (Current Battle · Next Up · Evidence-Backed Shipped Base · Recent Battle Log), `docs/{product,design,plans,evidence,archive}/`, and `.rotguard/TRUTH-INDEX.md` (`~1.5KB`) — open your repo 10 days later and know where everything stands in **10 seconds**.
2. **One Battle = One Lightweight Work Packet (AI-Maintained)**: Instead of scattered guerrilla edits, the AI automatically runs `work-new` (`docs/plans/active/`) for non-trivial changes, checks off `[x]` tasks, records real test/UI evidence under `## Evidence`, archives via `work-archive` (anti-bluff verified!), and logs a 1-row battle note in `docs/TASKS.md`.
3. **One-Screen Command Board (`guard.py status`)**: Prints your current active work packet progress, shipped base, top `Next Up` items from `docs/TASKS.md`, gate health, and every `Pending Decision` waiting for your call.
4. **Automatic Git `pre-commit` Brake — 6 Hard Gates (`0` Tokens · `0.08s`)**: Every commit is checked across Authority (+ `active_docs_forbid` cross-doc legacy term bans), Decision Timeline, Code Parity, Zero-Ref Anti-Cheat, OpenSpec (auto-detected — rejects empty `openspec/` shells & unarchived changes), and **Gate 6 Layout Hygiene** (root whitelist + `docs/` taxonomy + zombie unchecked plan detection). Turn on `"mode": "strict"` (or `init --strict`) to block any production commit touching **`>=3` files OR `>=200` lines** without a decision/spec update!

---

## 🧩 First-Class OpenSpec Synergy (Zero Setup for Beginners, Full Power for Complex Apps)

If your project uses **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** (`proposal → delta → archive` → `openspec/specs/`) — keep it! `rotguard` **does not replace OpenSpec**; it guards the exact blind spots OpenSpec leaves open:

- **No `openspec/` folder?** `rotguard` stays ultra-lightweight with zero extra dependencies or noise.
- **`openspec/` detected?** `rotguard` automatically switches on **First-Class OpenSpec Synergy**:
  1. **Zero Forgotten Specs**: `guard.py index` auto-discovers every `openspec/specs/*/spec.md` and folds them into `TRUTH-INDEX.md` (with SHA-256 staleness tracking — your entry doc can never go out of date).
  2. **Gate 5: OpenSpec Guard**: Automatically catches completed changes (`tasks.md` all `[x]`) that you forgot to `openspec archive`, and automatically runs `openspec validate --all --strict` when the CLI is installed.
  3. **Clear Division of Labor**: **OpenSpec** owns behavioral contract evolution (`proposal → delta → archive`); **`rotguard`** owns the ~1.5KB living truth index, superseding ADR timeline, dead-doc stamps, 0-token anti-cheat code parity, and Git `pre-commit` lock.

See [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/) for a live Swift + OpenSpec + `rotguard` example passing Gates 1–5.

---

## 🤔 Why Not Just Superpowers or GSD?

**They aren't competitors — they play three completely different roles on your team, and stack cleanly:**

| Role | Superpowers | GSD | 6-Agent Factory | **`rotguard`** |
| --- | --- | --- | --- | --- |
| **Identity** | **Craft Coach** (how to execute 1 task: plan → TDD) | **Shift Lead** (beat single-session context rot) | Full simulated dev team | **Project Standard & Auto-Brake Repo Guard** |
| **When Week-6 Overturns Week-1** | Old specs accumulate; no forced dead-doc stamp | Moves forward well; no supersede graph | Chat/manual sync | **Enforced `Supersedes ↔ Superseded By` + dead-doc stamp** |
| **Stops Zombie Features & Overreach** | Fresh chat can resurrect killed ideas | Manual doc hygiene | Depends on reviewer memory | **Explicit `Rejected` ban list + `Pending` human-only lock** |
| **Catches Silent Code Drift & Fake Fixes** | LLM review (costs tokens) | Subagent verify (costs tokens) | Multi-agent review ($$$) | **0-token `pre-commit` guard + Gate 4 Anti-Cheat (`0.08s`)** |
| **OpenSpec Protection** | Manual | Manual | Manual | **Auto-indexes `openspec/specs/` + Gate 5 unarchived & `strict` anti-bypass** |
| **Directory & File Hygiene** | No | No | No | **Built-in Gate 6** (root whitelist + 5-zone `docs/` enforcement) |
| **Global Project Visibility** | None | Phase state | Logs | **One-command `status` Control Board (health + pending locks)** |

> **Honest boundary:** Hacking a 2-day throwaway script whose requirements won't change? **Skip `rotguard`.** The moment you're building a real product that evolves past Week 2, put `rotguard` at the door.

---

## 🎯 Watch the Guard Catch 4 Real Rot Traps (0 Tokens · 0.08s)

<p align="center">
  <img src="assets/terminal-demo.svg" alt="rotguard terminal demo showing 4 real rot traps caught at 0 token cost" width="100%" />
</p>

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

    D1 -. "mark-superseded" .-> OLD1["docs/DESIGN-v2.md<br/>Stamped DEPRECATED"]
    D2 -. "mark-superseded" .-> OLD2["docs/DESIGN-v3.md<br/>Stamped DEPRECATED"]
    D3 ==> IDX[".rotguard/TRUTH-INDEX.md<br/>~1.5KB · Active Truth + OpenSpec Index"]

    style D1 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D2 fill:#1E293B,stroke:#64748B,color:#94A3B8
    style D3 fill:#064E3B,stroke:#10B981,color:#ECFDF5
    style IDX fill:#0C4A6E,stroke:#38BDF8,color:#E0F2FE
```

---

## 📦 Inside the Repository

```text
rotguard/
├── skills/rotguard/                 # THE ONE SELF-CONTAINED SKILL
│   ├── SKILL.md                     # Auto-setup + Auto-maintain + OpenSpec synergy + Clean audit
│   └── scripts/guard.py             # Zero-dependency Python 3 guard (auto-copies to .rotguard/)
├── .rotguard/                       # Dogfooding: rotguard guards itself (v1 → v2 live chain!)
├── examples/
│   ├── ts-web-app/                  # Lightweight Vibe Coding example (hidden .rotguard/, Gates 1–4)
│   └── xiaolaoshi-extract/          # Complex Swift + OpenSpec example (Gates 1–5)
└── tests/test_engine.py             # 12 automated tests (rot traps, pre-commit brake, OpenSpec gate)
```

<details>
<summary><b>🛠️ Manual CLI Reference &amp; <code>parity.json</code> Extractors (For Advanced / CI Users)</b></summary>

```bash
# Self-test the guard engine (9 positive + negative rot traps)
python3 skills/rotguard/scripts/guard.py selftest

# Initialize hidden .rotguard/, 5-zone docs/ home, AGENTS.md & Git pre-commit auto-brake
# Add --strict to block >=3-file prod commits that bypass OpenSpec/Decisions
python3 skills/rotguard/scripts/guard.py init --root /path/to/your-repo

# One-screen Project Control Board (health, OpenSpec, hygiene & pending human locks)
python3 .rotguard/guard.py status

# Rebuild .rotguard/TRUTH-INDEX.md (also auto-discovers openspec/specs/*/spec.md)
python3 .rotguard/guard.py index

# Run all 0-token gates (Gates 1–6 + custom_gates)
python3 .rotguard/guard.py check

# Open & archive a lightweight Work Packet (anti-bluff: requires all [x] + real ## Evidence)
python3 .rotguard/guard.py work-new fix-ocr-flow --title "Simplify 3-step OCR flow"
python3 .rotguard/guard.py work-archive fix-ocr-flow

# Stamp an old document dead (add --archive to also move it into docs/archive/)
python3 .rotguard/guard.py mark-superseded --file docs/design/old.md --by D-002 --archive
```

Built-in cross-language `parity.json` extractors (0 external deps): `regex`, `regex_all`, `json_path`, `python_const`, `contains`. Set `"symbol": "<Name>", "require_reference": true` to enable **Gate 4 Zero-Reference Anti-Cheat** (strips comments before checking production references).

</details>

## License

[MIT](LICENSE)
