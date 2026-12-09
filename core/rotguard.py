#!/usr/bin/env python3
"""rotguard — Low-token anti-rot governance engine for AI-assisted repositories.

Zero external dependencies (Python 3 standard library only).

Subcommands:
  init            Scaffold governance/ files and AGENTS.md snippet
  index           Generate compressed governance/TRUTH-INDEX.md with SHA-256 fingerprint
  check           Run all 4 deterministic 0-token gates (+ optional custom gates)
  mark-superseded Stamp an in-place deprecation header onto a superseded Markdown doc
  selftest        Run built-in positive/negative anti-rot tests in a temp sandbox
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Canonical governance constants (locked by governance/parity.json)
SCHEMA_VERSION = 1
SUPPORTED_EXTRACTORS = (
    "regex",
    "regex_all",
    "json_path",
    "python_const",
    "contains",
)
VALID_DECISION_STATUSES = ("active", "superseded")
VALID_AUTHORITY_STATUSES = ("active", "superseded")

EMPTY_CELL_VALUES = {"", "-", "—", "--", "none", "n/a", "null", "无"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FINGERPRINT_RE = re.compile(r"<!--\s*rotguard:fingerprint=([a-f0-9]{64})\s*-->")
AUTHORITY_CLAIM_RE = re.compile(r"<!--\s*rotguard:authority=([^>]+?)\s*-->")
SUPERSEDED_MARKER_RE = re.compile(
    r"<!--\s*rotguard:status=superseded\s+by=([A-Za-z0-9._-]+)\s*-->",
    re.IGNORECASE,
)


@dataclass
class CheckResult:
    gate: str
    passed: bool
    message: str
    details: str = ""


@dataclass
class AuthorityEntry:
    category: str
    path: str
    status: str
    superseded_by: str
    notes: str
    line_no: int


@dataclass
class DecisionEntry:
    id: str
    date: str
    status: str
    supersedes: list[str]
    superseded_by: list[str]
    decision: str
    rationale: str
    line_no: int


@dataclass
class RejectedEntry:
    id: str
    date: str
    option: str
    why: str
    related: str


@dataclass
class PendingEntry:
    id: str
    topic: str
    options: str
    blocking: str


@dataclass
class DecisionLedger:
    decisions: list[DecisionEntry] = field(default_factory=list)
    rejected: list[RejectedEntry] = field(default_factory=list)
    pending: list[PendingEntry] = field(default_factory=list)


def strip_backticks(text: str) -> str:
    s = text.strip()
    if len(s) >= 2 and s[0] == "`" and s[-1] == "`":
        return s[1:-1].strip()
    return s


def parse_id_list(raw: str) -> list[str]:
    cleaned = raw.strip()
    if cleaned.lower() in EMPTY_CELL_VALUES:
        return []
    parts = re.split(r"[,，、;\s]+", cleaned)
    return [strip_backticks(p) for p in parts if p.strip() and p.strip().lower() not in EMPTY_CELL_VALUES]


def parse_markdown_table(lines: list[str], start_line: int = 1) -> list[tuple[int, list[str]]]:
    """Extract data rows (line_no, cells) from markdown pipe tables."""
    rows: list[tuple[int, list[str]]] = []
    in_table = False
    header_seen = False
    for idx, raw_line in enumerate(lines, start=start_line):
        line = raw_line.strip()
        if not line.startswith("|"):
            in_table = False
            header_seen = False
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not in_table:
            in_table = True
            header_seen = False
            continue
        if not header_seen:
            # Separator row like | --- | --- |
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells if c):
                header_seen = True
                continue
            header_seen = True
        rows.append((idx, cells))
    return rows


def parse_authority_file(path: Path) -> list[AuthorityEntry]:
    text = path.read_text(encoding="utf-8")
    entries: list[AuthorityEntry] = []
    for line_no, cells in parse_markdown_table(text.splitlines()):
        if len(cells) < 4:
            continue
        entries.append(
            AuthorityEntry(
                category=cells[0].strip(),
                path=strip_backticks(cells[1]),
                status=cells[2].strip().lower(),
                superseded_by="" if cells[3].strip().lower() in EMPTY_CELL_VALUES else strip_backticks(cells[3]),
                notes=cells[4].strip() if len(cells) > 4 else "",
                line_no=line_no,
            )
        )
    return entries


def parse_decisions_file(path: Path) -> DecisionLedger:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    sections: dict[str, tuple[int, list[str]]] = {}
    current_key: str | None = None
    buf: list[str] = []
    sec_start = 1

    def flush() -> None:
        if current_key is not None:
            sections[current_key] = (sec_start, list(buf))

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("## "):
            flush()
            heading = stripped[3:].strip().lower()
            if "rejected" in heading or "放弃" in heading:
                current_key = "rejected"
            elif "pending" in heading or "待拍板" in heading:
                current_key = "pending"
            elif "active" in heading or "decision" in heading or "决策" in heading:
                current_key = "decisions"
            else:
                current_key = None
            buf = []
            sec_start = idx + 1
        elif current_key is not None:
            buf.append(line)
    flush()

    ledger = DecisionLedger()

    if "decisions" in sections:
        start_no, sec_lines = sections["decisions"]
        for line_no, cells in parse_markdown_table(sec_lines, start_line=start_no):
            if len(cells) < 6:
                continue
            ledger.decisions.append(
                DecisionEntry(
                    id=strip_backticks(cells[0]),
                    date=cells[1].strip(),
                    status=cells[2].strip().lower(),
                    supersedes=parse_id_list(cells[3]),
                    superseded_by=parse_id_list(cells[4]),
                    decision=cells[5].strip(),
                    rationale=cells[6].strip() if len(cells) > 6 else "",
                    line_no=line_no,
                )
            )

    if "rejected" in sections:
        start_no, sec_lines = sections["rejected"]
        for _, cells in parse_markdown_table(sec_lines, start_line=start_no):
            if len(cells) < 4:
                continue
            ledger.rejected.append(
                RejectedEntry(
                    id=strip_backticks(cells[0]),
                    date=cells[1].strip(),
                    option=cells[2].strip(),
                    why=cells[3].strip(),
                    related=cells[4].strip() if len(cells) > 4 else "",
                )
            )

    if "pending" in sections:
        start_no, sec_lines = sections["pending"]
        for _, cells in parse_markdown_table(sec_lines, start_line=start_no):
            if len(cells) < 3:
                continue
            ledger.pending.append(
                PendingEntry(
                    id=strip_backticks(cells[0]),
                    topic=cells[1].strip(),
                    options=cells[2].strip(),
                    blocking=cells[3].strip() if len(cells) > 3 else "",
                )
            )

    return ledger


def compute_governance_fingerprint(root: Path) -> str:
    """Compute canonical SHA-256 over governance inputs so stale indexes are caught."""
    hasher = hashlib.sha256()
    for rel in ("governance/AUTHORITY.md", "governance/DECISIONS.md", "governance/parity.json"):
        p = root / rel
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        if p.exists():
            # Normalize line endings for cross-OS determinism
            normalized = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            hasher.update(normalized.encode("utf-8"))
        hasher.update(b"\0")
    return hasher.hexdigest()


def generate_truth_index(root: Path) -> str:
    authority_path = root / "governance/AUTHORITY.md"
    decisions_path = root / "governance/DECISIONS.md"
    parity_path = root / "governance/parity.json"

    authorities = parse_authority_file(authority_path) if authority_path.exists() else []
    ledger = parse_decisions_file(decisions_path) if decisions_path.exists() else DecisionLedger()
    parity_cfg: dict[str, Any] = {}
    if parity_path.exists():
        parity_cfg = json.loads(parity_path.read_text(encoding="utf-8"))

    fp = compute_governance_fingerprint(root)
    active_auth = [a for a in authorities if a.status == "active"]
    active_decisions = sorted(
        [d for d in ledger.decisions if d.status == "active"],
        key=lambda d: (d.date, d.id),
        reverse=True,
    )
    superseded_count = sum(1 for d in ledger.decisions if d.status == "superseded")

    out: list[str] = [
        "# TRUTH INDEX (Machine-Generated — Do Not Edit)",
        "",
        f"<!-- rotguard:fingerprint={fp} -->",
        f"<!-- rotguard:schema={SCHEMA_VERSION} -->",
        "",
        "> **Agent 必读入口**：本文件由 `rotguard index` 按时间推翻链自动折叠生成，已过滤 "
        f"{superseded_count} 条已作废历史决策。开工只认本索引与下列唯一活权威，不要翻旧草稿。",
        "",
        "## 1. Active Authorities (Single Source of Truth)",
        "",
        "| Category | Live File | Notes |",
        "| --- | --- | --- |",
    ]
    for a in active_auth:
        out.append(f"| {a.category} | `{a.path}` | {a.notes} |")

    out.extend(["", "## 2. Effective Decisions (Newest First)", ""])
    if active_decisions:
        for d in active_decisions:
            sup_note = f" _(supersedes {', '.join(d.supersedes)})_" if d.supersedes else ""
            out.append(f"- **{d.id}** ({d.date}){sup_note}: {d.decision}")
    else:
        out.append("- _(None)_")

    out.extend(["", "## 3. Do Not Reintroduce (Rejected Options)", ""])
    if ledger.rejected:
        for r in ledger.rejected:
            out.append(f"- **{r.id}**: {r.option} — {r.why}")
    else:
        out.append("- _(None)_")

    out.extend(["", "## 4. Pending Decisions (Human Only — Stop & Ask)", ""])
    if ledger.pending:
        for p in ledger.pending:
            out.append(f"- **{p.id}** {p.topic}: {p.options}")
    else:
        out.append("- _(None)_")

    rules = parity_cfg.get("rules", []) if isinstance(parity_cfg, dict) else []
    if rules:
        out.extend(["", "## 5. Locked Parity Invariants (0-Token Enforced)", ""])
        for rule in rules:
            rid = rule.get("id", "PAR")
            desc = rule.get("description", "")
            rfile = rule.get("file", "")
            out.append(f"- **{rid}**: {desc} (`{rfile}`)")

    out.append("")
    return "\n".join(out)


def has_deprecation_marker(doc_path: Path, expected_by: str) -> bool:
    """Check first 20 lines of a superseded doc for an explicit in-place marker."""
    lines = doc_path.read_text(encoding="utf-8", errors="replace").splitlines()[:20]
    head = "\n".join(lines)
    m = SUPERSEDED_MARKER_RE.search(head)
    if m and m.group(1) == expected_by:
        return True
    # Also accept readable deprecation banner mentioning exact ID
    if expected_by in head and any(
        token in head.lower() for token in ("superseded", "deprecated", "已作废", "已取代", "已被")
    ):
        return True
    return False


def gate_authority(root: Path, ledger: DecisionLedger, parity_cfg: dict[str, Any]) -> list[CheckResult]:
    results: list[CheckResult] = []
    auth_path = root / "governance/AUTHORITY.md"
    if not auth_path.exists():
        return [CheckResult("Gate 1: Authority", False, "Missing governance/AUTHORITY.md")]

    entries = parse_authority_file(auth_path)
    if not entries:
        return [CheckResult("Gate 1: Authority", False, "No authority rows found in governance/AUTHORITY.md")]

    decision_ids = {d.id for d in ledger.decisions}
    active_by_cat: dict[str, AuthorityEntry] = {}

    for entry in entries:
        if entry.status not in VALID_AUTHORITY_STATUSES:
            results.append(
                CheckResult(
                    "Gate 1: Authority",
                    False,
                    f"Invalid status '{entry.status}' for category '{entry.category}' (line {entry.line_no})",
                )
            )
            continue

        target = root / entry.path
        if entry.status == "active":
            if entry.category in active_by_cat:
                prev = active_by_cat[entry.category]
                results.append(
                    CheckResult(
                        "Gate 1: Authority",
                        False,
                        f"Dual-source conflict for category '{entry.category}': "
                        f"`{prev.path}` and `{entry.path}` are both active",
                    )
                )
            else:
                active_by_cat[entry.category] = entry

            if not target.exists():
                results.append(
                    CheckResult(
                        "Gate 1: Authority",
                        False,
                        f"Active authority file missing: `{entry.path}` (category '{entry.category}')",
                    )
                )
            else:
                # Ensure active file does not carry a superseded marker
                head = "\n".join(target.read_text(encoding="utf-8", errors="replace").splitlines()[:20])
                if SUPERSEDED_MARKER_RE.search(head):
                    results.append(
                        CheckResult(
                            "Gate 1: Authority",
                            False,
                            f"Active authority `{entry.path}` still carries a superseded header marker",
                        )
                    )
        else:
            # Superseded row checks
            if not entry.superseded_by:
                results.append(
                    CheckResult(
                        "Gate 1: Authority",
                        False,
                        f"Superseded authority `{entry.path}` missing Superseded By decision ID",
                    )
                )
            else:
                if decision_ids and entry.superseded_by not in decision_ids:
                    results.append(
                        CheckResult(
                            "Gate 1: Authority",
                            False,
                            f"Superseded authority `{entry.path}` cites unknown decision '{entry.superseded_by}'",
                        )
                    )
                if target.exists() and not has_deprecation_marker(target, entry.superseded_by):
                    results.append(
                        CheckResult(
                            "Gate 1: Authority",
                            False,
                            f"Stale doc trap: `{entry.path}` is superseded by {entry.superseded_by} "
                            f"but lacks in-place header marker (run `rotguard mark-superseded`)",
                        )
                    )

    # Scan markdown docs for unauthorized <!-- rotguard:authority=Category --> claims
    scan_dirs = parity_cfg.get("scan_dirs", ["docs", "governance"]) if isinstance(parity_cfg, dict) else ["docs", "governance"]
    for rel_dir in scan_dirs:
        base = root / rel_dir
        if not base.exists():
            continue
        for md_file in sorted(base.rglob("*.md")):
            rel_str = md_file.relative_to(root).as_posix()
            if rel_str in ("governance/AUTHORITY.md", "governance/TRUTH-INDEX.md"):
                continue
            head = "\n".join(md_file.read_text(encoding="utf-8", errors="replace").splitlines()[:25])
            if SUPERSEDED_MARKER_RE.search(head):
                continue
            for claim in AUTHORITY_CLAIM_RE.findall(head):
                cat = claim.strip()
                expected = active_by_cat.get(cat)
                if expected is None or expected.path != rel_str:
                    results.append(
                        CheckResult(
                            "Gate 1: Authority",
                            False,
                            f"Unauthorized authority claim in `{rel_str}` for category '{cat}' "
                            f"(active authority is `{expected.path if expected else 'NONE'}`)",
                        )
                    )

    if not results:
        results.append(
            CheckResult(
                "Gate 1: Authority",
                True,
                f"{len(active_by_cat)} active single-source authorities verified; 0 stale-doc traps",
            )
        )
    return results


def gate_decisions(root: Path, ledger: DecisionLedger) -> list[CheckResult]:
    results: list[CheckResult] = []
    dec_path = root / "governance/DECISIONS.md"
    if not dec_path.exists():
        return [CheckResult("Gate 2: Decisions", False, "Missing governance/DECISIONS.md")]

    by_id: dict[str, DecisionEntry] = {}
    all_ids: set[str] = set()

    for d in ledger.decisions:
        if d.id in all_ids:
            results.append(CheckResult("Gate 2: Decisions", False, f"Duplicate decision ID: {d.id}"))
        all_ids.add(d.id)
        by_id[d.id] = d

        if not DATE_RE.match(d.date):
            results.append(
                CheckResult("Gate 2: Decisions", False, f"Invalid date '{d.date}' on {d.id} (expected YYYY-MM-DD)")
            )
        if d.status not in VALID_DECISION_STATUSES:
            results.append(
                CheckResult("Gate 2: Decisions", False, f"Invalid status '{d.status}' on {d.id}")
            )

    for r in ledger.rejected:
        if r.id in all_ids:
            results.append(CheckResult("Gate 2: Decisions", False, f"Duplicate ID in Rejected table: {r.id}"))
        all_ids.add(r.id)

    for p in ledger.pending:
        if p.id in all_ids:
            results.append(CheckResult("Gate 2: Decisions", False, f"Duplicate ID in Pending table: {p.id}"))
        all_ids.add(p.id)

    # Bidirectional closure & chronological order
    for d in ledger.decisions:
        if d.status == "active" and d.superseded_by:
            results.append(
                CheckResult(
                    "Gate 2: Decisions",
                    False,
                    f"Active decision {d.id} must not have Superseded By ({', '.join(d.superseded_by)})",
                )
            )
        if d.status == "superseded" and not d.superseded_by:
            results.append(
                CheckResult("Gate 2: Decisions", False, f"Superseded decision {d.id} missing Superseded By ID")
            )

        for old_id in d.supersedes:
            old = by_id.get(old_id)
            if old is None:
                results.append(
                    CheckResult("Gate 2: Decisions", False, f"{d.id} supersedes unknown decision '{old_id}'")
                )
                continue
            if old.status != "superseded":
                results.append(
                    CheckResult(
                        "Gate 2: Decisions",
                        False,
                        f"{d.id} supersedes {old_id}, but {old_id} is still marked '{old.status}'",
                    )
                )
            if d.id not in old.superseded_by:
                results.append(
                    CheckResult(
                        "Gate 2: Decisions",
                        False,
                        f"Broken back-link: {d.id} supersedes {old_id}, but {old_id}.Superseded By omits {d.id}",
                    )
                )
            if DATE_RE.match(d.date) and DATE_RE.match(old.date) and d.date < old.date:
                results.append(
                    CheckResult(
                        "Gate 2: Decisions",
                        False,
                        f"Time inversion: {d.id} ({d.date}) supersedes newer {old_id} ({old.date})",
                    )
                )

        for new_id in d.superseded_by:
            newer = by_id.get(new_id)
            if newer is None:
                results.append(
                    CheckResult("Gate 2: Decisions", False, f"{d.id} superseded by unknown decision '{new_id}'")
                )
                continue
            if d.id not in newer.supersedes:
                results.append(
                    CheckResult(
                        "Gate 2: Decisions",
                        False,
                        f"Broken forward-link: {d.id} is superseded by {new_id}, but {new_id}.Supersedes omits {d.id}",
                    )
                )

    # Cycle detection on supersedes graph
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(node_id: str) -> bool:
        if node_id in visiting:
            return True
        if node_id in visited or node_id not in by_id:
            return False
        visiting.add(node_id)
        for nxt in by_id[node_id].supersedes:
            if dfs(nxt):
                return True
        visiting.remove(node_id)
        visited.add(node_id)
        return False

    for did in by_id:
        if dfs(did):
            results.append(CheckResult("Gate 2: Decisions", False, f"Cycle detected in supersedes graph involving {did}"))
            break

    # Check TRUTH-INDEX.md freshness
    index_path = root / "governance/TRUTH-INDEX.md"
    expected_fp = compute_governance_fingerprint(root)
    if not index_path.exists():
        results.append(
            CheckResult(
                "Gate 2: Decisions",
                False,
                "Missing governance/TRUTH-INDEX.md (run `rotguard index`)",
            )
        )
    else:
        index_text = index_path.read_text(encoding="utf-8")
        m = FINGERPRINT_RE.search(index_text)
        if not m or m.group(1) != expected_fp:
            results.append(
                CheckResult(
                    "Gate 2: Decisions",
                    False,
                    "Stale governance/TRUTH-INDEX.md fingerprint mismatch (run `rotguard index`)",
                )
            )

    if not results:
        active_cnt = sum(1 for d in ledger.decisions if d.status == "active")
        sup_cnt = sum(1 for d in ledger.decisions if d.status == "superseded")
        results.append(
            CheckResult(
                "Gate 2: Decisions",
                True,
                f"{active_cnt} active + {sup_cnt} superseded decisions valid; TRUTH-INDEX.md fresh",
            )
        )
    return results


def _normalize_py_value(val: Any) -> Any:
    if isinstance(val, tuple):
        return [_normalize_py_value(v) for v in val]
    if isinstance(val, list):
        return [_normalize_py_value(v) for v in val]
    if isinstance(val, dict):
        return {k: _normalize_py_value(v) for k, v in val.items()}
    return val


def extract_parity_value(file_path: Path, rule: dict[str, Any]) -> tuple[bool, Any, str]:
    extractor = rule.get("extractor", "")
    if extractor not in SUPPORTED_EXTRACTORS:
        return False, None, f"Unsupported extractor '{extractor}' (supported: {', '.join(SUPPORTED_EXTRACTORS)})"

    text = file_path.read_text(encoding="utf-8")

    if extractor == "regex":
        pattern = rule["pattern"]
        m = re.search(pattern, text, re.MULTILINE)
        if not m:
            return False, None, f"Pattern not matched: {pattern}"
        actual = m.group(1) if m.groups() else m.group(0)
        return True, actual, ""

    if extractor == "regex_all":
        pattern = rule["pattern"]
        matches = re.findall(pattern, text, re.MULTILINE)
        actual = [m[0] if isinstance(m, tuple) else m for m in matches]
        if rule.get("unordered"):
            actual = sorted(actual)
        return True, actual, ""

    if extractor == "json_path":
        data = json.loads(text)
        cur: Any = data
        for part in str(rule["path"]).split("."):
            if isinstance(cur, list):
                cur = cur[int(part)]
            elif isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return False, None, f"JSON path '{rule['path']}' missing segment '{part}'"
        return True, cur, ""

    if extractor == "python_const":
        target_name = rule["name"]
        tree = ast.parse(text)
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == target_name:
                        return True, _normalize_py_value(ast.literal_eval(node.value)), ""
            elif isinstance(node, ast.AnnAssign):
                if isinstance(node.target, ast.Name) and node.target.id == target_name and node.value is not None:
                    return True, _normalize_py_value(ast.literal_eval(node.value)), ""
        return False, None, f"Python constant '{target_name}' not found at module level"

    if extractor == "contains":
        needle = str(rule["expected"])
        present = needle in text
        return True, present, ""

    return False, None, f"Unhandled extractor '{extractor}'"


def _strip_comments(code: str, suffix: str) -> str:
    # Remove block comments /* ... */
    cleaned = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
    out_lines: list[str] = []
    for line in cleaned.splitlines():
        if suffix in (".py", ".sh", ".yaml", ".yml", ".toml", ".rb"):
            # Strip # comments not inside quotes (simple heuristic)
            if line.lstrip().startswith("#"):
                continue
            line = re.sub(r"\s+#.*$", "", line)
        else:
            if line.lstrip().startswith("//"):
                continue
            line = re.sub(r"(?<!:)//.*$", "", line)
        out_lines.append(line)
    return "\n".join(out_lines)


def _match_any_glob(rel_posix: str, globs: list[str]) -> bool:
    for pattern in globs:
        if fnmatch.fnmatch(rel_posix, pattern):
            return True
        # Handle **/*.ext when file is at top level or nested
        if pattern.startswith("**/") and fnmatch.fnmatch(rel_posix, pattern[3:]):
            return True
        if "/**/" in pattern:
            compact = pattern.replace("/**/", "/")
            if fnmatch.fnmatch(rel_posix, compact):
                return True
    return False


def collect_source_files(root: Path, source_globs: list[str], exclude_globs: list[str]) -> list[Path]:
    matched: list[Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.startswith(".git/"):
            continue
        if _match_any_glob(rel, exclude_globs):
            continue
        if _match_any_glob(rel, source_globs):
            matched.append(p)
    return matched


def symbol_is_referenced(
    root: Path,
    def_file: Path,
    symbol: str,
    source_globs: list[str],
    exclude_globs: list[str],
    allow_same_file: bool = False,
) -> bool:
    """Anti-cheat check: verify a parity-checked symbol is genuinely used in production code."""
    sym_re = re.compile(rf"\b{re.escape(symbol)}\b")
    def_resolved = def_file.resolve()
    candidates = collect_source_files(root, source_globs, exclude_globs)

    for cand in candidates:
        if cand.resolve() == def_resolved:
            if not allow_same_file:
                continue
            # Count occurrences outside simple definition lines
            raw = _strip_comments(cand.read_text(encoding="utf-8", errors="replace"), cand.suffix)
            def_line_re = re.compile(
                rf"^\s*(?:export\s+)?(?:const|let|var|static\s+let|final|enum|class|struct|interface|type)?\s*"
                rf"{re.escape(symbol)}\s*(?::[^=]+)?="
            )
            for line in raw.splitlines():
                if def_line_re.match(line):
                    continue
                if sym_re.search(line):
                    return True
        else:
            raw = _strip_comments(cand.read_text(encoding="utf-8", errors="replace"), cand.suffix)
            if sym_re.search(raw):
                return True
    return False


def gate_parity_and_anticheat(root: Path, parity_cfg: dict[str, Any]) -> tuple[list[CheckResult], list[CheckResult]]:
    parity_results: list[CheckResult] = []
    anticheat_results: list[CheckResult] = []

    parity_path = root / "governance/parity.json"
    if not parity_path.exists():
        parity_results.append(CheckResult("Gate 3: Parity", True, "No governance/parity.json configured (skipped)"))
        anticheat_results.append(CheckResult("Gate 4: Anti-Cheat", True, "No parity rules configured (skipped)"))
        return parity_results, anticheat_results

    version = parity_cfg.get("version")
    if version != SCHEMA_VERSION:
        parity_results.append(
            CheckResult(
                "Gate 3: Parity",
                False,
                f"parity.json version mismatch: expected {SCHEMA_VERSION}, got {version}",
            )
        )
        return parity_results, anticheat_results

    rules = parity_cfg.get("rules", [])
    source_globs = parity_cfg.get("source_globs", ["src/**/*", "core/**/*"])
    exclude_globs = parity_cfg.get("exclude_globs", ["**/tests/**", "**/*.test.*", "**/*.spec.*"])

    checked_rules = 0
    checked_refs = 0

    for rule in rules:
        rid = rule.get("id", "PAR")
        rel_file = rule.get("file", "")
        target = root / rel_file
        if not target.exists():
            parity_results.append(
                CheckResult("Gate 3: Parity", False, f"{rid}: target file missing `{rel_file}`")
            )
            continue

        checked_rules += 1
        ok, actual, err = extract_parity_value(target, rule)
        if not ok:
            parity_results.append(CheckResult("Gate 3: Parity", False, f"{rid}: {err} (`{rel_file}`)"))
            continue

        expected = rule.get("expected")
        extractor = rule.get("extractor")
        if extractor == "contains":
            want = not bool(rule.get("negate", False))
            matched = actual is want
        elif extractor == "regex":
            matched = str(actual) == str(expected)
        elif extractor == "regex_all" and rule.get("unordered"):
            matched = actual == sorted(expected)
        else:
            matched = actual == expected

        if not matched:
            parity_results.append(
                CheckResult(
                    "Gate 3: Parity",
                    False,
                    f"{rid} drift in `{rel_file}`: expected {expected!r}, got {actual!r}",
                )
            )

        if rule.get("require_reference"):
            symbol = rule.get("symbol", "").strip()
            if not symbol:
                anticheat_results.append(
                    CheckResult("Gate 4: Anti-Cheat", False, f"{rid}: require_reference=true but 'symbol' is empty")
                )
            else:
                checked_refs += 1
                allow_same = bool(rule.get("allow_same_file_reference", False))
                if not symbol_is_referenced(root, target, symbol, source_globs, exclude_globs, allow_same):
                    anticheat_results.append(
                        CheckResult(
                            "Gate 4: Anti-Cheat",
                            False,
                            f"{rid} ANTI-CHEAT FAIL: symbol `{symbol}` in `{rel_file}` has 0 production references",
                        )
                    )

    if not parity_results:
        parity_results.append(
            CheckResult("Gate 3: Parity", True, f"{checked_rules} spec-code parity rules matched")
        )
    if not anticheat_results:
        anticheat_results.append(
            CheckResult("Gate 4: Anti-Cheat", True, f"{checked_refs} parity symbols verified referenced in prod code")
        )
    return parity_results, anticheat_results


def gate_custom(root: Path, parity_cfg: dict[str, Any]) -> list[CheckResult]:
    results: list[CheckResult] = []
    custom_gates = parity_cfg.get("custom_gates", []) if isinstance(parity_cfg, dict) else []
    for cg in custom_gates:
        name = cg.get("name", "custom")
        cmd = cg.get("command", "")
        if not cmd:
            continue
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True)
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip()[:400]
            results.append(CheckResult(f"Custom Gate: {name}", False, f"Exited {proc.returncode}", detail))
        else:
            results.append(CheckResult(f"Custom Gate: {name}", True, "Passed"))
    return results


def run_all_checks(root: Path, skip_custom: bool = False) -> list[CheckResult]:
    decisions_path = root / "governance/DECISIONS.md"
    parity_path = root / "governance/parity.json"

    ledger = parse_decisions_file(decisions_path) if decisions_path.exists() else DecisionLedger()
    parity_cfg: dict[str, Any] = {}
    if parity_path.exists():
        try:
            parity_cfg = json.loads(parity_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return [CheckResult("Gate 3: Parity", False, f"Invalid JSON in governance/parity.json: {exc}")]

    results: list[CheckResult] = []
    results.extend(gate_authority(root, ledger, parity_cfg))
    results.extend(gate_decisions(root, ledger))
    p_res, ac_res = gate_parity_and_anticheat(root, parity_cfg)
    results.extend(p_res)
    results.extend(ac_res)
    if not skip_custom:
        results.extend(gate_custom(root, parity_cfg))
    return results


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gov_dir = root / "governance"
    gov_dir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()

    created: list[str] = []

    def write_if_missing(rel: str, content: str) -> None:
        target = root / rel
        if target.exists() and not args.force:
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    write_if_missing(
        "governance/AUTHORITY.md",
        "# Authority Routing Table\n\n"
        "| Category | Authority Path | Status | Superseded By | Notes |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Decision Ledger | `governance/DECISIONS.md` | active | — | Immutable decision chain |\n"
        "| Parity Contract | `governance/parity.json` | active | — | Machine-checked invariants |\n",
    )
    write_if_missing(
        "governance/DECISIONS.md",
        "# Decision Ledger (ADR)\n\n"
        "## Active & Superseded Decisions\n\n"
        "| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| D-001 | {today} | active | — | — | Adopt rotguard single-source governance | Prevent doc drift and low-signal context rot |\n\n"
        "## Rejected Options (Do Not Reintroduce)\n\n"
        "| ID | Date | Rejected Option | Why Rejected | Related |\n"
        "| --- | --- | --- | --- | --- |\n\n"
        "## Pending Decisions (Human Only)\n\n"
        "| ID | Topic | Options | Blocking |\n"
        "| --- | --- | --- | --- |\n",
    )
    write_if_missing(
        "governance/parity.json",
        json.dumps(
            {
                "version": SCHEMA_VERSION,
                "scan_dirs": ["docs", "governance"],
                "source_globs": ["src/**/*"],
                "exclude_globs": ["**/tests/**", "**/*.test.*"],
                "rules": [],
                "custom_gates": [],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
    )

    index_content = generate_truth_index(root)
    (gov_dir / "TRUTH-INDEX.md").write_text(index_content, encoding="utf-8")
    created.append("governance/TRUTH-INDEX.md")

    agents_snippet = (
        "# Governance Rules (rotguard)\n\n"
        "1. Read `governance/TRUTH-INDEX.md` first before editing any code or docs.\n"
        "2. Never follow documents marked `superseded`; check `governance/AUTHORITY.md` for the single active source.\n"
        "3. Never decide items in `Pending Decisions` on behalf of the human.\n"
        "4. Run `python3 core/rotguard.py check` before every commit.\n"
    )
    agents_path = root / "AGENTS.md"
    if not agents_path.exists():
        agents_path.write_text(agents_snippet, encoding="utf-8")
        created.append("AGENTS.md")
    else:
        print("[INFO] Existing AGENTS.md preserved. Add this block to it if not already present:\n")
        print(agents_snippet)

    print(f"[OK] Initialized rotguard in {root}")
    for rel in created:
        print(f"  + {rel}")
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    content = generate_truth_index(root)
    index_path = root / "governance/TRUTH-INDEX.md"
    if args.check_only:
        if not index_path.exists() or index_path.read_text(encoding="utf-8") != content:
            print("[FAIL] governance/TRUTH-INDEX.md is out of date. Run `rotguard index`.")
            return 1
        print("[PASS] governance/TRUTH-INDEX.md is up to date.")
        return 0
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(content, encoding="utf-8")
    print(f"[OK] Generated {index_path.relative_to(root)} ({len(content.encode('utf-8'))} bytes)")
    return 0


def cmd_mark_superseded(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    target = (root / args.file).resolve()
    if not target.exists():
        print(f"[FAIL] File not found: {target}")
        return 1
    text = target.read_text(encoding="utf-8")
    marker = f"<!-- rotguard:status=superseded by={args.by} -->"
    if marker in "\n".join(text.splitlines()[:20]):
        print(f"[OK] Already marked superseded by {args.by}: {args.file}")
        return 0
    banner = (
        f"{marker}\n"
        f"> **[DEPRECATED]** This document has been superseded by `{args.by}`. "
        f"Do not use it as implementation authority; consult `governance/TRUTH-INDEX.md`.\n\n"
    )
    target.write_text(banner + text, encoding="utf-8")
    print(f"[OK] Stamped superseded marker ({args.by}) onto {args.file}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    results = run_all_checks(root, skip_custom=args.skip_custom_gates)
    failed = [r for r in results if not r.passed]

    if args.json:
        payload = {
            "root": str(root),
            "ok": len(failed) == 0,
            "results": [
                {"gate": r.gate, "passed": r.passed, "message": r.message, "details": r.details}
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0 if not failed else 1

    for r in results:
        tag = "PASS" if r.passed else "FAIL"
        print(f"[{tag}] {r.gate}: {r.message}")
        if r.details:
            print(f"       {r.details}")
    print()
    if failed:
        print(f"RESULT: FAILED ({len(failed)} issue(s) caught at 0 token cost)")
        return 1
    print("RESULT: ALL GATES PASSED (0 token cost)")
    return 0


def _write_clean_fixture(base: Path) -> None:
    (base / "docs").mkdir(parents=True, exist_ok=True)
    (base / "src").mkdir(parents=True, exist_ok=True)
    (base / "governance").mkdir(parents=True, exist_ok=True)

    (base / "docs/spec-v1.md").write_text(
        "<!-- rotguard:status=superseded by=D-002 -->\n> [DEPRECATED] Superseded by D-002\n# Old Spec\n",
        encoding="utf-8",
    )
    (base / "docs/spec-v2.md").write_text(
        "<!-- rotguard:authority=Core Spec -->\n# Active Spec v2\nLimit is 6.\n",
        encoding="utf-8",
    )
    (base / "src/config.ts").write_text("export const DAILY_LIMIT = 6;\n", encoding="utf-8")
    (base / "src/scheduler.ts").write_text(
        "import { DAILY_LIMIT } from './config';\nexport function cap(n: number) { return Math.min(n, DAILY_LIMIT); }\n",
        encoding="utf-8",
    )
    (base / "governance/AUTHORITY.md").write_text(
        "# Authority\n\n"
        "| Category | Authority Path | Status | Superseded By | Notes |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Core Spec | `docs/spec-v2.md` | active | — | Current spec |\n"
        "| Core Spec | `docs/spec-v1.md` | superseded | D-002 | Old spec |\n",
        encoding="utf-8",
    )
    (base / "governance/DECISIONS.md").write_text(
        "# Decisions\n\n"
        "## Active & Superseded Decisions\n\n"
        "| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        "| D-001 | 2026-11-01 | superseded | — | D-002 | Daily limit 10 | Initial guess |\n"
        "| D-002 | 2026-12-01 | active | D-001 | — | Daily limit 6 | Prevent review debt |\n\n"
        "## Rejected Options (Do Not Reintroduce)\n\n"
        "| ID | Date | Rejected Option | Why Rejected | Related |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| R-001 | 2026-12-01 | Unlimited queue | Causes burnout | D-002 |\n\n"
        "## Pending Decisions (Human Only)\n\n"
        "| ID | Topic | Options | Blocking |\n"
        "| --- | --- | --- | --- |\n",
        encoding="utf-8",
    )
    (base / "governance/parity.json").write_text(
        json.dumps(
            {
                "version": SCHEMA_VERSION,
                "scan_dirs": ["docs", "governance"],
                "source_globs": ["src/**/*.ts"],
                "exclude_globs": ["**/*.test.ts"],
                "rules": [
                    {
                        "id": "PAR-001",
                        "description": "Daily limit must be 6",
                        "file": "src/config.ts",
                        "extractor": "regex",
                        "pattern": r"DAILY_LIMIT\s*=\s*(\d+)",
                        "expected": "6",
                        "symbol": "DAILY_LIMIT",
                        "require_reference": True,
                    }
                ],
                "custom_gates": [],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (base / "governance/TRUTH-INDEX.md").write_text(generate_truth_index(base), encoding="utf-8")


def cmd_selftest(_: argparse.Namespace) -> int:
    cases: list[tuple[str, bool]] = []

    def check_expect(name: str, base: Path, expect_ok: bool) -> None:
        res = run_all_checks(base, skip_custom=True)
        is_ok = all(r.passed for r in res)
        passed = is_ok == expect_ok
        cases.append((name, passed))
        status = "PASS" if passed else "FAIL"
        print(f"[SELFTEST {status}] {name}")
        if not passed:
            for r in res:
                print(f"    -> {r.gate} ({r.passed}): {r.message}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Clean baseline must pass
        c1 = root / "clean"
        _write_clean_fixture(c1)
        check_expect("1/7 clean valid repository passes all gates", c1, True)

        # 2. Dual-source active authority must fail
        c2 = root / "dual_auth"
        _write_clean_fixture(c2)
        (c2 / "governance/AUTHORITY.md").write_text(
            "# Authority\n\n"
            "| Category | Authority Path | Status | Superseded By | Notes |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Core Spec | `docs/spec-v2.md` | active | — | Current |\n"
            "| Core Spec | `docs/spec-v1.md` | active | — | Conflict! |\n",
            encoding="utf-8",
        )
        (c2 / "governance/TRUTH-INDEX.md").write_text(generate_truth_index(c2), encoding="utf-8")
        check_expect("2/7 dual active authority fails Gate 1", c2, False)

        # 3. Superseded doc without in-place deprecation header must fail
        c3 = root / "unmarked_stale"
        _write_clean_fixture(c3)
        (c3 / "docs/spec-v1.md").write_text("# Old Spec without marker\n", encoding="utf-8")
        check_expect("3/7 superseded doc missing in-place marker fails Gate 1", c3, False)

        # 4. Broken superseding back-link must fail
        c4 = root / "broken_chain"
        _write_clean_fixture(c4)
        (c4 / "governance/DECISIONS.md").write_text(
            (c4 / "governance/DECISIONS.md").read_text(encoding="utf-8").replace("| superseded | — | D-002 |", "| active | — | — |"),
            encoding="utf-8",
        )
        (c4 / "governance/TRUTH-INDEX.md").write_text(generate_truth_index(c4), encoding="utf-8")
        check_expect("4/7 broken supersedes back-link fails Gate 2", c4, False)

        # 5. Stale TRUTH-INDEX.md must fail
        c5 = root / "stale_index"
        _write_clean_fixture(c5)
        (c5 / "governance/DECISIONS.md").write_text(
            (c5 / "governance/DECISIONS.md").read_text(encoding="utf-8") + "\n",
            encoding="utf-8",
        )
        check_expect("5/7 stale TRUTH-INDEX.md fingerprint fails Gate 2", c5, False)

        # 6. Parity constant drift must fail
        c6 = root / "parity_drift"
        _write_clean_fixture(c6)
        (c6 / "src/config.ts").write_text("export const DAILY_LIMIT = 12;\n", encoding="utf-8")
        check_expect("6/7 spec-code constant drift fails Gate 3", c6, False)

        # 7. Zero-reference dummy constant must fail anti-cheat
        c7 = root / "anticheat"
        _write_clean_fixture(c7)
        (c7 / "src/scheduler.ts").write_text("export function cap(n: number) { return Math.min(n, 99); }\n", encoding="utf-8")
        check_expect("7/7 zero-reference dummy constant fails Gate 4 (Anti-Cheat)", c7, False)

    all_ok = all(ok for _, ok in cases)
    print(f"\nSELFTEST SUMMARY: {sum(1 for _, ok in cases if ok)}/{len(cases)} passed")
    return 0 if all_ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rotguard",
        description="Low-token anti-rot governance engine for AI-assisted repositories.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Scaffold governance/ files and AGENTS.md snippet")
    p_init.add_argument("--root", default=".", help="Target repository root")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing governance files")
    p_init.set_defaults(func=cmd_init)

    p_idx = sub.add_parser("index", help="Generate governance/TRUTH-INDEX.md")
    p_idx.add_argument("--root", default=".", help="Target repository root")
    p_idx.add_argument("--check-only", action="store_true", help="Verify index freshness without writing")
    p_idx.set_defaults(func=cmd_index)

    p_chk = sub.add_parser("check", help="Run all 0-token governance gates")
    p_chk.add_argument("--root", default=".", help="Target repository root")
    p_chk.add_argument("--skip-custom-gates", action="store_true", help="Skip custom_gates in parity.json")
    p_chk.add_argument("--json", action="store_true", help="Output structured JSON")
    p_chk.set_defaults(func=cmd_check)

    p_mark = sub.add_parser("mark-superseded", help="Stamp in-place deprecation header on an old doc")
    p_mark.add_argument("--root", default=".", help="Target repository root")
    p_mark.add_argument("--file", required=True, help="Relative path to old markdown doc")
    p_mark.add_argument("--by", required=True, help="Superseding decision ID (e.g. D-012)")
    p_mark.set_defaults(func=cmd_mark_superseded)

    p_self = sub.add_parser("selftest", help="Run built-in positive and negative anti-rot self-tests")
    p_self.set_defaults(func=cmd_selftest)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
