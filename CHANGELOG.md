# Changelog

## v0.9.0 — echo answers act six

- New `echo` mechanism: cross-epoch pairwise RMS distance clustering.
  Noise buyers stay within sigma of the source; independent miners
  drift apart. Noise scenario 61.3 WARN -> 86.9 PASS, honest 83.3%;
  echo average 94.0, highest on the leaderboard; gauntlet 76.9 PASS.
- 10 scenarios x 8 mechanisms, 31 tests.
- SN64 Chutes contrast case study read from chain storage; live demo
  on GitHub Pages; published on PyPI.

## v0.8.0 — the open frontier
- Noise-injecting colluding source scenario: decorrelated buyer answers
  break answer clustering (correlation only 61.3 WARN, buyers 36.8%).
- Tracker mechanism: cross-epoch residual correlation. Helps the plain
  colluder, cannot separate decorrelated buyers from honest agreement
  without hurting honest miners — documented frontier, not hidden.
- `leaderboard` command ranking mechanisms by gauntlet + average score.
- 10 scenarios x 7 mechanisms, 29 tests.

## v0.7.0 — serious terminal
- Armored Tau Shield ASCII banner, color-coded verdicts, NO_COLOR respected.
- `init` scaffold, `badge` SVG score badge, `run --json`.
- HTML report re-skinned to obsidian/emerald brand. 27 tests.

## v0.6.0 — usable for real
- Metagraph snapshot auditor (HHI/Gini, duplicate + correlated clusters).
- `--fail-under` CI score gate, JSON fairness-knob config.
- Real SN51 lium.io case study. 24 tests.

## v0.5.0 — act five
- Colluding source attack + correlation defense (62.4 WARN -> 87.2 PASS).

## v0.4.0 — act four
- Canary-stripper attack + task-variant binding (61.5 WARN -> 95.8 PASS).

## v0.3.0 — act three
- Insider-leak attack + personalized canaries (59.5 WARN -> 95.8 PASS).

## v0.2.0 — act two
- Commit-reveal provenance; copycat leak 13.5% -> 2.3%.

## v0.1.0 — act one
- Copycat/Sybil/poison/stale/freeloader vs naive and robust mechanisms.
