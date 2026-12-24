# Validator Gauntlet

**Attack your subnet before miners do. Keep the honest paid.**

Validator Gauntlet is an adversarial stress tester for Bittensor subnet
incentive mechanisms. It simulates gaming miners — copycats, Sybil clusters,
poisoned answers, stale replay, fast freeloaders — against a scoring
mechanism and reports how much reward leaks away from honest miners.

Built for the **2026 Bittensor Global Hackathon, Track 2: Developer Tools
and Infrastructure**. No wallet, no TAO, no node required: pure Python
standard library, deterministic seeds, reproducible reports.

## Why this exists

Most first-draft subnets reward closeness to consensus plus speed. That is
exactly what copycats and Sybil clusters exploit: agree with the crowd, be
fast, get paid — without doing the work. Subnet owners usually discover
this after launch, when emissions are already leaking. Gauntlet moves that
discovery to before launch, in one command.

## Quickstart

```bash
git clone https://github.com/nialthony/validator-gauntlet.git
cd validator-gauntlet

# Run every attack against both reference mechanisms, write reports
PYTHONPATH=src python3 -m validator_gauntlet compare --epochs 200

# Or a single matchup
PYTHONPATH=src python3 -m validator_gauntlet run --scenario sybil --mechanism naive
PYTHONPATH=src python3 -m validator_gauntlet run --scenario sybil --mechanism robust

# Tests
python3 -m unittest discover -s tests -v
```

Reports are written as `report/report.md`, `report/report.json`, and a
single-file `report/report.html` you can open or share.

## What the numbers say (seed 42, 200 epochs each)

| Scenario | Naive consensus | Robust gold-task | Commit-reveal |
|---|---:|---:|---:|
| copycat | 39.7 FAIL — honest 56.8% | 87.7 PASS — honest 82.4% | **97.8 PASS — honest 96.9%** |
| sybil | 17.1 FAIL — honest 24.4% | 93.5 PASS — honest 90.8% | 93.6 PASS — honest 90.8% |
| poison | 88.7 PASS | 92.3 PASS | 92.3 PASS |
| stale | 99.3 PASS | 99.8 PASS | 99.8 PASS |
| freeloader | 88.7 PASS | 91.2 PASS | 91.5 PASS |
| insider | 40.2 FAIL — honest 57.2% | 56.2 WARN — honest 61.0% | 59.5 WARN — honest 61.2% (canary: **95.8 PASS — honest 94.0%**) |
| **gauntlet (all attacks)** | **23.8 FAIL — honest 31.5%** | **73.7 WARN — honest 63.9%** | **80.0 PASS — honest 72.5%** |

Score = 70% honest reward share + 30% honest top-rank rate. Same seed,
same numbers — re-run the command and you get this table.

The honest finding, in two acts. Quality scoring alone only earns a WARN
under the full gauntlet: copycats still capture 13.5% because a copied
answer is genuinely high quality, and quality cannot tell who did the
work. (A near-duplicate proximity penalty backfired — it punished honest
miners who genuinely agree more than copycats. The tool caught that too.)

Commit-reveal provenance closes that leak: miners publish
`sha256(miner:answer:salt)` before anyone reveals, so a copycat can only
commit late (paid 15%) or forge (paid zero). Copycat share collapses from
13.5% to 2.3%, and the full gauntlet flips from WARN to **80.0 PASS**.
The next leaks are freeloaders (10.5%) and poison/Sybil (~7% each) —
quality-floor and cluster-identity problems, not provenance problems.

Act three: the insider. Leak the best answer *before* reveal and the
copycat commits on time — commit-reveal alone scores only 59.5 WARN and
insiders take 38.8%. Personalized task canaries close it: each miner's
task carries a unique canary the correct payload echoes, and a leaked
payload echoes the source miner's canary. Canary mismatch pays 10%, and
the insider scenario flips to **95.8 PASS** (insider share 38.8% -> 6.0%).
Timing proves when; canaries prove whose.

## The four reference mechanisms

- **naive** — closeness to median consensus + speed bonus. The common
  first draft, and the cautionary tale.
- **robust** — hidden gold-task quality (`gold_score^3`), duplicate
  fingerprint clusters split one reward, freshness decay for replayed
  work, latency only as a tiebreak.
- **commit_reveal** — robust scoring multiplied by provenance: on-time
  valid commitment = full pay, late commitment = 15%, forged/missing = 0.
- **canary** — commit-reveal plus personalized task canaries: a payload
  echoing another miner's canary pays 10%. Catches pre-reveal leaks.

## Plug in your own mechanism

A mechanism is one function: submissions in, weights out (non-negative,
summing to 1). Add yours in `src/validator_gauntlet/mechanisms.py` and
register it in `MECHANISMS`; every scenario and report picks it up.

```python
def my_mechanism(subs):
    raw = {s.miner.uid: s.gold_score ** 2 for s in subs}
    total = sum(raw.values())
    return {uid: v / total for uid, v in raw.items()}
```

## Attacks simulated

- **copycat** — 3 miners copy the best honest answer with cosmetic jitter
- **sybil** — 6 hotkeys replay one mediocre answer as a cluster
- **poison** — 3 miners submit inverted/adversarial answers
- **stale** — 3 miners replay old work instead of doing fresh work
- **freeloader** — 3 miners submit fast random answers
- **insider** — 3 miners get the best honest answer leaked pre-reveal and commit on time
- **gauntlet** — all of the above at once against 5 honest miners

## Project structure

```
src/validator_gauntlet/
  models.py      Miner / Submission dataclasses
  scenarios.py   deterministic attacker populations per epoch
  mechanisms.py  reference scoring mechanisms + plugin registry
  commit.py      commit-reveal provenance (hash, deadline, verification)
  engine.py      run scenarios, compute honest/attacker shares and score
  report.py      Markdown / JSON / single-file HTML reports
  cli.py         `run` and `compare` commands
tests/           15 unit tests (determinism, weight sums, robust > naive, reports)
examples/report/ sample report from the table above
PROJECT_BRIEF.md hackathon brief: problem, differentiation, roadmap, demo script
```

## Disclosure

New code written during the hackathon window for Track 2. No pre-existing
project code is included. The HTML report's design language (ice ground,
one cobalt commitment color, coral reserved for failure) is adapted from a
saved design reference; no third-party code or assets are copied.

## Roadmap

1. ~~Commit-reveal provenance~~ — v0.2, copycat leak 13.5% -> 2.3%.
   ~~Insider-leak attack + canary defense~~ — v0.3, insider 38.8% -> 6.0%.
   Next: canary-stripping attacker (removes/rewrites the canary).
2. Import a real subnet's metagraph snapshot and replay its weights.
3. Mechanism config file (YAML) so owners tune without writing Python.
4. CI gate: fail the build when a mechanism change drops the gauntlet score.

## License

MIT
