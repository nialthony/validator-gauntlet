# Validator Gauntlet — Technical Documentation

![Architecture](../assets/architecture.png)

## What it is

Validator Gauntlet is an adversarial stress tester for Bittensor subnet
incentive mechanisms. A subnet owner plugs in a scoring mechanism, Gauntlet
attacks it with simulated gaming miners over seeded epochs, and reports how
much reward leaks away from honest miners — before launch, not after
emissions are already leaking.

No wallet, no TAO, no node. Pure Python 3.10+ standard library, zero
dependencies, deterministic seeds: the same seed always produces the same
numbers.

## Architecture

```mermaid
flowchart LR
    S["Scenarios<br/>9 attacks"] --> E["Engine<br/>seeded epochs"]
    E --> M["Mechanisms<br/>6 reference defenses"]
    M --> R["Reports<br/>MD · JSON · HTML"]
    P["Your mechanism<br/>one Python function"] -. plugin .-> M
```

| Module | Responsibility |
|---|---|
| `models.py` | `Miner` and `Submission` dataclasses. A submission carries answer, fingerprint, latency, age, quality, commit tick, canary owner, and variant owner. |
| `scenarios.py` | Miner populations and per-epoch submissions for the 10 attack scenarios. |
| `mechanisms.py` | The 8 reference scoring mechanisms; each maps submissions to non-negative weights summing to 1. |
| `commit.py` | Commit-reveal primitives: `sha256(miner:answer:salt)` commitments and provenance factors. |
| `engine.py` | Runs a scenario × mechanism pair over N seeded epochs; aggregates honest reward share and honest top-rank rate into a 0–100 score. |
| `report.py` | Renders results as Markdown, JSON, and a single-file HTML report. |
| `snapshot.py` | Metagraph snapshot auditor: emission concentration (HHI, Gini), duplicate and correlated answer clusters. |
| `config.py` | JSON config for fairness knobs; unknown keys rejected so typos fail loudly. |
| `brand.py` | CLI banner and colored verdicts; interactive terminals only. |
| `scaffold.py` | `init` scaffolds a starter mechanism and config. |
| `cli.py` | `run`, `compare`, `leaderboard`, `snapshot`, `init`, and `badge` commands. |

31 unit tests, CI on Python 3.10–3.13.

## Scoring

```
score = 70% × honest reward share + 30% × honest top-rank rate
```

- **PASS** — honest miners keep the emissions under attack.
- **WARN** — the mechanism survives but leaks.
- **FAIL** — attackers capture the reward stream.

## Attack scenarios

| Scenario | Attack |
|---|---|
| copycat | Copies the best honest answer after reveal, submits fast. |
| sybil | One operator, many identities submitting near-identical answers. |
| poison | Coordinated wrong answers dragging consensus. |
| stale | Replays old answers instead of doing fresh work. |
| freeloader | Fast random answers farming speed bonuses. |
| insider | Best honest answer leaks *before* reveal; insiders commit on time. |
| stripper | Insider strips the source canary and echoes its own. |
| colluder | Colluding source transforms the answer into each buyer's variant. |
| gauntlet | All attacks at once. |

## Reference mechanisms (six acts)

1. **Naive consensus** — closeness to median + speed bonus. What most
   first-draft subnets ship. Full gauntlet: **19.8 FAIL**, honest keep 27.3%.
2. **Robust gold-task** — hidden gold-task quality (`gold_score^3`),
   duplicate clusters split reward, freshness decay, latency as tiebreak
   only. **46.3 FAIL** under the full gauntlet.
3. **Commit-reveal** — miners commit `sha256(miner:answer:salt)` before any
   reveal (deadline tick 10, reveal tick 11); late commits paid 15%, forged
   commitments 0. Copycat leakage drops 13.5% → 2.3%. **52.8 FAIL** —
   timing proves *when*, not *whose*.
4. **Canary** — each miner gets a personalized task canary the payload must
   echo; a leaked payload echoes the source miner's canary, mismatch paid
   10%. Insider flips 59.5 WARN → **95.8 PASS**. But labels can be stripped:
   the stripper still takes 38.8% under canary checks.
5. **Task-bound** — personalization is bound into the task itself; each
   miner solves its own task variant and the validator checks the answer
   solves *that* variant. Variant mismatch paid 10%. Stripper flips to
   **95.8 PASS**; the only mechanism that passes the full gauntlet:
   **77.9 PASS**, honest keep 70.1%.

6. **Correlation** — a colluding source transforming answers into each
   buyer's variant passes every provenance check (task-bound: 62.4 WARN,
   buyers take 38.8%). But every buyer submits the same work, so their
   answers cluster tighter than independent work does; splitting one
   reward across the cluster flips colluder to **87.2 PASS** (honest
   82.0%). Tradeoff, priced honestly: correlation costs a little on the
   full gauntlet (76.0 vs task-bound's 77.9).

7. **Tracker** — stateful cross-epoch residual correlation (warm-up 12
   epochs, Pearson threshold 0.9). Matches correlation on the colluder
   (87.2 PASS) and scores 77.1 on the gauntlet, but noise buyers stay
   at 61.3 WARN. Lower thresholds destroy the gauntlet score because
   honest residuals correlate too.

8. **Echo** — cross-epoch pairwise RMS distance clustering (warm-up 20
   epochs, threshold 0.055). Noise buyers stay within sigma of the
   source; independent miners drift apart by combined skill variance.
   Noise flips 61.3 WARN -> **86.9 PASS**, honest 83.3%, average 94.0
   across all scenarios, gauntlet 76.9 PASS.

> Timing proves when. Canaries prove whose. Binding proves the work.
> Work can be transformed. Correlation can't hide.

## Plugin point

Your mechanism is one Python function:

```python
def my_mechanism(submissions: list[Submission]) -> dict[int, float]:
    """Return non-negative weights per miner id, summing to 1."""
```

Register it alongside the reference mechanisms and run `compare` to see it
attacked by all 10 scenarios next to the eight baselines.

## How a subnet owner uses it

1. Port the subnet's scoring function to the plugin signature.
2. Run `PYTHONPATH=src python3 -m validator_gauntlet compare --epochs 200`.
3. Read which attacks leak, and how much honest miners keep.
4. Harden the mechanism — commit windows, personalized canaries, task
   binding — and re-run until the gauntlet passes.
5. Optionally gate CI on the gauntlet score so a scoring change that
   reopens a leak fails the build.

## Deployment

There is nothing to deploy: clone, run, read the report. Reports are
written as `report/report.md`, `report/report.json`, and a shareable
single-file `report/report.html`.

```bash
git clone https://github.com/nialthony/validator-gauntlet.git
cd validator-gauntlet
PYTHONPATH=src python3 -m validator_gauntlet compare --epochs 200
python3 -m unittest discover -s tests -v
```

## Honest limitations

- Simulated answers are scalars; real subnet payloads are richer.
- The robust mechanism assumes the validator holds hidden gold truth.
- A too-tight commit window can punish slow honest miners; the 15% late
  factor is a fairness knob, not a law.
- Correlation splitting can punish honest miners who genuinely agree;
  the epsilon is a fairness knob. A source adding independent-looking
  noise per buyer is the next attacker, followed by metagraph snapshot
  replay, YAML mechanism config, and a CI score gate.
