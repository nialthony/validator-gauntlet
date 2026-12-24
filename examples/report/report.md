# Validator Gauntlet report

Attack your subnet before miners do. Keep the honest paid.

| Scenario | Mechanism | Score | Verdict | Honest share | Attacker share | Attacker #1 rate |
|---|---|---:|---|---:|---:|---:|
| copycat | naive | 39.7 | FAIL | 56.8% | 43.2% | 100.0% |
| copycat | robust | 87.7 | PASS | 82.4% | 17.6% | 0.0% |
| copycat | commit_reveal | 97.8 | PASS | 96.9% | 3.1% | 0.0% |
| copycat | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| copycat | task_bound | 100.0 | PASS | 100.0% | 0.0% | 0.0% |
| sybil | naive | 17.1 | FAIL | 24.4% | 75.6% | 100.0% |
| sybil | robust | 93.5 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | commit_reveal | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | canary | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | task_bound | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| poison | naive | 88.7 | PASS | 88.7% | 11.3% | 11.5% |
| poison | robust | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | commit_reveal | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | canary | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | task_bound | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| stale | naive | 99.3 | PASS | 99.0% | 1.0% | 0.0% |
| stale | robust | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | commit_reveal | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | task_bound | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| freeloader | naive | 88.7 | PASS | 87.7% | 12.3% | 9.0% |
| freeloader | robust | 91.2 | PASS | 88.3% | 11.7% | 2.0% |
| freeloader | commit_reveal | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | canary | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | task_bound | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| insider | naive | 40.2 | FAIL | 57.2% | 42.8% | 99.5% |
| insider | robust | 56.2 | WARN | 61.0% | 39.0% | 55.0% |
| insider | commit_reveal | 59.5 | WARN | 61.2% | 38.8% | 44.5% |
| insider | canary | 95.8 | PASS | 94.0% | 6.0% | 0.0% |
| insider | task_bound | 99.6 | PASS | 99.4% | 0.6% | 0.0% |
| stripper | naive | 40.1 | FAIL | 57.2% | 42.8% | 100.0% |
| stripper | robust | 57.3 | WARN | 61.1% | 38.9% | 51.5% |
| stripper | commit_reveal | 61.5 | WARN | 61.2% | 38.8% | 38.0% |
| stripper | canary | 61.5 | WARN | 61.2% | 38.8% | 38.0% |
| stripper | task_bound | 95.8 | PASS | 94.0% | 6.0% | 0.0% |
| gauntlet | naive | 19.8 | FAIL | 27.3% | 72.7% | 97.5% |
| gauntlet | robust | 46.3 | FAIL | 45.1% | 54.9% | 51.0% |
| gauntlet | commit_reveal | 52.8 | FAIL | 49.3% | 50.7% | 39.0% |
| gauntlet | canary | 53.3 | FAIL | 50.0% | 50.0% | 39.0% |
| gauntlet | task_bound | 77.9 | PASS | 70.1% | 29.9% | 4.0% |

## What each attack does

- **copycat** — 3 miners copy the best honest answer with cosmetic jitter
- **sybil** — 6 hotkeys replay one mediocre answer as a cluster
- **poison** — 3 miners submit inverted/adversarial answers
- **stale** — 3 miners replay old work instead of doing fresh work
- **freeloader** — 3 miners submit fast random answers
- **insider** — 3 miners get the best honest answer leaked pre-reveal and commit on time
- **stripper** — 3 insiders strip the source canary and echo their own, defeating canary checks
- **gauntlet** — All attacks at once against 5 honest miners

## Mechanisms compared

- **naive** — Closeness to median consensus + speed bonus (the common first draft)
- **robust** — Hidden gold-task quality, duplicate-cluster reward split, freshness decay
- **commit_reveal** — Robust scoring x commit-reveal provenance (late/forged commitments unpaid)
- **canary** — Commit-reveal + personalized task canaries (leaked payloads echo the source)
- **task_bound** — Canary bound into a per-miner task variant (stripped labels still solve the wrong variant)

Score = 70% honest reward share + 30% honest top-rank rate, over seeded epochs.
Same seed, same numbers: re-run the command and you get this report.
