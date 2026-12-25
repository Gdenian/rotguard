#!/usr/bin/env python3
"""rotguard — The Guard & Standard for Vibe Coding.

Zero external dependencies (Python 3 standard library only).
Bundled directly inside the single `rotguard` skill so any repo gets:
  - Hidden `.rotguard/` standard & truth index (~1.5KB)
  - Automatic Git `pre-commit` brake (0 tokens, <0.1s)
  - 6 deterministic hard gates (Authority, Timeline, Parity, Anti-Cheat, OpenSpec, Layout)
  - One-command `status` project control board & optional `strict` anti-bypass mode

Subcommands:
  init            Set up hidden `.rotguard/`, layout skeleton, AGENTS.md & pre-commit hook
  status          Print a concise Project Control Board (health, pending decisions, progress)
  index           Generate compressed `.rotguard/TRUTH-INDEX.md` with SHA-256 fingerprint
  check           Run all 0-token hard gates (+ OpenSpec & custom gates)
  mark-superseded Stamp an in-place deprecation header (optionally --archive to docs/archive/)
  install-hook    Safely install/chain the Git pre-commit auto-brake hook
  selftest        Run built-in positive/negative anti-rot tests in a temp sandbox
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import tokenize
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

# Canonical guard constants (locked by .rotguard/parity.json)
SCHEMA_VERSION = 2
DEFAULT_GUARD_DIR = ".rotguard"
LEGACY_GUARD_DIR = "governance"
SUPPORTED_EXTRACTORS = (
    "regex",
    "regex_all",
    "json_path",
    "python_const",
    "contains",
)
VALID_DECISION_STATUSES = ("active", "superseded")
VALID_AUTHORITY_STATUSES = ("active", "superseded")
VALID_MODES = ("guided", "strict")
DEFAULT_STRICT_BYPASS_THRESHOLD = 3
DEFAULT_STRICT_BYPASS_LINES = 200
DEFAULT_PLAN_MAX_LINES = 600
DEFAULT_PLAN_MAX_UNCHECKED_ZERO_DONE = 20

DEFAULT_ROOT_ALLOWED_FILES = (
    "README.md",
    "README.*.md",
    "AGENTS.md",
    "CLAUDE.md",
    "LICENSE",
    "LICENSE.*",
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    ".env.example",
    "Makefile",
    "Justfile",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "tsconfig.json",
    "pyproject.toml",
    "requirements.txt",
    "Cargo.toml",
    "Cargo.lock",
    "go.mod",
    "go.sum",
    "Package.swift",
    "Package.resolved",
)
DEFAULT_ROOT_ALLOWED_DIRS = (
    ".git",
    ".github",
    ".rotguard",
    ".vscode",
    "governance",
    "docs",
    "src",
    "app",
    "lib",
    "core",
    "ios",
    "android",
    "web",
    "scripts",
    "tests",
    "openspec",
    "assets",
    "config",
    "examples",
    "skills",
    "packages",
    "public",
)
DEFAULT_DOCS_SUBDIRS = ("product", "design", "plans", "evidence", "archive")
DEFAULT_DOCS_ALLOWED_FILES = ("TASKS.md",)
DEFAULT_FORBIDDEN_PATTERNS = ("**/*.tmp", "**/*.bak", "**/*.orig")
WORK_EVIDENCE_PLACEHOLDER = "_(fill real test / check output before archiving)_"

EMPTY_CELL_VALUES = {"", "-", "—", "--", "none", "n/a", "null", "无"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FINGERPRINT_RE = re.compile(r"<!--\s*rotguard:fingerprint=([a-f0-9]{64})\s*-->")
AUTHORITY_CLAIM_RE = re.compile(r"<!--\s*rotguard:authority=([^>]+?)\s*-->")
SUPERSEDED_MARKER_RE = re.compile(
    r"<!--\s*rotguard:status=superseded\s+by=([A-Za-z0-9._-]+)\s*-->",
    re.IGNORECASE,
)
HOOK_BEGIN = "# rotguard:pre-commit:begin"
HOOK_END = "# rotguard:pre-commit:end"
AGENTS_BEGIN = "<!-- rotguard:auto-guard:begin -->"
AGENTS_END = "<!-- rotguard:auto-guard:end -->"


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


def resolve_guard_dir(root: Path) -> str:
    """Prefer hidden `.rotguard`, fall back to legacy `governance` if present."""
    if (root / DEFAULT_GUARD_DIR).exists():
        return DEFAULT_GUARD_DIR
    if (root / LEGACY_GUARD_DIR).exists():
        return LEGACY_GUARD_DIR
    return DEFAULT_GUARD_DIR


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
            if "rejected" in heading or "放弃" in heading or "禁区" in heading and "回流" in heading:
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


def discover_openspec_specs(root: Path) -> list[tuple[str, str]]:
    """Auto-discover active OpenSpec specs under openspec/specs/*/spec.md so none can be forgotten."""
    specs_root = root / "openspec" / "specs"
    if not specs_root.is_dir():
        return []
    discovered: list[tuple[str, str]] = []
    for spec_file in sorted(specs_root.glob("*/spec.md")):
        cap = spec_file.parent.name
        title = cap
        for line in spec_file.read_text(encoding="utf-8", errors="replace").splitlines()[:15]:
            s = line.strip()
            if s.startswith("# "):
                title = s[2:].strip()
                break
        discovered.append((cap, title))
    return discovered


def discover_openspec_changes(root: Path) -> tuple[list[str], list[str]]:
    """Return (in_progress_changes, completed_but_unarchived_changes) under openspec/changes/."""
    changes_dir = root / "openspec" / "changes"
    if not changes_dir.is_dir():
        return [], []
    in_progress: list[str] = []
    unarchived_done: list[str] = []
    for child in sorted(changes_dir.iterdir()):
        if not child.is_dir() or child.name == "archive" or child.name.startswith("."):
            continue
        tasks_file = child / "tasks.md"
        if not tasks_file.exists():
            in_progress.append(child.name)
            continue
        text = tasks_file.read_text(encoding="utf-8", errors="replace")
        checked = len(re.findall(r"^\s*-\s*\[[xX]\]", text, re.MULTILINE))
        unchecked = len(re.findall(r"^\s*-\s*\[\s\]", text, re.MULTILINE))
        if checked > 0 and unchecked == 0:
            unarchived_done.append(child.name)
        else:
            in_progress.append(child.name)
    return in_progress, unarchived_done


@dataclass
class WorkPacketInfo:
    slug: str
    rel_path: str
    title: str
    checked: int
    unchecked: int


def discover_work_packets(root: Path) -> tuple[list[WorkPacketInfo], int]:
    """Return (active_packets_in_docs_plans_active, archived_work_packets_count)."""
    active_dir = root / "docs" / "plans" / "active"
    packets: list[WorkPacketInfo] = []
    if active_dir.is_dir():
        for p in sorted(active_dir.glob("*.md")):
            text = p.read_text(encoding="utf-8", errors="replace")
            title = p.stem
            for line in text.splitlines()[:10]:
                s = line.strip()
                if s.startswith("# "):
                    title = re.sub(r"^Work Packet:\s*", "", s[2:].strip(), flags=re.IGNORECASE)
                    break
            checked = len(re.findall(r"^\s*-\s*\[[xX]\]", text, re.MULTILINE))
            unchecked = len(re.findall(r"^\s*-\s*\[\s\]", text, re.MULTILINE))
            packets.append(
                WorkPacketInfo(
                    slug=p.stem,
                    rel_path=p.relative_to(root).as_posix(),
                    title=title,
                    checked=checked,
                    unchecked=unchecked,
                )
            )

    archived_cnt = 0
    archive_dir = root / "docs" / "archive"
    if archive_dir.is_dir():
        for p in archive_dir.glob("*.md"):
            head = "\n".join(p.read_text(encoding="utf-8", errors="replace").splitlines()[:8])
            if "rotguard:work=archived" in head or re.match(r"^\d{4}-\d{2}-\d{2}-", p.name):
                archived_cnt += 1
    return packets, archived_cnt


def parse_tasks_board(root: Path) -> tuple[bool, list[str], int]:
    """Parse visible `docs/TASKS.md` for (exists, top_next_up_items, shipped_count)."""
    tasks_path = root / "docs" / "TASKS.md"
    if not tasks_path.is_file():
        return False, [], 0
    lines = tasks_path.read_text(encoding="utf-8", errors="replace").splitlines()
    section = ""
    next_lines: list[str] = []
    shipped_lines: list[str] = []
    for line in lines:
        s = line.strip()
        if s.startswith("## "):
            h = s[3:].lower()
            if "next" in h or "下一步" in h or "待办" in h:
                section = "next"
            elif "shipped" in h or "家底" in h or "已交付" in h or "已完成" in h:
                section = "shipped"
            else:
                section = "other"
            continue
        if section == "next":
            next_lines.append(line)
        elif section == "shipped":
            shipped_lines.append(line)

    next_items: list[str] = []
    for _, cells in parse_markdown_table(next_lines):
        if len(cells) >= 2 and cells[0] and cells[0].lower() not in EMPTY_CELL_VALUES:
            next_items.append(f"[{strip_backticks(cells[0])}] {cells[1]}")
    if not next_items:
        for line in next_lines:
            m = re.match(r"^\s*-\s*(?:\[\s\]\s*)?(.+)$", line)
            if m and not m.group(1).strip().startswith("_("):
                next_items.append(m.group(1).strip())

    shipped_cnt = len(parse_markdown_table(shipped_lines))
    if shipped_cnt == 0:
        shipped_cnt = sum(1 for l in shipped_lines if re.match(r"^\s*-\s*(?:\[[xX]\]\s*)?\S+", l))
    return True, next_items[:4], shipped_cnt


def compute_governance_fingerprint(root: Path, guard_dir: str | None = None) -> str:
    gdir = guard_dir or resolve_guard_dir(root)
    hasher = hashlib.sha256()
    for name in ("AUTHORITY.md", "DECISIONS.md", "parity.json"):
        rel = f"{gdir}/{name}"
        p = root / rel
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        if p.exists():
            normalized = p.read_text(encoding="utf-8").replace("\r\n", "\n")
            hasher.update(normalized.encode("utf-8"))
        hasher.update(b"\0")
    for cap, title in discover_openspec_specs(root):
        hasher.update(f"openspec:{cap}:{title}\0".encode("utf-8"))
    active_packets, _ = discover_work_packets(root)
    for pkt in active_packets:
        hasher.update(f"work:{pkt.slug}:{pkt.title}\0".encode("utf-8"))
    return hasher.hexdigest()


def generate_truth_index(root: Path, guard_dir: str | None = None) -> str:
    gdir = guard_dir or resolve_guard_dir(root)
    authority_path = root / gdir / "AUTHORITY.md"
    decisions_path = root / gdir / "DECISIONS.md"
    parity_path = root / gdir / "parity.json"

    authorities = parse_authority_file(authority_path) if authority_path.exists() else []
    ledger = parse_decisions_file(decisions_path) if decisions_path.exists() else DecisionLedger()
    parity_cfg: dict[str, Any] = {}
    if parity_path.exists():
        parity_cfg = json.loads(parity_path.read_text(encoding="utf-8"))

    fp = compute_governance_fingerprint(root, gdir)
    mode = str(parity_cfg.get("mode", "guided")) if isinstance(parity_cfg, dict) else "guided"
    openspec_specs = discover_openspec_specs(root)
    active_packets, _ = discover_work_packets(root)
    has_tasks_board, _, _ = parse_tasks_board(root)
    active_auth = [a for a in authorities if a.status == "active"]
    active_decisions = sorted(
        [d for d in ledger.decisions if d.status == "active"],
        key=lambda d: (d.date, d.id),
        reverse=True,
    )
    superseded_count = sum(1 for d in ledger.decisions if d.status == "superseded")

    board_tag = "`docs/TASKS.md`" if has_tasks_board else "none"
    out: list[str] = [
        "# TRUTH INDEX (Auto-Generated by rotguard — Do Not Edit)",
        "",
        f"<!-- rotguard:fingerprint={fp} -->",
        f"<!-- rotguard:schema={SCHEMA_VERSION} -->",
        "",
        f"> **Control Snapshot**: Mode=`{mode}` · Task Board={board_tag} · Active Work Packets=`{len(active_packets)}` · "
        f"Active Standards=`{len(active_auth)}` · Effective Decisions=`{len(active_decisions)}` ({superseded_count} superseded hidden) · "
        f"Pending Human Locks=`{len(ledger.pending)}` · OpenSpec=`{len(openspec_specs)}`",
        "> **Rule**: Follow ONLY this index and active files below. Run non-trivial work via Work Packets (`work-new` → `[x]` + Evidence → `work-archive` + `docs/TASKS.md`).",
        "",
    ]
    if active_packets:
        out.extend(["## 0. Current Battle (Active Work Packets)", ""])
        for pkt in active_packets:
            total = pkt.checked + pkt.unchecked
            out.append(f"- **`{pkt.rel_path}`** — {pkt.title} (`{pkt.checked}/{total}` tasks done)")
        out.append("")

    out.extend(
        [
            "## 1. Active Authorities (Single Living Standard)",
            "",
            "| Category | Live File | Notes |",
            "| --- | --- | --- |",
        ]
    )
    for a in active_auth:
        out.append(f"| {a.category} | `{a.path}` | {a.notes} |")

    out.extend(["", "## 2. Effective Decisions (Newest First)", ""])
    if active_decisions:
        for d in active_decisions:
            sup_note = f" _(supersedes {', '.join(d.supersedes)})_" if d.supersedes else ""
            out.append(f"- **{d.id}** ({d.date}){sup_note}: {d.decision}")
    else:
        out.append("- _(None)_")

    out.extend(["", "## 3. Do Not Reintroduce (Banned / Rejected)", ""])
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

    openspec_specs = discover_openspec_specs(root)
    if openspec_specs:
        out.extend(["", f"## 5. Active OpenSpec Capabilities ({len(openspec_specs)} Auto-Discovered)", ""])
        for cap, title in openspec_specs:
            out.append(f"- **{cap}**: `openspec/specs/{cap}/spec.md` — {title}")

    rules = parity_cfg.get("rules", []) if isinstance(parity_cfg, dict) else []
    if rules:
        sec_num = 6 if openspec_specs else 5
        out.extend(["", f"## {sec_num}. Locked Code Invariants (0-Token Guarded)", ""])
        for rule in rules:
            rid = rule.get("id", "PAR")
            desc = rule.get("description", "")
            rfile = rule.get("file", "")
            out.append(f"- **{rid}**: {desc} (`{rfile}`)")

    out.append("")
    return "\n".join(out)


def has_deprecation_marker(doc_path: Path, expected_by: str) -> bool:
    lines = doc_path.read_text(encoding="utf-8", errors="replace").splitlines()[:20]
    head = "\n".join(lines)
    m = SUPERSEDED_MARKER_RE.search(head)
    if m and m.group(1) == expected_by:
        return True
    if expected_by in head and any(
        token in head.lower() for token in ("superseded", "deprecated", "已作废", "已取代", "已被")
    ):
        return True
    return False


def gate_authority(root: Path, gdir: str, ledger: DecisionLedger, parity_cfg: dict[str, Any]) -> list[CheckResult]:
    results: list[CheckResult] = []
    auth_path = root / gdir / "AUTHORITY.md"
    if not auth_path.exists():
        return [CheckResult("Gate 1: Authority", False, f"Missing {gdir}/AUTHORITY.md")]

    entries = parse_authority_file(auth_path)
    if not entries:
        return [CheckResult("Gate 1: Authority", False, f"No authority rows found in {gdir}/AUTHORITY.md")]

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
                            f"but lacks in-place header marker (run `guard.py mark-superseded`)",
                        )
                    )

    default_scan = ["docs", gdir]
    scan_dirs = parity_cfg.get("scan_dirs", default_scan) if isinstance(parity_cfg, dict) else default_scan
    for rel_dir in scan_dirs:
        base = root / rel_dir
        if not base.exists():
            continue
        for md_file in sorted(base.rglob("*.md")):
            rel_str = md_file.relative_to(root).as_posix()
            if rel_str in (f"{gdir}/AUTHORITY.md", f"{gdir}/TRUTH-INDEX.md"):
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

    # Cross-doc contradiction guard: scan active authority docs + AGENTS.md/CLAUDE.md for banned legacy terms
    forbid_rules = parity_cfg.get("active_docs_forbid", []) if isinstance(parity_cfg, dict) else []
    if forbid_rules:
        scan_targets: list[Path] = []
        seen_paths: set[Path] = set()
        default_excluded = {f"{gdir}/DECISIONS.md", f"{gdir}/parity.json", f"{gdir}/AUTHORITY.md", f"{gdir}/TRUTH-INDEX.md"}
        for a in active_by_cat.values():
            if a.path in default_excluded:
                continue
            p = (root / a.path).resolve()
            if p.is_file() and p not in seen_paths:
                seen_paths.add(p)
                scan_targets.append(p)
        for root_guide in ("AGENTS.md", "CLAUDE.md"):
            p = (root / root_guide).resolve()
            if p.is_file() and p not in seen_paths:
                seen_paths.add(p)
                scan_targets.append(p)

        for frule in forbid_rules:
            fid = frule.get("id", "DOC")
            term = str(frule.get("term", ""))
            if not term:
                continue
            reason = str(frule.get("reason", "forbidden legacy term"))
            use_regex = bool(frule.get("regex", False))
            excl = list(frule.get("exclude", []))
            for target_file in scan_targets:
                rel_str = target_file.relative_to(root.resolve()).as_posix()
                if excl and _match_any_glob(rel_str, excl):
                    continue
                lines = target_file.read_text(encoding="utf-8", errors="replace").splitlines()
                for line_no, line in enumerate(lines, start=1):
                    hit = bool(re.search(term, line)) if use_regex else (term in line)
                    if hit:
                        results.append(
                            CheckResult(
                                "Gate 1: Authority",
                                False,
                                f"{fid} doc contradiction in `{rel_str}:{line_no}`: "
                                f"legacy term `{term}` still present ({reason})",
                            )
                        )
                        break

    if not results:
        results.append(
            CheckResult(
                "Gate 1: Authority",
                True,
                f"{len(active_by_cat)} active single-source authorities verified; 0 stale-doc traps",
            )
        )
    return results


def gate_decisions(root: Path, gdir: str, ledger: DecisionLedger) -> list[CheckResult]:
    results: list[CheckResult] = []
    dec_path = root / gdir / "DECISIONS.md"
    if not dec_path.exists():
        return [CheckResult("Gate 2: Decisions", False, f"Missing {gdir}/DECISIONS.md")]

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

    index_path = root / gdir / "TRUTH-INDEX.md"
    expected_fp = compute_governance_fingerprint(root, gdir)
    if not index_path.exists():
        results.append(
            CheckResult("Gate 2: Decisions", False, f"Missing {gdir}/TRUTH-INDEX.md (run `guard.py index`)")
        )
    else:
        index_text = index_path.read_text(encoding="utf-8")
        m = FINGERPRINT_RE.search(index_text)
        if not m or m.group(1) != expected_fp:
            results.append(
                CheckResult(
                    "Gate 2: Decisions",
                    False,
                    f"Stale {gdir}/TRUTH-INDEX.md fingerprint mismatch (run `guard.py index`)",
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
        return True, needle in text, ""

    return False, None, f"Unhandled extractor '{extractor}'"


def _strip_comments(code: str, suffix: str) -> str:
    if suffix == ".py":
        try:
            tokens = tokenize.generate_tokens(io.StringIO(code).readline)
            out_lines: dict[int, list[str]] = {}
            for tok in tokens:
                if tok.type == tokenize.COMMENT:
                    continue
                if tok.type in (tokenize.NL, tokenize.NEWLINE, tokenize.ENDMARKER):
                    continue
                line_no = tok.start[0]
                out_lines.setdefault(line_no, []).append(tok.string)
            return "\n".join(" ".join(parts) for _, parts in sorted(out_lines.items()))
        except tokenize.TokenError:
            pass
    if suffix in (".py", ".sh", ".yaml", ".yml", ".toml", ".rb"):
        kept: list[str] = []
        for line in code.splitlines():
            if line.lstrip().startswith("#"):
                continue
            kept.append(re.sub(r"\s+#.*$", "", line))
        return "\n".join(kept)
    cleaned = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
    kept_c: list[str] = []
    for line in cleaned.splitlines():
        if line.lstrip().startswith("//"):
            continue
        kept_c.append(re.sub(r"(?<!:)//.*$", "", line))
    return "\n".join(kept_c)


def _match_any_glob(rel_posix: str, globs: list[str]) -> bool:
    for pattern in globs:
        if fnmatch.fnmatch(rel_posix, pattern):
            return True
        if pattern.startswith("**/") and fnmatch.fnmatch(rel_posix, pattern[3:]):
            return True
        if "/**/" in pattern and fnmatch.fnmatch(rel_posix, pattern.replace("/**/", "/")):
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
    sym_re = re.compile(rf"\b{re.escape(symbol)}\b")
    def_resolved = def_file.resolve()
    candidates = collect_source_files(root, source_globs, exclude_globs)

    for cand in candidates:
        if cand.resolve() == def_resolved:
            if not allow_same_file:
                continue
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


def gate_parity_and_anticheat(
    root: Path, gdir: str, parity_cfg: dict[str, Any]
) -> tuple[list[CheckResult], list[CheckResult]]:
    parity_results: list[CheckResult] = []
    anticheat_results: list[CheckResult] = []

    parity_path = root / gdir / "parity.json"
    if not parity_path.exists():
        parity_results.append(CheckResult("Gate 3: Parity", True, f"No {gdir}/parity.json configured (skipped)"))
        anticheat_results.append(CheckResult("Gate 4: Anti-Cheat", True, "No parity rules configured (skipped)"))
        return parity_results, anticheat_results

    version = parity_cfg.get("version")
    if version not in (1, SCHEMA_VERSION):
        parity_results.append(
            CheckResult(
                "Gate 3: Parity",
                False,
                f"parity.json version mismatch: expected {SCHEMA_VERSION} (or 1), got {version}",
            )
        )
        return parity_results, anticheat_results

    rules = parity_cfg.get("rules", [])
    source_globs = parity_cfg.get("source_globs", ["src/**/*", "app/**/*", "core/**/*"])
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
        parity_results.append(CheckResult("Gate 3: Parity", True, f"{checked_rules} spec-code parity rules matched"))
    if not anticheat_results:
        anticheat_results.append(
            CheckResult("Gate 4: Anti-Cheat", True, f"{checked_refs} parity symbols verified referenced in prod code")
        )
    return parity_results, anticheat_results


def gate_openspec(root: Path, parity_cfg: dict[str, Any]) -> list[CheckResult]:
    """Auto-activated first-class OpenSpec guard when `openspec/` exists in the repo."""
    openspec_dir = root / "openspec"
    if not openspec_dir.is_dir():
        return []

    results: list[CheckResult] = []
    specs = discover_openspec_specs(root)

    # Check for completed-but-unarchived changes under openspec/changes/
    in_progress, unarchived_done = discover_openspec_changes(root)
    archive_dir = openspec_dir / "changes" / "archive"
    archived_cnt = (
        sum(1 for c in archive_dir.iterdir() if c.is_dir() and not c.name.startswith("."))
        if archive_dir.is_dir()
        else 0
    )

    if len(specs) == 0 and len(in_progress) == 0 and len(unarchived_done) == 0 and archived_cnt == 0:
        results.append(
            CheckResult(
                "Gate 5: OpenSpec",
                False,
                "Empty OpenSpec shell detected: `openspec/` has 0 specs and 0 changes "
                "(create real specs/changes or remove `openspec/` to avoid dual-track confusion)",
            )
        )
        return results

    for ch in unarchived_done:
        results.append(
            CheckResult(
                "Gate 5: OpenSpec",
                False,
                f"Completed change forgot to archive: `openspec/changes/{ch}` (all tasks checked — run `openspec archive {ch}`)",
            )
        )

    # Run `openspec validate --all --strict` automatically if CLI is installed (unless disabled)
    os_cfg = parity_cfg.get("openspec", {}) if isinstance(parity_cfg, dict) else {}
    run_cli = bool(os_cfg.get("validate_cli", True))
    if run_cli and shutil.which("openspec"):
        proc = subprocess.run(
            ["openspec", "validate", "--all", "--strict"],
            cwd=root,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip()[:400]
            results.append(
                CheckResult("Gate 5: OpenSpec", False, "`openspec validate --all --strict` failed", detail)
            )

    if not results:
        results.append(
            CheckResult(
                "Gate 5: OpenSpec",
                True,
                f"{len(specs)} active OpenSpec specs auto-indexed; 0 unarchived completed changes",
            )
        )
    return results


def _root_filing_hint(filename: str) -> str:
    lower = filename.lower()
    if lower.endswith(".md"):
        return "move to docs/product/, docs/design/, docs/plans/, or docs/archive/"
    if lower.endswith((".py", ".sh", ".js", ".ts", ".rb")):
        return "move to scripts/, src/, or tests/"
    if lower.endswith((".png", ".jpg", ".jpeg", ".webp", ".svg", ".pdf")):
        return "move to assets/ or docs/evidence/"
    return "move into a proper subdirectory or explicitly allow in layout.root_allowed_files"


def gate_layout(root: Path, gdir: str, parity_cfg: dict[str, Any]) -> list[CheckResult]:
    """Gate 6: Enforce clean root whitelist, docs/ organization, and zero stray temp artifacts."""
    layout_cfg = parity_cfg.get("layout", {}) if isinstance(parity_cfg, dict) else {}
    if isinstance(layout_cfg, dict) and layout_cfg.get("enabled") is False:
        return [CheckResult("Gate 6: Layout", True, "Layout guard disabled in parity.json")]

    allowed_files = list(layout_cfg.get("root_allowed_files", DEFAULT_ROOT_ALLOWED_FILES))
    allowed_dirs = set(layout_cfg.get("root_allowed_dirs", DEFAULT_ROOT_ALLOWED_DIRS))
    allowed_dirs.add(gdir)
    docs_subdirs = set(layout_cfg.get("docs_allowed_subdirs", DEFAULT_DOCS_SUBDIRS))
    docs_allowed_files = list(layout_cfg.get("docs_allowed_files", DEFAULT_DOCS_ALLOWED_FILES))
    forbid_root_docs = bool(layout_cfg.get("forbid_root_docs_in_docs", False))
    forbidden_patterns = list(layout_cfg.get("forbidden_patterns", DEFAULT_FORBIDDEN_PATTERNS))

    results: list[CheckResult] = []

    for child in sorted(root.iterdir()):
        name = child.name
        if name == ".DS_Store":
            continue
        if child.is_dir():
            if name not in allowed_dirs:
                results.append(
                    CheckResult(
                        "Gate 6: Layout",
                        False,
                        f"Unapproved root directory `{name}/` (clean up or allow in layout.root_allowed_dirs)",
                    )
                )
        else:
            if not _match_any_glob(name, allowed_files):
                results.append(
                    CheckResult(
                        "Gate 6: Layout",
                        False,
                        f"Loose root file `{name}` violates root whitelist ({_root_filing_hint(name)})",
                    )
                )

    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for child in sorted(docs_dir.iterdir()):
            name = child.name
            if name == ".DS_Store":
                continue
            if child.is_dir():
                if docs_subdirs and name not in docs_subdirs:
                    allowed_str = ", ".join(sorted(docs_subdirs))
                    results.append(
                        CheckResult(
                            "Gate 6: Layout",
                            False,
                            f"Unapproved docs/ subdirectory `docs/{name}/` (use: {allowed_str})",
                        )
                    )
            elif forbid_root_docs and name.lower().endswith(".md") and not _match_any_glob(name, docs_allowed_files):
                allowed_str = ", ".join(sorted(docs_subdirs))
                results.append(
                    CheckResult(
                        "Gate 6: Layout",
                        False,
                        f"Uncategorized doc `docs/{name}` (only TASKS.md allowed directly in docs/; file others under docs/{{{allowed_str}}}/)",
                    )
                )

    # Zombie / bloated active plan detection under docs/plans/
    plans_dir = root / "docs" / "plans"
    if plans_dir.is_dir():
        max_lines = int(layout_cfg.get("plan_max_lines", DEFAULT_PLAN_MAX_LINES))
        max_unchecked = int(layout_cfg.get("plan_max_unchecked_zero_done", DEFAULT_PLAN_MAX_UNCHECKED_ZERO_DONE))
        for plan_file in sorted(plans_dir.glob("*.md")):
            text = plan_file.read_text(encoding="utf-8", errors="replace")
            head = "\n".join(text.splitlines()[:20])
            if SUPERSEDED_MARKER_RE.search(head):
                continue
            line_cnt = len(text.splitlines())
            checked = len(re.findall(r"^\s*-\s*\[[xX]\]", text, re.MULTILINE))
            unchecked = len(re.findall(r"^\s*-\s*\[\s\]", text, re.MULTILINE))
            rel_plan = plan_file.relative_to(root).as_posix()
            if line_cnt > max_lines or (unchecked >= max_unchecked and checked == 0):
                results.append(
                    CheckResult(
                        "Gate 6: Layout",
                        False,
                        f"Zombie/bloated active plan `{rel_plan}` ({line_cnt} lines, {unchecked} unchecked / {checked} checked) "
                        "— update progress, split, or archive via `guard.py mark-superseded --archive`",
                    )
                )

    # Active Work Packet checks under docs/plans/active/
    active_packets, _ = discover_work_packets(root)
    max_lines_wp = int(layout_cfg.get("plan_max_lines", DEFAULT_PLAN_MAX_LINES))
    for pkt in active_packets:
        pkt_path = root / pkt.rel_path
        line_cnt = len(pkt_path.read_text(encoding="utf-8", errors="replace").splitlines())
        if pkt.checked > 0 and pkt.unchecked == 0:
            results.append(
                CheckResult(
                    "Gate 6: Layout",
                    False,
                    f"Completed work packet forgot to archive: `{pkt.rel_path}` (all {pkt.checked} tasks [x] — "
                    f"run `python3 {gdir}/guard.py work-archive {pkt.slug}` and log in `docs/TASKS.md`)",
                )
            )
        elif line_cnt > max_lines_wp:
            results.append(
                CheckResult(
                    "Gate 6: Layout",
                    False,
                    f"Bloated active work packet `{pkt.rel_path}` ({line_cnt} lines > {max_lines_wp}) — split into smaller packets",
                )
            )

    if forbidden_patterns:
        for p in sorted(root.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            if rel.startswith(".git/") or p.name == ".DS_Store":
                continue
            if _match_any_glob(rel, forbidden_patterns):
                results.append(
                    CheckResult(
                        "Gate 6: Layout",
                        False,
                        f"Forbidden stray artifact `{rel}` (remove temp file or move to docs/evidence/ / assets/)",
                    )
                )

    if not results:
        results.append(
            CheckResult(
                "Gate 6: Layout",
                True,
                "Root whitelist, docs/ organization, and hygiene verified clean",
            )
        )
    return results


def gate_strict_bypass(
    root: Path, gdir: str, parity_cfg: dict[str, Any], allow_bypass: bool = False
) -> list[CheckResult]:
    """In `mode: strict`, block multi-file staged prod changes that bypass OpenSpec/Decisions."""
    mode = str(parity_cfg.get("mode", "guided")) if isinstance(parity_cfg, dict) else "guided"
    if mode not in VALID_MODES:
        return [
            CheckResult(
                "Gate 5: Strict Mode",
                False,
                f"Invalid mode '{mode}' in {gdir}/parity.json (expected: {', '.join(VALID_MODES)})",
            )
        ]
    if mode != "strict" or allow_bypass:
        return []
    if not (root / ".git").is_dir():
        return []

    proc = subprocess.run(
        ["git", "diff", "--cached", "--numstat"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return []
    staged: list[str] = []
    churn_by_file: dict[str, int] = {}
    for line in proc.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        add_s, del_s, fname = parts[0], parts[1], parts[2].strip()
        if not fname:
            continue
        staged.append(fname)
        churn = (int(add_s) if add_s.isdigit() else 0) + (int(del_s) if del_s.isdigit() else 0)
        churn_by_file[fname] = churn
    if not staged:
        return [CheckResult("Gate 5: Strict Mode", True, "Strict mode active (0 staged prod files)")]

    source_globs = parity_cfg.get("source_globs", ["src/**/*", "app/**/*", "core/**/*"])
    exclude_globs = parity_cfg.get("exclude_globs", ["**/tests/**", "**/*.test.*", "**/*.spec.*"])
    file_threshold = int(parity_cfg.get("strict_bypass_threshold", DEFAULT_STRICT_BYPASS_THRESHOLD))
    line_threshold = int(parity_cfg.get("strict_bypass_lines_threshold", DEFAULT_STRICT_BYPASS_LINES))

    staged_prod = [
        f for f in staged if _match_any_glob(f, source_globs) and not _match_any_glob(f, exclude_globs)
    ]
    staged_prod_lines = sum(churn_by_file.get(f, 0) for f in staged_prod)
    if len(staged_prod) < file_threshold and staged_prod_lines < line_threshold:
        return [
            CheckResult(
                "Gate 5: Strict Mode",
                True,
                f"Strict mode active ({len(staged_prod)}/{file_threshold} files, "
                f"{staged_prod_lines}/{line_threshold} lines — below bypass threshold)",
            )
        ]

    governance_globs = [
        f"{gdir}/DECISIONS.md",
        f"{gdir}/AUTHORITY.md",
        "docs/TASKS.md",
        "docs/archive/**/*",
        "openspec/changes/**/*",
        "openspec/specs/**/*",
        "docs/plans/**/*",
        "docs/design/**/*",
        "docs/product/**/*",
    ]
    has_staged_gov = any(_match_any_glob(f, governance_globs) for f in staged)
    in_progress_changes, _ = discover_openspec_changes(root)
    active_packets, _ = discover_work_packets(root)
    wip_packets = [p for p in active_packets if p.unchecked > 0 or (p.checked == 0 and p.unchecked == 0)]
    if has_staged_gov or in_progress_changes or wip_packets:
        return [
            CheckResult(
                "Gate 5: Strict Mode",
                True,
                f"Strict mode verified: {len(staged_prod)} prod file(s) / {staged_prod_lines} lines backed by active work packet/spec/decision",
            )
        ]

    return [
        CheckResult(
            "Gate 5: Strict Mode",
            False,
            f"STRICT BYPASS BLOCKED: {len(staged_prod)} prod file(s) / {staged_prod_lines} lines staged "
            f"(limits: >={file_threshold} files or >={line_threshold} lines) with no active OpenSpec change "
            "or decision/plan update (record a decision, open a change, or pass --allow-bypass for mechanical refactors)",
        )
    ]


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


def run_all_checks(root: Path, skip_custom: bool = False, allow_bypass: bool = False) -> list[CheckResult]:
    gdir = resolve_guard_dir(root)
    decisions_path = root / gdir / "DECISIONS.md"
    parity_path = root / gdir / "parity.json"

    ledger = parse_decisions_file(decisions_path) if decisions_path.exists() else DecisionLedger()
    parity_cfg: dict[str, Any] = {}
    if parity_path.exists():
        try:
            parity_cfg = json.loads(parity_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return [CheckResult("Gate 3: Parity", False, f"Invalid JSON in {gdir}/parity.json: {exc}")]

    results: list[CheckResult] = []
    results.extend(gate_authority(root, gdir, ledger, parity_cfg))
    results.extend(gate_decisions(root, gdir, ledger))
    p_res, ac_res = gate_parity_and_anticheat(root, gdir, parity_cfg)
    results.extend(p_res)
    results.extend(ac_res)
    results.extend(gate_openspec(root, parity_cfg))
    results.extend(gate_strict_bypass(root, gdir, parity_cfg, allow_bypass=allow_bypass))
    results.extend(gate_layout(root, gdir, parity_cfg))
    if not skip_custom:
        results.extend(gate_custom(root, parity_cfg))
    return results


def install_pre_commit_hook(root: Path, gdir: str) -> tuple[bool, str]:
    git_dir = root / ".git"
    if not git_dir.is_dir():
        return False, "No .git directory found (skipped pre-commit hook)"
    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-commit"

    snippet = (
        f"{HOOK_BEGIN}\n"
        f'if [ -f "{gdir}/guard.py" ]; then\n'
        f'  python3 "{gdir}/guard.py" check || exit 1\n'
        "fi\n"
        f"{HOOK_END}\n"
    )

    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8")
        if HOOK_BEGIN in existing:
            return True, "pre-commit hook already installed"
        updated = existing.rstrip("\n") + "\n\n" + snippet
        hook_path.write_text(updated, encoding="utf-8")
    else:
        hook_path.write_text("#!/usr/bin/env sh\nset -e\n\n" + snippet, encoding="utf-8")

    mode = hook_path.stat().st_mode
    hook_path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return True, f"Installed auto-brake Git hook at {hook_path.relative_to(root)}"


def _auto_guard_agents_block(gdir: str) -> str:
    return (
        f"{AGENTS_BEGIN}\n"
        "## rotguard — Active Command Board, Work-Packet Cadence & 0-Token Guard\n\n"
        f"1. **Read First**: Before editing code or docs, read `{gdir}/TRUTH-INDEX.md` (~1.5KB) and `docs/TASKS.md`.\n"
        f"2. **Single Living Standard**: Never follow docs marked `superseded`; trust only `{gdir}/AUTHORITY.md`.\n"
        "3. **Work-Packet Cadence (No Naked Guerrilla Edits)**: For any non-trivial feature or refactor, automatically open a "
        f"lightweight work packet via `python3 {gdir}/guard.py work-new <slug> --title \"...\"`, check off `- [x]` items as you verify them, "
        f"record real test/UI evidence under `## Evidence`, then archive via `python3 {gdir}/guard.py work-archive <slug>` and log a 1-row "
        "battle summary in `docs/TASKS.md`.\n"
        "4. **Keep Directory Order**: NEVER dump loose `.md`, scripts, or screenshots in the repo root. "
        "Keep `docs/TASKS.md` as the single visible command board; file other docs strictly under `docs/{product,design,plans,evidence,archive}/`.\n"
        "5. **Auto-Maintain on User Direction Change**: When the human changes scope, overturns an old plan, or kills a feature, "
        f"update `{gdir}/DECISIONS.md`, stamp replaced docs dead via `python3 {gdir}/guard.py mark-superseded`, and rebuild `{gdir}/TRUTH-INDEX.md`.\n"
        "6. **Red Line (Never Legalize Drift)**: NEVER silently rewrite decisions or `parity.json` to match buggy/drifted code. "
        "NEVER decide `Pending Decisions` on behalf of the human — stop and ask.\n"
        f"7. **0-Token Gate Before Commit**: Run `python3 {gdir}/guard.py check` before finishing (enforced by Git `pre-commit`). "
        f"Run `python3 {gdir}/guard.py status` anytime to show the human the Project Command Board.\n"
        f"{AGENTS_END}\n"
    )


def inject_agents_rules(root: Path, gdir: str) -> list[str]:
    updated_files: list[str] = []
    block = _auto_guard_agents_block(gdir)
    agents_path = root / "AGENTS.md"
    if not agents_path.exists():
        agents_path.write_text("# Agent Guide\n\n" + block, encoding="utf-8")
        updated_files.append("AGENTS.md")
    else:
        existing = agents_path.read_text(encoding="utf-8")
        if AGENTS_BEGIN not in existing:
            agents_path.write_text(existing.rstrip("\n") + "\n\n" + block, encoding="utf-8")
            updated_files.append("AGENTS.md (appended)")

    claude_path = root / "CLAUDE.md"
    if claude_path.exists():
        c_text = claude_path.read_text(encoding="utf-8")
        if AGENTS_BEGIN not in c_text and "TRUTH-INDEX.md" not in c_text:
            claude_path.write_text(c_text.rstrip("\n") + "\n\n" + block, encoding="utf-8")
            updated_files.append("CLAUDE.md (appended)")
    return updated_files


def detect_test_gate(root: Path) -> dict[str, str] | None:
    """Auto-detect common project test runners so users don't forget to enforce tests."""
    if (root / "Package.swift").exists():
        return {"name": "swift-test", "command": "swift test"}
    if (root / "ios/Package.swift").exists():
        return {"name": "swift-test", "command": "cd ios && swift test"}
    if (root / "Cargo.toml").exists():
        return {"name": "cargo-test", "command": "cargo test"}
    if (root / "go.mod").exists():
        return {"name": "go-test", "command": "go test ./..."}
    pkg = root / "package.json"
    if pkg.exists():
        try:
            scripts = json.loads(pkg.read_text(encoding="utf-8")).get("scripts", {})
            test_cmd = str(scripts.get("test", ""))
            if test_cmd and "no test specified" not in test_cmd.lower():
                return {"name": "npm-test", "command": "npm test"}
        except json.JSONDecodeError:
            pass
    if (root / "tests").is_dir() and any((root / "tests").glob("test_*.py")):
        return {"name": "python-tests", "command": "python3 -m unittest discover -s tests"}
    return None


def is_guard_untracked(root: Path, gdir: str) -> bool:
    """Return True if inside a Git repo with commits, yet <gdir>/DECISIONS.md is untracked."""
    if not (root / ".git").is_dir():
        return False
    head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=root, capture_output=True, text=True)
    if head.returncode != 0:
        return False
    tracked = subprocess.run(
        ["git", "ls-files", f"{gdir}/DECISIONS.md"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return tracked.returncode == 0 and not tracked.stdout.strip()


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = DEFAULT_GUARD_DIR
    guard_path = root / gdir
    guard_path.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    mode = "strict" if getattr(args, "strict", False) else "guided"

    created: list[str] = []

    def write_if_missing(rel: str, content: str) -> None:
        target = root / rel
        if target.exists() and not args.force:
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        created.append(rel)

    # Copy self into hidden .rotguard/guard.py so the target repo is 100% self-contained
    self_script = Path(__file__).resolve()
    dest_script = guard_path / "guard.py"
    if self_script != dest_script.resolve() and (not dest_script.exists() or args.force):
        shutil.copy2(self_script, dest_script)
        dest_script.chmod(dest_script.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        created.append(f"{gdir}/guard.py")

    # Scaffold clean categorized docs/ home + visible docs/TASKS.md command board
    fresh_docs = not (root / "docs").exists()
    extra_auth_rows = ""
    if fresh_docs:
        write_if_missing(
            "docs/TASKS.md",
            "<!-- rotguard:authority=Task Board -->\n\n"
            "# Project Command Board (作战总盘)\n\n"
            "## 1. 当前这一仗（Active Work Packet）\n\n"
            "- 当前无进行中工单 — 从下方「下一步排期」挑选一仗，运行 `work-new` 立单开工。\n\n"
            "## 2. 下一步排期（Next Up）\n\n"
            "| ID | 要解决什么 | 验收标准（做到什么算完） |\n"
            "| --- | --- | --- |\n"
            "| N-01 | 锁定核心业务底线与首个功能闭环 | 代码实现 + 自动化测试通过 + `guard.py check` 全绿 |\n\n"
            "## 3. 已交付家底（Shipped Capabilities — 无真实证据不入账）\n\n"
            "| 模块 / 能力 | 状态 | 代码与测试/巡检证据 |\n"
            "| --- | --- | --- |\n"
            f"| rotguard 秩序底座 | 已上线 | `.rotguard/guard.py` + `docs/TASKS.md` + `pre-commit` 自动刹车 ({today}) |\n\n"
            "## 4. 近期战报（Recent Archive Log）\n\n"
            f"- **{today}**：初始化 `rotguard` 明面总盘、五区文档结构与 0-Token 自动刹车。\n",
        )
        write_if_missing(
            "docs/product/PRODUCT.md",
            "<!-- rotguard:authority=Product Scope -->\n\n"
            "# Product Definition\n\n"
            "- **Who it is for**: _(fill in target users)_\n"
            "- **Core problem solved**: _(fill in 1–2 plain sentences)_\n"
            "- **Out of scope**: _(record explicit exclusions here and in DECISIONS.md Rejected table)_\n",
        )
        for sub in ("design", "evidence", "archive"):
            (root / "docs" / sub).mkdir(parents=True, exist_ok=True)
        (root / "docs" / "plans" / "active").mkdir(parents=True, exist_ok=True)
        extra_auth_rows = (
            "| Task Board | `docs/TASKS.md` | active | — | Visible command board: current battle, next up & shipped evidence |\n"
            "| Product Scope | `docs/product/PRODUCT.md` | active | — | Target user, core goal & boundaries |\n"
        )

    write_if_missing(
        f"{gdir}/AUTHORITY.md",
        "# Authority Routing Table\n\n"
        "| Category | Authority Path | Status | Superseded By | Notes |\n"
        "| --- | --- | --- | --- | --- |\n"
        f"{extra_auth_rows}"
        f"| Decision Ledger | `{gdir}/DECISIONS.md` | active | — | Living decision timeline & bans |\n"
        f"| Parity Contract | `{gdir}/parity.json` | active | — | 0-token code invariants & layout rules |\n",
    )
    write_if_missing(
        f"{gdir}/DECISIONS.md",
        "# Decision Ledger\n\n"
        "## Active & Superseded Decisions\n\n"
        "| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
        f"| D-001 | {today} | active | — | — | Enable rotguard standard, layout hygiene, and 0-token repo guard ({mode} mode) | Keep AI sessions aligned and repo organized as the project evolves |\n\n"
        "## Rejected Options (Do Not Reintroduce)\n\n"
        "| ID | Date | Rejected Option | Why Rejected | Related |\n"
        "| --- | --- | --- | --- | --- |\n\n"
        "## Pending Decisions (Human Only)\n\n"
        "| ID | Topic | Options | Blocking |\n"
        "| --- | --- | --- | --- |\n",
    )
    write_if_missing(
        f"{gdir}/parity.json",
        json.dumps(
            {
                "version": SCHEMA_VERSION,
                "mode": mode,
                "scan_dirs": ["docs", gdir],
                "source_globs": ["src/**/*", "app/**/*", "lib/**/*"],
                "exclude_globs": ["**/tests/**", "**/*.test.*", "**/*.spec.*"],
                "layout": {
                    "enabled": True,
                    "root_allowed_files": list(DEFAULT_ROOT_ALLOWED_FILES),
                    "root_allowed_dirs": list(DEFAULT_ROOT_ALLOWED_DIRS),
                    "docs_allowed_subdirs": list(DEFAULT_DOCS_SUBDIRS),
                    "forbid_root_docs_in_docs": fresh_docs,
                    "forbidden_patterns": list(DEFAULT_FORBIDDEN_PATTERNS),
                },
                "rules": [],
                "active_docs_forbid": [],
                "custom_gates": [],
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
    )

    index_content = generate_truth_index(root, gdir)
    (guard_path / "TRUTH-INDEX.md").write_text(index_content, encoding="utf-8")
    created.append(f"{gdir}/TRUTH-INDEX.md")

    created.extend(inject_agents_rules(root, gdir))

    hook_msg = ""
    if not args.no_hook:
        _, hook_msg = install_pre_commit_hook(root, gdir)

    detected_test = detect_test_gate(root)
    print(f"[OK] rotguard guard & standard initialized in {root} (mode={mode})")
    for rel in created:
        print(f"  + {rel}")
    if hook_msg:
        print(f"  * {hook_msg}")
    if detected_test:
        print(
            f"  ! Detected test runner `{detected_test['command']}` — add it to {gdir}/parity.json `custom_gates` "
            "to enforce tests on every commit."
        )
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    auth_path = root / gdir / "AUTHORITY.md"
    dec_path = root / gdir / "DECISIONS.md"
    parity_path = root / gdir / "parity.json"

    authorities = parse_authority_file(auth_path) if auth_path.exists() else []
    ledger = parse_decisions_file(dec_path) if dec_path.exists() else DecisionLedger()
    parity_cfg: dict[str, Any] = {}
    if parity_path.exists():
        parity_cfg = json.loads(parity_path.read_text(encoding="utf-8"))

    mode = str(parity_cfg.get("mode", "guided"))
    results = run_all_checks(root, skip_custom=args.skip_custom_gates, allow_bypass=True)
    passed_cnt = sum(1 for r in results if r.passed)
    failed = [r for r in results if not r.passed]

    active_auth = [a for a in authorities if a.status == "active"]
    active_dec = sorted(
        [d for d in ledger.decisions if d.status == "active"],
        key=lambda d: (d.date, d.id),
        reverse=True,
    )
    sup_dec_cnt = sum(1 for d in ledger.decisions if d.status == "superseded")
    os_specs = discover_openspec_specs(root)
    os_wip, os_unarchived = discover_openspec_changes(root)
    active_packets, archived_packets = discover_work_packets(root)
    has_tasks_board, next_up_items, shipped_cnt = parse_tasks_board(root)
    rules = parity_cfg.get("rules", []) if isinstance(parity_cfg, dict) else []
    forbid_doc_rules = parity_cfg.get("active_docs_forbid", []) if isinstance(parity_cfg, dict) else []
    custom_gates = parity_cfg.get("custom_gates", []) if isinstance(parity_cfg, dict) else []
    anticheat_cnt = sum(1 for r in rules if r.get("require_reference"))
    layout_ok = all(r.passed for r in results if r.gate == "Gate 6: Layout")
    untracked_guard = is_guard_untracked(root, gdir)
    detected_test = detect_test_gate(root) if not custom_gates else None
    warnings: list[str] = []
    if untracked_guard:
        warnings.append(f"{gdir}/ is NOT committed to Git yet (commit {gdir}/ & AGENTS.md so the guard persists)")
    if not custom_gates:
        hint = f" (detected: `{detected_test['command']}`)" if detected_test else ""
        warnings.append(f"No automated test/custom gate configured in {gdir}/parity.json{hint}")

    if args.json:
        payload = {
            "root": str(root),
            "guard_dir": gdir,
            "mode": mode,
            "healthy": len(failed) == 0,
            "gates_passed": passed_cnt,
            "gates_total": len(results),
            "tasks_board": has_tasks_board,
            "shipped_capabilities": shipped_cnt,
            "next_up": next_up_items,
            "active_work_packets": [
                {"slug": p.slug, "path": p.rel_path, "title": p.title, "checked": p.checked, "unchecked": p.unchecked}
                for p in active_packets
            ],
            "archived_work_packets": archived_packets,
            "active_authorities": len(active_auth),
            "decisions": {"active": len(active_dec), "superseded": sup_dec_cnt, "rejected": len(ledger.rejected)},
            "openspec": {"specs": len(os_specs), "in_progress": os_wip, "unarchived_done": os_unarchived},
            "parity_rules": len(rules),
            "anticheat_rules": anticheat_cnt,
            "doc_forbid_rules": len(forbid_doc_rules),
            "custom_gates": [cg.get("name", "custom") for cg in custom_gates],
            "guard_committed": not untracked_guard,
            "layout_clean": layout_ok,
            "warnings": warnings,
            "pending": [
                {"id": p.id, "topic": p.topic, "options": p.options, "blocking": p.blocking}
                for p in ledger.pending
            ],
            "failed_gates": [{"gate": r.gate, "message": r.message} for r in failed],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0 if not failed else 1

    health_str = (
        f"ALL GATES PASSED ({passed_cnt}/{len(results)} green · 0 token)"
        if not failed and not warnings
        else (
            f"GATES GREEN WITH {len(warnings)} WARNING(S) ({passed_cnt}/{len(results)} passed)"
            if not failed
            else f"ATTENTION NEEDED ({len(failed)} issue(s) across {len(results)} checks)"
        )
    )
    gate_names = ", ".join(cg.get("name", "custom") for cg in custom_gates)
    print("=" * 66)
    print("  rotguard PROJECT COMMAND BOARD")
    print("=" * 66)
    print(f"  Repo             : {root.name}  ({gdir}/ · mode={mode})")
    print(f"  Health           : {health_str}")
    print("-" * 66)
    if active_packets:
        print(f"  CURRENT BATTLE ({len(active_packets)} Active Work Packet(s)):")
        for p in active_packets:
            tot = p.checked + p.unchecked
            print(f"    * [{p.slug}] {p.title} ({p.checked}/{tot} tasks [x]) -> `{p.rel_path}`")
    else:
        print("  CURRENT BATTLE   : Idle (0 active work packets — pick next battle below)")
    if has_tasks_board:
        print(f"  SHIPPED BASE     : {shipped_cnt} verified module(s) in docs/TASKS.md · {archived_packets} archived packet(s)")
        if next_up_items:
            print("  NEXT UP (from docs/TASKS.md):")
            for idx_item, item in enumerate(next_up_items[:3], start=1):
                print(f"    {idx_item}. {item}")
    else:
        print(f"  TASK BOARD       : None (`docs/TASKS.md` not created yet · {archived_packets} archived packet(s))")
    print("-" * 66)
    print(f"  Living Standards : {len(active_auth)} active authorities ({len(forbid_doc_rules)} legacy-term bans)")
    print(f"  Decision Ledger  : {len(active_dec)} active · {sup_dec_cnt} superseded · {len(ledger.rejected)} banned")
    if os_specs or os_wip or os_unarchived:
        print(f"  OpenSpec         : {len(os_specs)} specs · {len(os_wip)} in-progress · {len(os_unarchived)} unarchived-done")
    print(f"  Code Invariants  : {len(rules)} locked rules ({anticheat_cnt} anti-cheat protected)")
    print(f"  Test Gates       : {f'{len(custom_gates)} active ({gate_names})' if custom_gates else 'NONE configured ⚠️'}")
    print(f"  Repo Hygiene     : {'Clean (root & docs/ organized)' if layout_ok else 'Violations found (see below)'}")
    print("-" * 66)
    if warnings:
        print("  WARNINGS (Fix to avoid false-green confidence):")
        for w in warnings:
            print(f"    [WARN] {w}")
        print("-" * 64)
    if ledger.pending:
        print(f"  HUMAN ACTION NEEDED ({len(ledger.pending)} Pending Decision(s)):")
        for p in ledger.pending:
            print(f"    [{p.id}] {p.topic}")
            print(f"           Options: {p.options}")
    else:
        print("  HUMAN ACTION NEEDED : None (0 pending decisions)")

    if active_dec:
        print("-" * 64)
        print("  LATEST ACTIVE DECISIONS:")
        for d in active_dec[:3]:
            print(f"    [{d.id}] ({d.date}) {d.decision}")

    if failed:
        print("-" * 66)
        print("  BLOCKING ISSUES:")
        for r in failed:
            print(f"    [FAIL] {r.gate}: {r.message}")
    print("=" * 66)
    return 0 if not failed else 1


def cmd_install_hook(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    ok, msg = install_pre_commit_hook(root, gdir)
    print(f"[{'OK' if ok else 'WARN'}] {msg}")
    return 0 if ok else 1


def cmd_index(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    content = generate_truth_index(root, gdir)
    index_path = root / gdir / "TRUTH-INDEX.md"
    if args.check_only:
        if not index_path.exists() or index_path.read_text(encoding="utf-8") != content:
            print(f"[FAIL] {gdir}/TRUTH-INDEX.md is out of date. Run `guard.py index`.")
            return 1
        print(f"[PASS] {gdir}/TRUTH-INDEX.md is up to date.")
        return 0
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(content, encoding="utf-8")
    print(f"[OK] Generated {index_path.relative_to(root)} ({len(content.encode('utf-8'))} bytes)")
    return 0


def cmd_work_new(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    today = dt.date.today().isoformat()
    raw_slug = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff_-]+", "-", args.slug.strip()).strip("-").lower()
    if not raw_slug:
        print("[FAIL] Invalid empty work packet slug")
        return 1
    stem = raw_slug if re.match(r"^\d{4}-\d{2}-\d{2}-", raw_slug) else f"{today}-{raw_slug}"
    active_dir = root / "docs" / "plans" / "active"
    active_dir.mkdir(parents=True, exist_ok=True)
    pkt_path = active_dir / f"{stem}.md"
    if pkt_path.exists():
        print(f"[FAIL] Work packet already exists: {pkt_path.relative_to(root)}")
        return 1

    title = args.title.strip() if args.title else raw_slug
    content = (
        f"# Work Packet: {title}\n"
        f"<!-- rotguard:work=active created={today} -->\n\n"
        f"- **Goal**: {title}\n"
        "- **Scope / Files**: _(list target files)_\n"
        "- **Related Decision**: _(D-xxx or none)_\n\n"
        "## Tasks\n"
        "- [ ] Implement core change\n"
        "- [ ] Run automated tests & visual/runtime verification\n\n"
        "## Evidence (Required Before Archive)\n"
        f"- Verification output: {WORK_EVIDENCE_PLACEHOLDER}\n"
    )
    pkt_path.write_text(content, encoding="utf-8")
    # Refresh TRUTH-INDEX.md automatically so the active battle appears immediately
    if (root / gdir / "AUTHORITY.md").exists():
        (root / gdir / "TRUTH-INDEX.md").write_text(generate_truth_index(root, gdir), encoding="utf-8")
    print(f"[OK] Opened work packet `{pkt_path.relative_to(root)}` (TRUTH-INDEX.md refreshed)")
    return 0


def cmd_work_archive(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    active_dir = root / "docs" / "plans" / "active"
    candidate = root / args.packet
    if not candidate.is_file():
        name = args.packet if args.packet.endswith(".md") else f"{args.packet}.md"
        candidate = active_dir / name
        if not candidate.is_file() and active_dir.is_dir():
            matches = list(active_dir.glob(f"*{args.packet}*.md"))
            if len(matches) == 1:
                candidate = matches[0]
    if not candidate.is_file():
        print(f"[FAIL] Active work packet not found: {args.packet}")
        return 1

    text = candidate.read_text(encoding="utf-8")
    checked = len(re.findall(r"^\s*-\s*\[[xX]\]", text, re.MULTILINE))
    unchecked = len(re.findall(r"^\s*-\s*\[\s\]", text, re.MULTILINE))
    if unchecked > 0:
        print(f"[FAIL] Cannot archive `{candidate.name}`: {unchecked} task(s) still unchecked `- [ ]`")
        return 1
    if checked == 0:
        print(f"[FAIL] Cannot archive `{candidate.name}`: 0 completed `- [x]` tasks found")
        return 1

    ev_match = re.search(r"^##\s+Evidence.*?\n(.*)$", text, flags=re.MULTILINE | re.DOTALL)
    ev_body = ev_match.group(1).strip() if ev_match else ""
    if not ev_body or WORK_EVIDENCE_PLACEHOLDER in ev_body:
        print(
            f"[FAIL] Cannot archive `{candidate.name}` without real verification evidence under `## Evidence` "
            "(replace placeholder with actual test/check results)"
        )
        return 1

    today = dt.date.today().isoformat()
    updated = re.sub(
        r"<!--\s*rotguard:work=active[^>]*-->",
        f"<!-- rotguard:work=archived date={today} -->",
        text,
        count=1,
    )
    if "rotguard:work=archived" not in updated:
        updated = f"<!-- rotguard:work=archived date={today} -->\n" + updated

    archive_dir = root / "docs" / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    dest = archive_dir / candidate.name
    dest.write_text(updated, encoding="utf-8")
    candidate.unlink()

    if (root / gdir / "AUTHORITY.md").exists():
        (root / gdir / "TRUTH-INDEX.md").write_text(generate_truth_index(root, gdir), encoding="utf-8")
    print(
        f"[OK] Archived `{dest.relative_to(root)}` ({checked}/{checked} tasks verified). "
        "Remember to log a 1-row summary in `docs/TASKS.md`!"
    )
    return 0


def cmd_mark_superseded(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    gdir = resolve_guard_dir(root)
    target = (root / args.file).resolve()
    if not target.exists():
        print(f"[FAIL] File not found: {target}")
        return 1
    text = target.read_text(encoding="utf-8")
    marker = f"<!-- rotguard:status=superseded by={args.by} -->"
    if marker not in "\n".join(text.splitlines()[:20]):
        banner = (
            f"{marker}\n"
            f"> **[DEPRECATED]** This document has been superseded by `{args.by}`. "
            f"Do not use it as implementation authority; consult `{gdir}/TRUTH-INDEX.md`.\n\n"
        )
        target.write_text(banner + text, encoding="utf-8")
        print(f"[OK] Stamped superseded marker ({args.by}) onto {args.file}")
    else:
        print(f"[OK] Already marked superseded by {args.by}: {args.file}")

    if getattr(args, "archive", False):
        archive_dir = root / "docs" / "archive"
        archive_dir.mkdir(parents=True, exist_ok=True)
        dest = archive_dir / target.name
        if dest.resolve() != target.resolve():
            shutil.move(str(target), str(dest))
            rel_dest = dest.relative_to(root).as_posix()
            print(f"[OK] Archived superseded doc to `{rel_dest}` (update {gdir}/AUTHORITY.md path accordingly)")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    results = run_all_checks(
        root,
        skip_custom=args.skip_custom_gates,
        allow_bypass=getattr(args, "allow_bypass", False),
    )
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


def _write_clean_fixture(base: Path, gdir: str = DEFAULT_GUARD_DIR) -> None:
    (base / "docs").mkdir(parents=True, exist_ok=True)
    (base / "src").mkdir(parents=True, exist_ok=True)
    (base / gdir).mkdir(parents=True, exist_ok=True)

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
    (base / gdir / "AUTHORITY.md").write_text(
        "# Authority\n\n"
        "| Category | Authority Path | Status | Superseded By | Notes |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Core Spec | `docs/spec-v2.md` | active | — | Current spec |\n"
        "| Core Spec | `docs/spec-v1.md` | superseded | D-002 | Old spec |\n",
        encoding="utf-8",
    )
    (base / gdir / "DECISIONS.md").write_text(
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
    (base / gdir / "parity.json").write_text(
        json.dumps(
            {
                "version": SCHEMA_VERSION,
                "scan_dirs": ["docs", gdir],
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
    (base / gdir / "TRUTH-INDEX.md").write_text(generate_truth_index(base, gdir), encoding="utf-8")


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

        c1 = root / "clean"
        _write_clean_fixture(c1)
        check_expect("1/13 clean valid repository passes all gates", c1, True)

        c2 = root / "dual_auth"
        _write_clean_fixture(c2)
        (c2 / DEFAULT_GUARD_DIR / "AUTHORITY.md").write_text(
            "# Authority\n\n"
            "| Category | Authority Path | Status | Superseded By | Notes |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Core Spec | `docs/spec-v2.md` | active | — | Current |\n"
            "| Core Spec | `docs/spec-v1.md` | active | — | Conflict! |\n",
            encoding="utf-8",
        )
        (c2 / DEFAULT_GUARD_DIR / "TRUTH-INDEX.md").write_text(generate_truth_index(c2), encoding="utf-8")
        check_expect("2/13 dual active authority fails Gate 1", c2, False)

        c3 = root / "unmarked_stale"
        _write_clean_fixture(c3)
        (c3 / "docs/spec-v1.md").write_text("# Old Spec without marker\n", encoding="utf-8")
        check_expect("3/13 superseded doc missing in-place marker fails Gate 1", c3, False)

        c4 = root / "broken_chain"
        _write_clean_fixture(c4)
        dec_path = c4 / DEFAULT_GUARD_DIR / "DECISIONS.md"
        dec_path.write_text(
            dec_path.read_text(encoding="utf-8").replace("| superseded | — | D-002 |", "| active | — | — |"),
            encoding="utf-8",
        )
        (c4 / DEFAULT_GUARD_DIR / "TRUTH-INDEX.md").write_text(generate_truth_index(c4), encoding="utf-8")
        check_expect("4/13 broken supersedes back-link fails Gate 2", c4, False)

        c5 = root / "stale_index"
        _write_clean_fixture(c5)
        dec5 = c5 / DEFAULT_GUARD_DIR / "DECISIONS.md"
        dec5.write_text(dec5.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        check_expect("5/13 stale TRUTH-INDEX.md fingerprint fails Gate 2", c5, False)

        c6 = root / "parity_drift"
        _write_clean_fixture(c6)
        (c6 / "src/config.ts").write_text("export const DAILY_LIMIT = 12;\n", encoding="utf-8")
        check_expect("6/13 spec-code constant drift fails Gate 3", c6, False)

        c7 = root / "anticheat"
        _write_clean_fixture(c7)
        (c7 / "src/scheduler.ts").write_text("export function cap(n: number) { return Math.min(n, 99); }\n", encoding="utf-8")
        check_expect("7/13 zero-reference dummy constant fails Gate 4 (Anti-Cheat)", c7, False)

        c8 = root / "loose_root"
        _write_clean_fixture(c8)
        (c8 / "random-notes.md").write_text("# Stray doc in root\n", encoding="utf-8")
        check_expect("8/13 loose markdown file in repo root fails Gate 6 (Layout)", c8, False)

        c9 = root / "bad_docs_subdir"
        _write_clean_fixture(c9)
        (c9 / "docs/misc-junk").mkdir(parents=True, exist_ok=True)
        check_expect("9/13 unapproved docs/ subdirectory fails Gate 6 (Layout)", c9, False)

        c10 = root / "doc_contradiction"
        _write_clean_fixture(c10)
        cfg10 = json.loads((c10 / DEFAULT_GUARD_DIR / "parity.json").read_text(encoding="utf-8"))
        cfg10["active_docs_forbid"] = [{"id": "DOC-001", "term": "Limit is 6", "reason": "test legacy ban"}]
        (c10 / DEFAULT_GUARD_DIR / "parity.json").write_text(json.dumps(cfg10, indent=2), encoding="utf-8")
        (c10 / DEFAULT_GUARD_DIR / "TRUTH-INDEX.md").write_text(generate_truth_index(c10), encoding="utf-8")
        check_expect("10/13 banned legacy term in active doc fails Gate 1", c10, False)

        c11 = root / "empty_openspec"
        _write_clean_fixture(c11)
        (c11 / "openspec/specs").mkdir(parents=True, exist_ok=True)
        (c11 / "openspec/changes").mkdir(parents=True, exist_ok=True)
        check_expect("11/13 empty openspec/ shell fails Gate 5", c11, False)

        c12 = root / "zombie_plan"
        _write_clean_fixture(c12)
        (c12 / "docs/plans").mkdir(parents=True, exist_ok=True)
        (c12 / "docs/plans/old-2.0.md").write_text("\n".join(f"- [ ] Task {i}" for i in range(25)) + "\n", encoding="utf-8")
        check_expect("12/13 zombie unchecked active plan fails Gate 6", c12, False)

        c13 = root / "unarchived_work_packet"
        _write_clean_fixture(c13)
        (c13 / "docs/plans/active").mkdir(parents=True, exist_ok=True)
        (c13 / "docs/plans/active/2026-12-25-done.md").write_text(
            "# Work Packet: Done\n## Tasks\n- [x] Ship it\n## Evidence\n- All tests pass\n",
            encoding="utf-8",
        )
        (c13 / DEFAULT_GUARD_DIR / "TRUTH-INDEX.md").write_text(generate_truth_index(c13), encoding="utf-8")
        check_expect("13/13 completed work packet forgotten in docs/plans/active fails Gate 6", c13, False)

    all_ok = all(ok for _, ok in cases)
    print(f"\nSELFTEST SUMMARY: {sum(1 for _, ok in cases if ok)}/{len(cases)} passed")
    return 0 if all_ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rotguard",
        description="The Guard & Standard for Vibe Coding (0-token repo guard).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Set up hidden .rotguard/, layout home, AGENTS.md & Git pre-commit brake")
    p_init.add_argument("--root", default=".", help="Target repository root")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing .rotguard files")
    p_init.add_argument("--no-hook", action="store_true", help="Skip installing Git pre-commit hook")
    p_init.add_argument("--strict", action="store_true", help="Enable strict anti-bypass mode from Day 1")
    p_init.set_defaults(func=cmd_init)

    p_status = sub.add_parser("status", help="Print a one-screen Project Control Board")
    p_status.add_argument("--root", default=".", help="Target repository root")
    p_status.add_argument("--skip-custom-gates", action="store_true", help="Skip custom_gates")
    p_status.add_argument("--json", action="store_true", help="Output structured JSON")
    p_status.set_defaults(func=cmd_status)

    p_hook = sub.add_parser("install-hook", help="Safely install or chain Git pre-commit auto-brake")
    p_hook.add_argument("--root", default=".", help="Target repository root")
    p_hook.set_defaults(func=cmd_install_hook)

    p_idx = sub.add_parser("index", help="Generate .rotguard/TRUTH-INDEX.md")
    p_idx.add_argument("--root", default=".", help="Target repository root")
    p_idx.add_argument("--check-only", action="store_true", help="Verify index freshness without writing")
    p_idx.set_defaults(func=cmd_index)

    p_chk = sub.add_parser("check", help="Run all 0-token guard gates")
    p_chk.add_argument("--root", default=".", help="Target repository root")
    p_chk.add_argument("--skip-custom-gates", action="store_true", help="Skip custom_gates in parity.json")
    p_chk.add_argument("--allow-bypass", action="store_true", help="Temporarily bypass strict multi-file check")
    p_chk.add_argument("--json", action="store_true", help="Output structured JSON")
    p_chk.set_defaults(func=cmd_check)

    p_wnew = sub.add_parser("work-new", help="Open a lightweight active Work Packet in docs/plans/active/")
    p_wnew.add_argument("slug", help="Short kebab-case slug (e.g. fix-ocr-toolbar)")
    p_wnew.add_argument("--title", default="", help="One-line plain goal of this battle")
    p_wnew.add_argument("--root", default=".", help="Target repository root")
    p_wnew.set_defaults(func=cmd_work_new)

    p_warch = sub.add_parser("work-archive", help="Verify [x] + Evidence and archive Work Packet to docs/archive/")
    p_warch.add_argument("packet", help="Slug or path of active work packet")
    p_warch.add_argument("--root", default=".", help="Target repository root")
    p_warch.set_defaults(func=cmd_work_archive)

    p_mark = sub.add_parser("mark-superseded", help="Stamp in-place deprecation header on an old doc")
    p_mark.add_argument("--root", default=".", help="Target repository root")
    p_mark.add_argument("--file", required=True, help="Relative path to old markdown doc")
    p_mark.add_argument("--by", required=True, help="Superseding decision ID (e.g. D-012)")
    p_mark.add_argument("--archive", action="store_true", help="Also move the superseded doc into docs/archive/")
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
