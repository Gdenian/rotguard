# rotguard

> **Stop AI-assisted repositories from rotting — without burning tokens on a 6-agent factory.**

[简体中文说明 (README.zh-CN.md)](README.zh-CN.md) · [v1 Design Spec](docs/design/2026-12-09-rotguard-v1-design.md)

## Why `rotguard`?

Coding agents are already great at writing single-file code. What kills long-running AI projects is **project rot**:

1. **Time-decay split**: Later decisions overturn earlier product/architecture specs, but old docs stay unmarked — agents read stale docs and re-implement dead designs.
2. **Silent spec-code drift**: Docs say `limit = 6`, code drifts to `12`, or an agent leaves a dummy unused constant to pass naive checks.
3. **Token burn**: Running 6 always-on agents to review every change costs a fortune and adds heavy runtime friction.

`rotguard` is a **zero-dependency, low-token governance layer** distilled from a real 96-change / 52-ADR AI-built repository. It drops cleanly into any repo using **Claude Code, Codex, Cursor, Antigravity, or OpenSpec**.

## How It Works (4 Minimal Layers)

```text
Human Decision (ADR) ──► governance/AUTHORITY.md + DECISIONS.md
                                │
                                ▼  (0-token script: rotguard index)
                      governance/TRUTH-INDEX.md  (~1–2KB compressed entry for Agents)
                                │
                                ▼  (0-token script: rotguard check)
            [Gate 1: Authority] [Gate 2: Supersede Chain] [Gate 3: Parity] [Gate 4: Anti-Cheat]
                                │
                                ▼  (On-demand, clean-context Skill)
                      skills/adversarial-review/SKILL.md  (catches soft architecture drift)
```

1. **Single Active Authority + Explicit Superseding Chain** (`AUTHORITY.md`, `DECISIONS.md`): One `active` source per fact category. Newer human-approved decisions explicitly supersede older ones (`Supersedes ↔ Superseded By`) — never relying on fragile file `mtime`. Includes a **Rejected Options** list (anti-regression) and **Pending Decisions** lock (human-only).
2. **Machine-Generated `TRUTH-INDEX.md`**: Collapses superseded history into a 1–2KB newest-first truth digest embedded with a SHA-256 fingerprint. Agents read 1 tiny file instead of 20 stale docs.
3. **0-Token Deterministic Gates (`core/rotguard.py`)**: Pure Python 3 stdlib, single file, zero `pip install`. Enforces authority uniqueness, in-place deprecation headers on old docs, bidirectional decision links, cross-language declarative spec-code parity (`parity.json`), and **zero-reference anti-cheat** (every checked constant must actually be referenced in production code).
4. **On-Demand Low-Token Skills (`skills/`)**: Keep 1 working agent day-to-day; invoke `init-governance`, `record-decision`, `sync-parity`, or clean-context `adversarial-review` only when needed.

## 5-Minute Quick Start

```bash
# 1. Verify the engine catches all built-in rot traps
python3 core/rotguard.py selftest

# 2. Initialize governance in your own project
python3 core/rotguard.py init --root /path/to/your-repo

# 3. Rebuild compressed TRUTH-INDEX.md after editing AUTHORITY.md / DECISIONS.md / parity.json
python3 core/rotguard.py index --root /path/to/your-repo

# 4. Run all 0-token gates (hook into pre-commit or CI)
python3 core/rotguard.py check --root /path/to/your-repo

# 5. Stamp an old document when a newer decision overturns it
python3 core/rotguard.py mark-superseded --root /path/to/your-repo --file docs/old-spec.md --by D-002
```

## Examples Included

- [`examples/ts-web-app/`](examples/ts-web-app/): Cross-language TypeScript API example (`regex`, `regex_all`, `json_path`, anti-cheat reference check).
- [`examples/xiaolaoshi-extract/`](examples/xiaolaoshi-extract/): Sanitized real-world Swift governance slice showing multi-generation design superseding (`v2 → v3 → Neo`) and mastery-state parity.
- [`templates/openspec-adapter.md`](templates/openspec-adapter.md): Optional bridge if you also use OpenSpec.

## Run Tests

```bash
python3 core/rotguard.py selftest
python3 core/rotguard.py check
python3 -m unittest discover -s tests -v
```

## License

MIT
