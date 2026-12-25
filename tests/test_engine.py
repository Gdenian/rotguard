from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/rotguard/scripts"))

import guard as rotguard  # noqa: E402


class RotguardEngineTests(unittest.TestCase):
    def test_dogfood_self_passes(self) -> None:
        results = rotguard.run_all_checks(ROOT, skip_custom=True)
        failed = [r for r in results if not r.passed]
        self.assertEqual(failed, [], f"Dogfood check failed: {failed}")

    def test_examples_pass(self) -> None:
        for rel in ("examples/ts-web-app", "examples/xiaolaoshi-extract"):
            ex_root = ROOT / rel
            results = rotguard.run_all_checks(ex_root, skip_custom=False)
            failed = [r for r in results if not r.passed]
            self.assertEqual(failed, [], f"{rel} failed: {failed}")

    def test_ts_example_catches_all_four_rot_scenarios(self) -> None:
        src_example = ROOT / "examples/ts-web-app"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)

            # Fault 1: Dual-source active authority
            f1 = tmp_path / "fault1_dual_source"
            shutil.copytree(src_example, f1)
            auth = (f1 / ".rotguard/AUTHORITY.md").read_text(encoding="utf-8")
            auth = auth.replace("| superseded | D-002 |", "| active | — |")
            (f1 / ".rotguard/AUTHORITY.md").write_text(auth, encoding="utf-8")
            (f1 / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(f1), encoding="utf-8")
            res1 = rotguard.run_all_checks(f1)
            self.assertTrue(any(not r.passed and "Dual-source conflict" in r.message for r in res1))

            # Fault 2: Superseded old doc missing in-place marker
            f2 = tmp_path / "fault2_unmarked_stale"
            shutil.copytree(src_example, f2)
            (f2 / "docs/archive/rate-limit-v1.md").write_text("# Old Spec v1\nLimit 120.\n", encoding="utf-8")
            res2 = rotguard.run_all_checks(f2)
            self.assertTrue(any(not r.passed and "Stale doc trap" in r.message for r in res2))

            # Fault 3: Constant drift in TypeScript code
            f3 = tmp_path / "fault3_parity_drift"
            shutil.copytree(src_example, f3)
            limits = (f3 / "src/limits.ts").read_text(encoding="utf-8").replace("= 60;", "= 120;")
            (f3 / "src/limits.ts").write_text(limits, encoding="utf-8")
            res3 = rotguard.run_all_checks(f3)
            self.assertTrue(any(not r.passed and "TS-001 drift" in r.message for r in res3))

            # Fault 4: Anti-cheat — dummy constant never referenced in prod code (only in a comment!)
            f4 = tmp_path / "fault4_anticheat"
            shutil.copytree(src_example, f4)
            (f4 / "src/middleware.ts").write_text(
                "import { PLAN_TIERS, PlanTier } from './limits';\n"
                "// RATE_LIMIT_PER_MIN mentioned only in comment should NOT fool anti-cheat\n"
                "export function isAllowed(n: number, tier: PlanTier) { return PLAN_TIERS.includes(tier) && n <= 999; }\n",
                encoding="utf-8",
            )
            res4 = rotguard.run_all_checks(f4)
            self.assertTrue(any(not r.passed and "ANTI-CHEAT FAIL" in r.message for r in res4))

    def test_init_installs_hidden_guard_agents_and_precommit_auto_brake(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=base, check=True, capture_output=True)
            (base / "CLAUDE.md").write_text("# Existing Claude Guide\n", encoding="utf-8")

            # Existing custom pre-commit hook should be preserved, not clobbered
            hook = base / ".git/hooks/pre-commit"
            hook.write_text("#!/usr/bin/env sh\necho existing-hook\n", encoding="utf-8")

            self.assertEqual(rotguard.main(["init", "--root", str(base)]), 0)
            self.assertTrue((base / ".rotguard/guard.py").exists())
            self.assertTrue((base / ".rotguard/TRUTH-INDEX.md").exists())
            self.assertIn("rotguard:auto-guard:begin", (base / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn("rotguard:auto-guard:begin", (base / "CLAUDE.md").read_text(encoding="utf-8"))

            hook_text = hook.read_text(encoding="utf-8")
            self.assertIn("echo existing-hook", hook_text)
            self.assertIn("rotguard:pre-commit:begin", hook_text)

            # Hook passes on clean repo
            ok_proc = subprocess.run([str(hook)], cwd=base, capture_output=True, text=True)
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stdout + ok_proc.stderr)

            # Hook automatically blocks when DECISIONS.md changes without rebuilding TRUTH-INDEX.md
            dec = base / ".rotguard/DECISIONS.md"
            dec.write_text(dec.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            fail_proc = subprocess.run([str(hook)], cwd=base, capture_output=True, text=True)
            self.assertNotEqual(fail_proc.returncode, 0)
            self.assertIn("Stale .rotguard/TRUTH-INDEX.md", fail_proc.stdout)

    def test_legacy_governance_directory_fallback_works(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base, gdir="governance")
            self.assertEqual(rotguard.resolve_guard_dir(base), "governance")
            results = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in results), f"Legacy fallback failed: {results}")

    def test_openspec_auto_index_and_unarchived_change_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            # Disable CLI call in synthetic minimal openspec fixture so test is deterministic everywhere
            cfg = json.loads((base / ".rotguard/parity.json").read_text(encoding="utf-8"))
            cfg["openspec"] = {"validate_cli": False}
            (base / ".rotguard/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")

            # Add an OpenSpec capability — TRUTH-INDEX.md must become stale until re-indexed
            spec_file = base / "openspec/specs/billing/spec.md"
            spec_file.parent.mkdir(parents=True, exist_ok=True)
            spec_file.write_text("# Billing Rules\n", encoding="utf-8")
            res_stale = rotguard.run_all_checks(base)
            self.assertTrue(any(not r.passed and "Stale" in r.message for r in res_stale))

            # Re-index auto-discovers billing capability and passes Gate 5
            idx = rotguard.generate_truth_index(base)
            self.assertIn("openspec/specs/billing/spec.md", idx)
            (base / ".rotguard/TRUTH-INDEX.md").write_text(idx, encoding="utf-8")
            res_ok = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in res_ok), f"Expected pass: {res_ok}")
            self.assertTrue(any(r.gate == "Gate 5: OpenSpec" and r.passed for r in res_ok))

            # In-progress change (unchecked task) should NOT fail Gate 5
            wip = base / "openspec/changes/add-refunds/tasks.md"
            wip.parent.mkdir(parents=True, exist_ok=True)
            wip.write_text("- [x] Step 1\n- [ ] Step 2\n", encoding="utf-8")
            res_wip = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in res_wip), f"WIP change falsely failed: {res_wip}")

            # Completed change (all checked) that forgot to archive MUST fail Gate 5!
            wip.write_text("- [x] Step 1\n- [x] Step 2\n", encoding="utf-8")
            res_forgot = rotguard.run_all_checks(base)
            self.assertTrue(
                any(
                    r.gate == "Gate 5: OpenSpec" and not r.passed and "forgot to archive" in r.message
                    for r in res_forgot
                ),
                f"Unarchived completed change not caught: {res_forgot}",
            )

    def test_mark_superseded_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            old_doc = base / "docs/legacy.md"
            old_doc.write_text("# Legacy Spec\n", encoding="utf-8")

            self.assertEqual(
                rotguard.main(["mark-superseded", "--root", str(base), "--file", "docs/legacy.md", "--by", "D-002"]),
                0,
            )
            text_once = old_doc.read_text(encoding="utf-8")
            self.assertIn("<!-- rotguard:status=superseded by=D-002 -->", text_once)

            self.assertEqual(
                rotguard.main(["mark-superseded", "--root", str(base), "--file", "docs/legacy.md", "--by", "D-002"]),
                0,
            )
            self.assertEqual(old_doc.read_text(encoding="utf-8"), text_once)

    def test_decision_cycle_and_time_inversion_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)

            dec = (base / ".rotguard/DECISIONS.md").read_text(encoding="utf-8")
            dec = dec.replace("| D-002 | 2026-12-01 |", "| D-002 | 2026-10-01 |")
            (base / ".rotguard/DECISIONS.md").write_text(dec, encoding="utf-8")
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
            res = rotguard.run_all_checks(base)
            self.assertTrue(any(not r.passed and "Time inversion" in r.message for r in res))

            (base / ".rotguard/DECISIONS.md").write_text(
                "# Decisions\n\n"
                "## Active & Superseded Decisions\n\n"
                "| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| D-001 | 2026-11-01 | superseded | D-002 | D-002 | A | A |\n"
                "| D-002 | 2026-11-01 | superseded | D-001 | D-001 | B | B |\n",
                encoding="utf-8",
            )
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
            res_cyc = rotguard.run_all_checks(base)
            self.assertTrue(any(not r.passed and "Cycle detected" in r.message for r in res_cyc))

    def test_unauthorized_authority_claim_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            (base / "docs/rogue-spec.md").write_text(
                "<!-- rotguard:authority=Core Spec -->\n# Rogue copy claiming authority\n",
                encoding="utf-8",
            )
            res = rotguard.run_all_checks(base)
            self.assertTrue(any(not r.passed and "Unauthorized authority claim" in r.message for r in res))

    def test_truth_index_orders_newest_first_and_filters_superseded(self) -> None:
        idx_text = (ROOT / "examples/xiaolaoshi-extract/.rotguard/TRUTH-INDEX.md").read_text(encoding="utf-8")
        self.assertLess(idx_text.index("**D-028**"), idx_text.index("**D-016**"))
        self.assertNotIn("- **D-020**", idx_text)
        self.assertNotIn("- **D-027**", idx_text)
        self.assertIn("openspec/specs/daily-plan/spec.md", idx_text)

    def test_custom_gate_and_skip_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            cfg = json.loads((base / ".rotguard/parity.json").read_text(encoding="utf-8"))
            cfg["custom_gates"] = [{"name": "always-fail", "command": "exit 2"}]
            (base / ".rotguard/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")

            self.assertEqual(rotguard.main(["check", "--root", str(base)]), 1)
            self.assertEqual(rotguard.main(["check", "--root", str(base), "--skip-custom-gates"]), 0)

    def test_selftest_subcommand(self) -> None:
        self.assertEqual(rotguard.main(["selftest"]), 0)

    def test_gate6_layout_catches_loose_files_bad_dirs_and_temp_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertEqual(rotguard.main(["init", "--root", str(base), "--no-hook"]), 0)
            self.assertEqual(rotguard.main(["check", "--root", str(base)]), 0)
            self.assertTrue((base / "docs/product/PRODUCT.md").exists())
            self.assertTrue((base / "docs/TASKS.md").exists())

            # Loose markdown in repo root
            (base / "quick-plan.md").write_text("# Stray plan\n", encoding="utf-8")
            res_md = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "quick-plan.md" in r.message for r in res_md))
            (base / "quick-plan.md").unlink()

            # Unapproved root directory
            (base / "temp-work").mkdir()
            res_dir = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "temp-work" in r.message for r in res_dir))
            (base / "temp-work").rmdir()

            # Uncategorized doc directly in docs/ (forbid_root_docs_in_docs=true on fresh init)
            (base / "docs/orphan.md").write_text("# Orphan\n", encoding="utf-8")
            res_doc = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "docs/orphan.md" in r.message for r in res_doc))
            (base / "docs/orphan.md").unlink()

            # Forbidden stray temp file
            (base / "docs/plans/draft.tmp").write_text("tmp", encoding="utf-8")
            res_tmp = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "draft.tmp" in r.message for r in res_tmp))
            (base / "docs/plans/draft.tmp").unlink()

            self.assertEqual(rotguard.main(["check", "--root", str(base)]), 0)

    def test_mark_superseded_archive_moves_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            old_doc = base / "docs/design/old-ui.md"
            old_doc.parent.mkdir(parents=True, exist_ok=True)
            old_doc.write_text("# Old UI\n", encoding="utf-8")

            rc = rotguard.main(
                ["mark-superseded", "--root", str(base), "--file", "docs/design/old-ui.md", "--by", "D-002", "--archive"]
            )
            self.assertEqual(rc, 0)
            self.assertFalse(old_doc.exists())
            archived = base / "docs/archive/old-ui.md"
            self.assertTrue(archived.exists())
            self.assertIn("<!-- rotguard:status=superseded by=D-002 -->", archived.read_text(encoding="utf-8"))

    def test_strict_mode_blocks_multi_file_bypass_and_allows_spec_backed_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=base, check=True, capture_output=True)
            self.assertEqual(rotguard.main(["init", "--root", str(base), "--strict", "--no-hook"]), 0)

            # Stage 3 production files with NO decision/plan/OpenSpec update -> MUST FAIL
            (base / "src").mkdir(exist_ok=True)
            for idx in range(3):
                f = base / f"src/mod_{idx}.ts"
                f.write_text(f"export const v{idx} = {idx};\n", encoding="utf-8")
            subprocess.run(["git", "add", "src/"], cwd=base, check=True, capture_output=True)

            res_block = rotguard.run_all_checks(base)
            self.assertTrue(
                any(r.gate == "Gate 5: Strict Mode" and not r.passed and "STRICT BYPASS BLOCKED" in r.message for r in res_block),
                f"Expected strict bypass block, got: {res_block}",
            )

            # Explicit --allow-bypass passes for mechanical refactors
            res_bypass = rotguard.run_all_checks(base, allow_bypass=True)
            self.assertTrue(all(r.passed for r in res_bypass), f"Expected allow_bypass pass, got: {res_bypass}")

            # Opening an active in-progress OpenSpec change unblocks strict mode cleanly
            wip = base / "openspec/changes/add-feature/tasks.md"
            wip.parent.mkdir(parents=True, exist_ok=True)
            wip.write_text("- [ ] Implement feature\n", encoding="utf-8")
            cfg = json.loads((base / ".rotguard/parity.json").read_text(encoding="utf-8"))
            cfg["openspec"] = {"validate_cli": False}
            (base / ".rotguard/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")

            res_backed = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in res_backed), f"Expected spec-backed pass, got: {res_backed}")

    def test_status_control_board_runs_cleanly(self) -> None:
        self.assertEqual(rotguard.main(["status", "--root", str(ROOT), "--skip-custom-gates"]), 0)
        self.assertEqual(rotguard.main(["status", "--root", str(ROOT / "examples/xiaolaoshi-extract"), "--json"]), 0)

    def test_v22_anti_false_green_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=base, check=True, capture_output=True)
            self.assertEqual(rotguard.main(["init", "--root", str(base), "--strict", "--no-hook"]), 0)

            # 1. Cross-doc forbidden legacy term caught in AGENTS.md
            (base / "AGENTS.md").write_text(
                (base / "AGENTS.md").read_text(encoding="utf-8") + "\nUse legacy color #2563EB.\n",
                encoding="utf-8",
            )
            cfg = json.loads((base / ".rotguard/parity.json").read_text(encoding="utf-8"))
            cfg["active_docs_forbid"] = [{"id": "DOC-001", "term": "#2563EB", "reason": "Killed by D-007"}]
            (base / ".rotguard/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
            res_doc = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 1: Authority" and not r.passed and "DOC-001" in r.message for r in res_doc))

            # Clean legacy term
            (base / "AGENTS.md").write_text(
                (base / "AGENTS.md").read_text(encoding="utf-8").replace("Use legacy color #2563EB.", ""),
                encoding="utf-8",
            )

            # 2. Empty openspec/ shell fails Gate 5
            (base / "openspec/specs").mkdir(parents=True, exist_ok=True)
            (base / "openspec/changes").mkdir(parents=True, exist_ok=True)
            res_empty_os = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 5: OpenSpec" and not r.passed and "Empty OpenSpec shell" in r.message for r in res_empty_os))
            shutil.rmtree(base / "openspec")

            # 3. Single-file huge rewrite (>=200 lines) triggers strict anti-bypass!
            (base / "src").mkdir(exist_ok=True)
            big_file = base / "src/BigView.swift"
            big_file.write_text("\n".join(f"let line{i} = {i}" for i in range(240)) + "\n", encoding="utf-8")
            cfg["source_globs"] = ["src/**/*"]
            (base / ".rotguard/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            (base / ".rotguard/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
            subprocess.run(["git", "add", "src/BigView.swift"], cwd=base, check=True, capture_output=True)
            res_big = rotguard.run_all_checks(base)
            self.assertTrue(
                any(r.gate == "Gate 5: Strict Mode" and not r.passed and "STRICT BYPASS BLOCKED" in r.message for r in res_big),
                f"Expected single-file line-churn block, got: {res_big}",
            )

            # 4. Zombie active plan (>=20 unchecked, 0 checked) fails Gate 6
            (base / "docs/plans/zombie.md").write_text("\n".join(f"- [ ] Item {i}" for i in range(25)) + "\n", encoding="utf-8")
            res_z = rotguard.run_all_checks(base, allow_bypass=True)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "Zombie/bloated active plan" in r.message for r in res_z))

    def test_v30_work_packet_cadence_and_command_board(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=base, check=True, capture_output=True)
            self.assertEqual(rotguard.main(["init", "--root", str(base), "--strict", "--no-hook"]), 0)

            # 1. Open a new work packet -> automatically unblocks strict mode for >200 line prod change!
            self.assertEqual(
                rotguard.main(["work-new", "ocr-wizard", "--title", "Build 3-step OCR wizard", "--root", str(base)]),
                0,
            )
            pkt_files = list((base / "docs/plans/active").glob("*ocr-wizard.md"))
            self.assertEqual(len(pkt_files), 1)
            pkt = pkt_files[0]

            (base / "src").mkdir(exist_ok=True)
            (base / "src/Wizard.swift").write_text("\n".join(f"let step{i} = {i}" for i in range(220)) + "\n", encoding="utf-8")
            subprocess.run(["git", "add", "src/Wizard.swift"], cwd=base, check=True, capture_output=True)
            res_wip = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in res_wip), f"Active work packet should authorize strict work: {res_wip}")

            # 2. Cannot archive while tasks unchecked
            self.assertNotEqual(rotguard.main(["work-archive", "ocr-wizard", "--root", str(base)]), 0)

            # 3. Check all tasks [x], but leave placeholder Evidence -> work-archive MUST refuse (anti-bluff)
            checked_no_ev = pkt.read_text(encoding="utf-8").replace("- [ ]", "- [x]")
            pkt.write_text(checked_no_ev, encoding="utf-8")
            self.assertNotEqual(rotguard.main(["work-archive", "ocr-wizard", "--root", str(base)]), 0)

            # Also Gate 6 blocks committing a 100% [x] packet left unarchived in docs/plans/active/
            res_unarch = rotguard.run_all_checks(base)
            self.assertTrue(any(r.gate == "Gate 6: Layout" and not r.passed and "forgot to archive" in r.message for r in res_unarch))

            # 4. Fill real verification evidence -> work-archive moves it to docs/archive/ and passes all gates!
            with_ev = checked_no_ev.replace(
                rotguard.WORK_EVIDENCE_PLACEHOLDER,
                "`swift test` 42/42 passed; simulator 3-step flow verified",
            )
            pkt.write_text(with_ev, encoding="utf-8")
            self.assertEqual(rotguard.main(["work-archive", "ocr-wizard", "--root", str(base)]), 0)
            self.assertFalse(pkt.exists())
            self.assertEqual(len(list((base / "docs/archive").glob("*ocr-wizard.md"))), 1)

            subprocess.run(["git", "add", "docs/"], cwd=base, check=True, capture_output=True)
            res_final = rotguard.run_all_checks(base)
            self.assertTrue(all(r.passed for r in res_final), f"Archived packet + docs staged should pass strict: {res_final}")


if __name__ == "__main__":
    unittest.main()
