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

    def test_robust_passes_full_gauntlet(self):
        robust = run_scenario("gauntlet", "robust", epochs=200)
        naive = run_scenario("gauntlet", "naive", epochs=200)
        self.assertGreater(robust.score, naive.score)
        self.assertGreater(robust.honest_share, 0.5)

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

    def test_reports_render(self):
        results = run_all(epochs=20)
        self.assertEqual(len(results), 28)
        self.assertIn("Validator Gauntlet", render_markdown(results))
        self.assertIn('"scenario"', render_json(results))
        html = render_html(results)
        self.assertIn("Attack your subnet", html)
        self.assertIn("#1636e8", html)


if __name__ == "__main__":
    unittest.main()
