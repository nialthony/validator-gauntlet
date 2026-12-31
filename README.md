<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/wordmark-light.png">
    <img alt="Validator Gauntlet — Attack your subnet before miners do. Keep the honest paid." src="assets/brand/wordmark-light.png" width="640">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/nialthony/validator-gauntlet/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/nialthony/validator-gauntlet/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-10B981">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-zero-10B981">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-10B981">
</p>

# Validator Gauntlet

Validator Gauntlet is an adversarial stress tester for Bittensor subnet
incentive mechanisms. It simulates gaming miners — copycats, Sybil clusters,
poisoned answers, stale replay, fast freeloaders, pre-reveal insiders,
canary-strippers, colluding sources, noise-injecting sources — against a scoring
mechanism and reports how much reward leaks away from honest miners.

Built for the **2026 Bittensor Global Hackathon, Track 2: Developer Tools
and Infrastructure**. No wallet, no TAO, no node required: pure Python
standard library, deterministic seeds, reproducible reports.

**Live demo:** https://nialthony.github.io/validator-gauntlet/ ·
**Demo video:** https://youtu.be/vhi0XJ5RtY8

## Why this exists

Most first-draft subnets reward closeness to consensus plus speed. That is
exactly what copycats and Sybil clusters exploit: agree with the crowd, be
fast, get paid — without doing the work. Subnet owners usually discover
this after launch, when emissions are already leaking. Gauntlet moves that
discovery to before launch, in one command.

## Quickstart

```bash
pip install validator-gauntlet   # from PyPI, gives you the command

validator-gauntlet compare --epochs 200        # every attack x mechanism + reports
validator-gauntlet run --scenario sybil --mechanism naive
validator-gauntlet run --scenario colluder --mechanism correlation
validator-gauntlet snapshot --file examples/snapshot.sn51-lium.json
validator-gauntlet init                        # scaffold your own mechanism + config
validator-gauntlet badge                       # SVG score badge for your README
validator-gauntlet leaderboard                 # rank all mechanisms
python3 -m unittest discover -s tests -v       # 31 tests
```

Interactive runs open with the Armored Tau Shield banner and color-coded
verdicts (emerald PASS, amber WARN, red FAIL); piped output, CI logs, and
`--json` stay clean, and `--no-banner` / `--no-color` / `NO_COLOR` are
respected.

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
| colluder | 39.9 FAIL — honest 57.0% | 57.9 WARN — honest 61.0% | 62.4 WARN — honest 61.2% (task-bound: 62.4 WARN; correlation: **87.2 PASS — honest 82.0%**) |
| stripper | 40.1 FAIL — honest 57.2% | 57.3 WARN — honest 61.1% | 61.5 WARN — honest 61.2% (canary: 61.5 WARN; task-bound: **95.8 PASS — honest 94.0%**) |
| **gauntlet (all attacks)** | **19.8 FAIL — honest 27.3%** | **46.3 FAIL — honest 45.1%** | **52.8 FAIL — honest 49.3%** (canary: 53.3 FAIL; task-bound: **77.9 PASS — honest 70.1%**) |

Score = 70% honest reward share + 30% honest top-rank rate. Same seed,
same numbers — re-run the command and you get this table.

The honest finding, in five acts. Quality scoring alone only earns a WARN
under the full gauntlet: copycats still capture 13.5% because a copied
answer is genuinely high quality, and quality cannot tell who did the
work. (A near-duplicate proximity penalty backfired — it punished honest
miners who genuinely agree more than copycats. The tool caught that too.)

Commit-reveal provenance closes that leak: miners publish
`sha256(miner:answer:salt)` before anyone reveals, so a copycat can only
commit late (paid 15%) or forge (paid zero). Copycat share collapses from
13.5% to 2.3%.

Act three: the insider. Leak the best answer *before* reveal and the
copycat commits on time — commit-reveal alone scores only 59.5 WARN and
insiders take 38.8%. Personalized task canaries close it: each miner's
task carries a unique canary the correct payload echoes, and a leaked
payload echoes the source miner's canary. Canary mismatch pays 10%, and
the insider scenario flips to **95.8 PASS** (insider share 38.8% -> 6.0%).
Timing proves when; canaries prove whose.

Act four: the stripper. An insider who learns the canary trick strips the
source canary and echoes its own — canary checks add nothing over
commit-reveal (61.5 WARN, strippers still take 38.8%). A canary echoed in
the payload is a label, and labels can be stripped. So bind the
personalization into the task itself: each miner gets its own task variant
(its own parameters, seed, or slice), and the validator checks the answer
solves *that* variant. The leaked answer solves the source miner's
variant, and relabeling does not change whose work it is. Task binding
flips the stripper scenario to **95.8 PASS** (stripper share 38.8% ->
6.0%), and it is now the only mechanism that passes the full gauntlet
(**77.9 PASS**, honest miners keep 70.1%; remaining leaks are freeloaders
11.2% and poison/Sybil ~7% each — quality-floor and cluster-identity
problems, not provenance problems).
Timing proves when. Canaries prove whose. Binding proves the work.

Act five: the colluding source. A source that transforms the leaked
answer into *each buyer's own task variant* passes every provenance
check — own canary, own variant, on-time commit. Task binding adds
nothing (62.4 WARN, buyers still take 38.8%). What the source cannot
hide is that every buyer submits the same work: their answers cluster
far tighter than independent miners solving the same task ever do.
Correlation scoring splits one reward across that cluster, flipping the
colluder scenario to **87.2 PASS** (buyer share 38.8% -> 18.0%). The
honest tradeoff: correlation also splits genuinely-agreeing honest
miners sometimes, so on the full gauntlet it scores 76.0 PASS against
task binding's 77.9 — a specialist defense, priced honestly.
Work can be transformed. Correlation can't hide.

Act six was the open frontier: a noise-injecting source decorrelates
each buyer's answer enough to break clustering (correlation only 61.3
WARN, buyers still take 36.8%), and a cross-epoch residual tracker
cannot separate buyers from honest miners who genuinely agree without
punishing the honest. What noise cannot hide is distance. Each buyer
stays within noise-sigma of the source epoch after epoch, while
independent miners drift apart by their combined skill variance. Echo
scoring clusters miners whose answers stay within 0.055 RMS of each
other across epochs and splits one reward across the cluster: noise
flips to **86.9 PASS**, honest keep 83.3%, and echo posts the highest
average on the board (94.0). The honest price: the source miner is
clustered with its buyers, and a source that raises its noise sigma
past the threshold pays for the escape in answer quality. The
leaderboard command ranks every mechanism so the tradeoff stays
visible:

```
mechanism      gauntlet  average  worst scenario
task_bound         77.9     87.2  noise 59.6
tracker            77.1     90.8  noise 61.3
echo               76.9     94.0  gauntlet 76.9
correlation        76.0     90.2  noise 61.3
canary             53.3     81.0  gauntlet 53.3
commit_reveal      52.8     77.1  gauntlet 52.8
robust             46.3     73.8  gauntlet 46.3
naive              19.8     51.6  sybil 17.1
```

## The eight reference mechanisms

- **naive** — closeness to median consensus + speed bonus. The common
  first draft, and the cautionary tale.
- **robust** — hidden gold-task quality (`gold_score^3`), duplicate
  fingerprint clusters split one reward, freshness decay for replayed
  work, latency only as a tiebreak.
- **commit_reveal** — robust scoring multiplied by provenance: on-time
  valid commitment = full pay, late commitment = 15%, forged/missing = 0.
- **canary** — commit-reveal plus personalized task canaries: a payload
  echoing another miner's canary pays 10%. Catches pre-reveal leaks.
- **task_bound** — canary bound into a per-miner task variant: an answer
  solving another miner's variant pays 10%. Catches canary-strippers.
- **correlation** — task binding plus correlated-work cluster split:
  answers clustering tighter than independent work split one reward.
  Catches colluding sources that transform answers per buyer.
- **tracker** — correlation plus cross-epoch residual tracking: buyers
  who decorrelate still track the source miner's residual over time.
- **echo** — correlation plus cross-epoch echo distance: noise buyers
  stay within sigma of the source, independent miners drift apart.

## Use it on your subnet

Three ways this stops being a demo and starts being your pre-launch gate:

**1. Audit a real snapshot.** Export your metagraph (btcli, subtensor RPC,
validator logs) to JSON — only `uid` and `emission` per miner are
required; add `answer` and `fingerprint` if you have them — and audit it
for the same signals the simulated attacks exploit: emission
concentration (HHI/Gini/top shares), duplicate payload clusters, and
answer clusters tighter than independent work produces.

```bash
validator-gauntlet snapshot --file examples/snapshot.example.json
# ! duplicate payload cluster [4, 5]: identical work paid 2 times
# ! correlated answer cluster [0, 2, 3]: colluding-source signal
```

**2. Gate your CI on the gauntlet.** Fail the build when a mechanism
change drops the score, so incentive regressions cannot merge quietly.

```bash
validator-gauntlet run --scenario gauntlet --mechanism task_bound --fail-under 75
```

**3. Tune the fairness knobs without code.** Late-commit, canary/variant
mismatch, and correlation epsilon are deliberate tradeoffs; set them in
JSON (see `examples/gauntlet.config.example.json`) and pass `--config`.

We ran this auditor on a live subnet (SN51 lium.io, block ~9,797,420):
one miner holds ~85% of miner incentive, HHI 0.70. Concentration is a
signal, not a verdict. The same auditor on SN64 Chutes, read straight
from chain storage, shows the opposite shape (top miner 20.9%, HHI
0.109, all hotkey prefixes distinct). The case study explains how to
read both:
[docs/SNAPSHOT_CASE_STUDY.md](docs/SNAPSHOT_CASE_STUDY.md).

Install it like any Python tool: `pip install validator-gauntlet` gives you the
`validator-gauntlet` command. Zero runtime dependencies.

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
- **stripper** — 3 insiders strip the source canary and echo their own
- **colluder** — 3 buyers get the best answer transformed into their own task variant
- **noise** — 3 buyers get decorrelated transformed answers (act six, answered by echo)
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
tests/           29 unit tests (determinism, weight sums, robust > naive, reports)
examples/report/ sample report from the table above
PROJECT_BRIEF.md hackathon brief: problem, differentiation, roadmap, demo script
docs/ARCHITECTURE.md technical documentation + architecture diagram
```

Full technical documentation, including the architecture diagram, scoring
formula, and deployment guide: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Disclosure

New code written during the hackathon window for Track 2. No pre-existing
project code is included. The HTML report's design language (ice ground,
one cobalt commitment color, coral reserved for failure) is adapted from a
saved design reference; no third-party code or assets are copied.

## Roadmap

1. ~~Commit-reveal provenance~~ — v0.2, copycat leak 13.5% -> 2.3%.
   ~~Insider-leak attack + canary defense~~ — v0.3, insider 38.8% -> 6.0%.
   ~~Canary-stripper + task binding~~ — v0.4, stripper 38.8% -> 6.0%.
   ~~Colluding source + correlation defense~~ — v0.5, buyer share 38.8% -> 18.0%.
   Next: noise-injecting source that decorrelates transformed answers.
2. Import a real subnet's metagraph snapshot and replay its weights.
3. Mechanism config file (YAML) so owners tune without writing Python.
4. CI gate: fail the build when a mechanism change drops the gauntlet score.

## License

MIT
