import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from validator_gauntlet import run_all, run_scenario  # noqa: E402
from validator_gauntlet.mechanisms import MECHANISMS  # noqa: E402
from validator_gauntlet.report import render_html, render_json, render_markdown  # noqa: E402
from validator_gauntlet.scenarios import epoch_submissions  # noqa: E402


class TestGauntlet(unittest.TestCase):
    def test_deterministic_same_seed_same_result(self):
        a = run_scenario("gauntlet", "robust", epochs=50, seed=7)
        b = run_scenario("gauntlet", "robust", epochs=50, seed=7)
        self.assertEqual(a.to_dict(), b.to_dict())

    def test_weights_sum_to_one(self):
        subs = epoch_submissions("gauntlet", 0, 42)
        for name, fn in MECHANISMS.items():
            with self.subTest(mechanism=name):
                self.assertAlmostEqual(sum(fn(subs).values()), 1.0, places=9)

    def test_robust_beats_naive_against_copycat(self):
        naive = run_scenario("copycat", "naive", epochs=200)
        robust = run_scenario("copycat", "robust", epochs=200)
        self.assertGreater(robust.honest_share, naive.honest_share)
        self.assertGreater(robust.score, naive.score)

    def test_robust_beats_naive_against_sybil(self):
        naive = run_scenario("sybil", "naive", epochs=200)
        robust = run_scenario("sybil", "robust", epochs=200)
        self.assertGreater(robust.honest_share, naive.honest_share)

    def test_only_task_binding_passes_full_gauntlet(self):
        # The gauntlet now includes canary-strippers, so every mechanism
        # short of task binding fails it; that is the point of the ladder.
        naive = run_scenario("gauntlet", "naive", epochs=200)
        robust = run_scenario("gauntlet", "robust", epochs=200)
        canary = run_scenario("gauntlet", "canary", epochs=200)
        bound = run_scenario("gauntlet", "task_bound", epochs=200)
        self.assertGreater(robust.score, naive.score)
        self.assertLess(canary.score, 75)  # strippers defeat canary labels
        self.assertGreaterEqual(bound.score, 75)  # PASS
        self.assertGreater(bound.honest_share, 0.65)

    def test_shares_sum_to_one(self):
        r = run_scenario("gauntlet", "robust", epochs=100)
        self.assertAlmostEqual(sum(r.share_by_archetype.values()), 1.0, places=6)
        self.assertAlmostEqual(r.honest_share + r.attacker_share, 1.0, places=6)

    def test_unknown_inputs_rejected(self):
        with self.assertRaises(ValueError):
            run_scenario("nope", "robust")
        with self.assertRaises(ValueError):
            run_scenario("gauntlet", "nope")
        with self.assertRaises(ValueError):
            run_scenario("gauntlet", "robust", epochs=0)

    def test_commit_reveal_beats_robust_against_copycat(self):
        robust = run_scenario("copycat", "robust", epochs=200)
        cr = run_scenario("copycat", "commit_reveal", epochs=200)
        self.assertGreater(cr.honest_share, robust.honest_share)
        self.assertLess(cr.share_by_archetype["copycat"],
                        robust.share_by_archetype["copycat"])

    def test_commit_reveal_improves_full_gauntlet(self):
        robust = run_scenario("gauntlet", "robust", epochs=200)
        cr = run_scenario("gauntlet", "commit_reveal", epochs=200)
        self.assertGreater(cr.score, robust.score)
        self.assertGreater(cr.honest_share, robust.honest_share)

    def test_forged_commitment_earns_zero(self):
        from dataclasses import replace

        from validator_gauntlet.mechanisms import commit_reveal
        subs = epoch_submissions("copycat", 0, 42)
        forged = [replace(subs[0], commitment="0" * 64)] + subs[1:]
        weights = commit_reveal(forged)
        self.assertEqual(weights[subs[0].miner.uid], 0.0)

    def test_late_commitment_is_discounted_not_zeroed(self):
        from dataclasses import replace

        from validator_gauntlet.commit import make_commitment
        from validator_gauntlet.mechanisms import commit_reveal
        subs = epoch_submissions("copycat", 0, 42)
        honest = subs[0]
        late = replace(honest, commit_tick=99,
                       commitment=make_commitment(honest.miner.name,
                                                  honest.answer, honest.salt))
        on_time_w = commit_reveal(subs)[honest.miner.uid]
        late_w = commit_reveal([late] + subs[1:])[honest.miner.uid]
        self.assertGreater(late_w, 0.0)
        self.assertLess(late_w, on_time_w)

    def test_commit_reveal_alone_fails_insider(self):
        cr = run_scenario("insider", "commit_reveal", epochs=200)
        self.assertGreater(cr.share_by_archetype["insider"], 0.25)
        self.assertLess(cr.score, 75)  # not PASS: timing is clean, leak is not

    def test_canary_catches_insider_leak(self):
        cr = run_scenario("insider", "commit_reveal", epochs=200)
        canary = run_scenario("insider", "canary", epochs=200)
        self.assertGreater(canary.score, cr.score)
        self.assertLess(canary.share_by_archetype["insider"],
                        cr.share_by_archetype["insider"] / 3)
        self.assertGreater(canary.honest_share, 0.9)

    def test_canary_mismatch_discounted(self):
        from dataclasses import replace

        from validator_gauntlet.mechanisms import canary
        subs = epoch_submissions("insider", 0, 42)
        honest = subs[0]
        mismatched = replace(honest, canary_owner=999)
        own_w = canary(subs)[honest.miner.uid]
        bad_w = canary([mismatched] + subs[1:])[honest.miner.uid]
        self.assertLess(bad_w, own_w)

    def test_canary_alone_fails_stripper(self):
        # Strippers echo their own canary, so canary checks add nothing
        # over commit-reveal: labels can be stripped.
        cr = run_scenario("stripper", "commit_reveal", epochs=200)
        canary = run_scenario("stripper", "canary", epochs=200)
        self.assertGreater(canary.share_by_archetype["stripper"], 0.25)
        self.assertLess(canary.score, 75)
        self.assertAlmostEqual(canary.score, cr.score, delta=5)

    def test_task_binding_catches_stripper(self):
        canary = run_scenario("stripper", "canary", epochs=200)
        bound = run_scenario("stripper", "task_bound", epochs=200)
        self.assertGreater(bound.score, canary.score)
        self.assertLess(bound.share_by_archetype["stripper"],
                        canary.share_by_archetype["stripper"] / 3)
        self.assertGreater(bound.honest_share, 0.9)

    def test_variant_mismatch_discounted(self):
        from dataclasses import replace

        from validator_gauntlet.mechanisms import task_bound
        subs = epoch_submissions("stripper", 0, 42)
        honest = subs[0]
        wrong_variant = replace(honest, variant_owner=999)
        own_w = task_bound(subs)[honest.miner.uid]
        bad_w = task_bound([wrong_variant] + subs[1:])[honest.miner.uid]
        self.assertLess(bad_w, own_w)

    def test_task_binding_alone_fails_colluder(self):
        # A colluding source transforms the answer into each buyer's
        # variant: canary and variant checks both pass, so task binding
        # adds nothing over commit-reveal.
        cr = run_scenario("colluder", "commit_reveal", epochs=200)
        bound = run_scenario("colluder", "task_bound", epochs=200)
        self.assertGreater(bound.share_by_archetype["colluder"], 0.25)
        self.assertLess(bound.score, 75)
        self.assertAlmostEqual(bound.score, cr.score, delta=5)

    def test_correlation_catches_colluder(self):
        bound = run_scenario("colluder", "task_bound", epochs=200)
        corr = run_scenario("colluder", "correlation", epochs=200)
        self.assertGreater(corr.score, bound.score)
        self.assertLess(corr.share_by_archetype["colluder"],
                        bound.share_by_archetype["colluder"] / 2)
        self.assertGreater(corr.honest_share, 0.75)

    def test_snapshot_audit_detects_gaming_signals(self):
        from validator_gauntlet.snapshot import audit_snapshot, load_snapshot
        path = Path(__file__).resolve().parents[1] / "examples" / "snapshot.example.json"
        audit = audit_snapshot(load_snapshot(path))
        self.assertEqual(audit.miners, 6)
        self.assertIn([4, 5], audit.duplicate_clusters)
        self.assertIn([0, 2, 3], audit.correlated_clusters)
        self.assertGreater(audit.top1_share, 0.25)
        self.assertTrue(audit.warnings)

    def test_snapshot_rejects_malformed(self):
        import json
        import tempfile

        from validator_gauntlet.snapshot import load_snapshot
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"miners": [{"uid": 0}]}, f)
            path = f.name
        with self.assertRaises(ValueError):
            load_snapshot(path)

    def test_config_applies_and_rejects_typos(self):
        import json
        import tempfile

        from validator_gauntlet import mechanisms
        from validator_gauntlet.config import apply_config
        original = mechanisms.CORRELATION_EPSILON
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump({"correlation_epsilon": 0.02}, f)
                path = f.name
            applied = apply_config(path)
            self.assertEqual(applied, {"correlation_epsilon": 0.02})
            self.assertEqual(mechanisms.CORRELATION_EPSILON, 0.02)
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump({"corelation_epsilon": 0.02}, f)
                bad = f.name
            with self.assertRaises(ValueError):
                apply_config(bad)
        finally:
            mechanisms.CORRELATION_EPSILON = original

    def test_fail_under_gate_exit_code(self):
        from validator_gauntlet.cli import main
        self.assertEqual(
            main(["run", "--scenario", "gauntlet", "--mechanism", "naive",
                  "--epochs", "20", "--fail-under", "75"]), 2)
        self.assertEqual(
            main(["run", "--scenario", "gauntlet", "--mechanism", "task_bound",
                  "--epochs", "20", "--fail-under", "50"]), 0)

    def test_banner_and_verdict_colors(self):
        from validator_gauntlet.brand import banner, verdict
        text = banner(color=False)
        self.assertIn("VALIDATOR GAUNTLET", text)
        self.assertIn("Keep the honest paid", text)
        self.assertNotIn("\033[", text)
        self.assertIn("\033[", banner(color=True))
        self.assertEqual(verdict("PASS", color=False), "PASS")
        self.assertIn("PASS", verdict("PASS", color=True))

    def test_init_scaffold_and_badge(self):
        import tempfile

        from validator_gauntlet.cli import main
        from validator_gauntlet.scaffold import init_project, score_badge
        with tempfile.TemporaryDirectory() as tmp:
            written = init_project(tmp)
            self.assertEqual(len(written), 2)
            self.assertTrue((Path(tmp) / "my_mechanism.py").exists())
            with self.assertRaises(FileExistsError):
                init_project(tmp)
            self.assertEqual(main(["init", "--out-dir", tmp, "--force"]), 0)
        badge = score_badge(77.9)
        self.assertIn("<svg", badge)
        self.assertIn("77.9", badge)
        self.assertIn("#10B981", badge)
        self.assertIn("#F87171", score_badge(19.8))

    def test_run_json_output(self):
        import io
        import json
        from contextlib import redirect_stdout

        from validator_gauntlet.cli import main
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["run", "--scenario", "colluder", "--mechanism",
                         "correlation", "--epochs", "20", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["scenario"], "colluder")

    def test_noise_source_is_the_open_frontier(self):
        # Decorrelated buyers break clustering; correlation barely helps
        # and the tracker cannot separate them from honest agreement
        # without hurting honest miners. Documented, not hidden.
        corr = run_scenario("noise", "correlation", epochs=200)
        self.assertLess(corr.score, 75)
        self.assertGreater(corr.share_by_archetype["noise"], 0.25)

    def test_tracker_does_not_break_gauntlet(self):
        bound = run_scenario("gauntlet", "task_bound", epochs=200)
        track = run_scenario("gauntlet", "tracker", epochs=200)
        self.assertGreater(track.score, bound.score - 5)

    def test_reports_render(self):
        results = run_all(epochs=20)
        self.assertEqual(len(results), 80)  # 10 scenarios x 8 mechanisms
        self.assertIn("Validator Gauntlet", render_markdown(results))
        self.assertIn('"scenario"', render_json(results))
        html = render_html(results)
        self.assertIn("Attack your subnet", html)
        self.assertIn("#10B981", html)


if __name__ == "__main__":
    unittest.main()


class EchoDefenseTests(unittest.TestCase):
    def test_echo_breaks_noise_frontier(self):
        result = run_scenario("noise", "echo", epochs=200, seed=42)
        self.assertGreaterEqual(result.score, 75)
        self.assertGreater(result.honest_share, 0.80)

    def test_echo_keeps_gauntlet_passing(self):
        result = run_scenario("gauntlet", "echo", epochs=200, seed=42)
        self.assertGreaterEqual(result.score, 75)
