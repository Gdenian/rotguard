# rotguard · Agent 工作指南

本仓库自身使用 `rotguard` v2 进行狗食验证（隐藏 `.rotguard/` + 自动门禁）。

<!-- rotguard:auto-guard:begin -->
## rotguard — Automatic Standard & Repo Guard

1. **Read First**: Before editing code or docs, always read `.rotguard/TRUTH-INDEX.md` (~1.5KB).
2. **Single Living Standard**: Never follow docs marked `superseded`; trust only `.rotguard/AUTHORITY.md`.
3. **Auto-Maintain on User Direction Change**: When the human explicitly changes scope, overturns an old plan, or kills a feature, automatically update `.rotguard/DECISIONS.md` (with `Supersedes ↔ Superseded By` or `Rejected`), stamp replaced docs dead via `python3 skills/rotguard/scripts/guard.py mark-superseded`, rebuild `.rotguard/TRUTH-INDEX.md` via `python3 skills/rotguard/scripts/guard.py index`, and mention the update in 1 plain sentence.
4. **Red Line (Never Legalize Drift)**: NEVER silently rewrite decisions or `parity.json` to match accidental/drifted code. NEVER decide `Pending Decisions` on behalf of the human — stop and ask.
5. **0-Token Gate Before Commit**: Run `python3 skills/rotguard/scripts/guard.py selftest && python3 skills/rotguard/scripts/guard.py check && python3 -m unittest discover -s tests -v` before finishing.
<!-- rotguard:auto-guard:end -->
