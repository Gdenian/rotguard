from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "core"))

import rotguard  # noqa: E402


class RotguardEngineTests(unittest.TestCase):
    def test_dogfood_self_passes(self) -> None:
        results = rotguard.run_all_checks(ROOT, skip_custom=False)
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
            auth = (f1 / "governance/AUTHORITY.md").read_text(encoding="utf-8")
            auth = auth.replace("| superseded | D-002 |", "| active | — |")
            (f1 / "governance/AUTHORITY.md").write_text(auth, encoding="utf-8")
            (f1 / "governance/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(f1), encoding="utf-8")
            res1 = rotguard.run_all_checks(f1)
            self.assertTrue(any(not r.passed and "Dual-source conflict" in r.message for r in res1))

            # Fault 2: Superseded old doc missing in-place marker
            f2 = tmp_path / "fault2_unmarked_stale"
            shutil.copytree(src_example, f2)
            (f2 / "docs/rate-limit-v1.md").write_text("# Old Spec v1\nLimit 120.\n", encoding="utf-8")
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

    def test_init_and_mark_superseded_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertEqual(rotguard.main(["init", "--root", str(base)]), 0)
            self.assertEqual(rotguard.main(["check", "--root", str(base)]), 0)

            old_doc = base / "docs/legacy.md"
            old_doc.parent.mkdir(parents=True, exist_ok=True)
            old_doc.write_text("# Legacy Spec\n", encoding="utf-8")

            self.assertEqual(
                rotguard.main(["mark-superseded", "--root", str(base), "--file", "docs/legacy.md", "--by", "D-001"]),
                0,
            )
            text_once = old_doc.read_text(encoding="utf-8")
            self.assertIn("<!-- rotguard:status=superseded by=D-001 -->", text_once)

            # Idempotent second call
            self.assertEqual(
                rotguard.main(["mark-superseded", "--root", str(base), "--file", "docs/legacy.md", "--by", "D-001"]),
                0,
            )
            self.assertEqual(old_doc.read_text(encoding="utf-8"), text_once)

    def test_decision_cycle_and_time_inversion_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)

            # Time inversion: D-002 dated earlier than D-001
            dec = (base / "governance/DECISIONS.md").read_text(encoding="utf-8")
            dec = dec.replace("| D-002 | 2026-12-01 |", "| D-002 | 2026-10-01 |")
            (base / "governance/DECISIONS.md").write_text(dec, encoding="utf-8")
            (base / "governance/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
            res = rotguard.run_all_checks(base)
            self.assertTrue(any(not r.passed and "Time inversion" in r.message for r in res))

            # Cycle: D-001 <-> D-002
            (base / "governance/DECISIONS.md").write_text(
                "# Decisions\n\n"
                "## Active & Superseded Decisions\n\n"
                "| ID | Date | Status | Supersedes | Superseded By | Decision | Rationale |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| D-001 | 2026-11-01 | superseded | D-002 | D-002 | A | A |\n"
                "| D-002 | 2026-11-01 | superseded | D-001 | D-001 | B | B |\n",
                encoding="utf-8",
            )
            (base / "governance/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")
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
        idx_text = (ROOT / "examples/xiaolaoshi-extract/governance/TRUTH-INDEX.md").read_text(encoding="utf-8")
        # D-028 (active, 2026-11-04) must appear before D-016 (active, 2026-11-02)
        self.assertLess(idx_text.index("**D-028**"), idx_text.index("**D-016**"))
        # Superseded D-020 and D-027 must NOT appear as standalone effective bullets
        self.assertNotIn("- **D-020**", idx_text)
        self.assertNotIn("- **D-027**", idx_text)

    def test_custom_gate_and_skip_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rotguard._write_clean_fixture(base)
            cfg = json.loads((base / "governance/parity.json").read_text(encoding="utf-8"))
            cfg["custom_gates"] = [{"name": "always-fail", "command": "exit 2"}]
            (base / "governance/parity.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            (base / "governance/TRUTH-INDEX.md").write_text(rotguard.generate_truth_index(base), encoding="utf-8")

            self.assertEqual(rotguard.main(["check", "--root", str(base)]), 1)
            self.assertEqual(rotguard.main(["check", "--root", str(base), "--skip-custom-gates"]), 0)

    def test_selftest_subcommand(self) -> None:
        self.assertEqual(rotguard.main(["selftest"]), 0)


if __name__ == "__main__":
    unittest.main()
