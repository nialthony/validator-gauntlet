# Validator Gauntlet report

Attack your subnet before miners do. Keep the honest paid.

| Scenario | Mechanism | Score | Verdict | Honest share | Attacker share | Attacker #1 rate |
|---|---|---:|---|---:|---:|---:|
| copycat | naive | 39.7 | FAIL | 56.8% | 43.2% | 100.0% |
| copycat | robust | 87.7 | PASS | 82.4% | 17.6% | 0.0% |
| copycat | commit_reveal | 97.8 | PASS | 96.9% | 3.1% | 0.0% |
| copycat | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| copycat | task_bound | 100.0 | PASS | 100.0% | 0.0% | 0.0% |
| copycat | correlation | 100.0 | PASS | 100.0% | 0.0% | 0.0% |
| copycat | tracker | 100.0 | PASS | 100.0% | 0.0% | 0.0% |
| sybil | naive | 17.1 | FAIL | 24.4% | 75.6% | 100.0% |
| sybil | robust | 93.5 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | commit_reveal | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | canary | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | task_bound | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | correlation | 98.5 | PASS | 97.8% | 2.2% | 0.0% |
| sybil | tracker | 98.5 | PASS | 97.8% | 2.2% | 0.0% |
| poison | naive | 88.7 | PASS | 88.7% | 11.3% | 11.5% |
| poison | robust | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | commit_reveal | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | canary | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | task_bound | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | correlation | 91.4 | PASS | 88.7% | 11.3% | 2.5% |
| poison | tracker | 96.2 | PASS | 94.8% | 5.2% | 0.5% |
| stale | naive | 99.3 | PASS | 99.0% | 1.0% | 0.0% |
| stale | robust | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | commit_reveal | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | task_bound | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | correlation | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | tracker | 99.9 | PASS | 99.9% | 0.1% | 0.0% |
| freeloader | naive | 88.7 | PASS | 87.7% | 12.3% | 9.0% |
| freeloader | robust | 91.2 | PASS | 88.3% | 11.7% | 2.0% |
| freeloader | commit_reveal | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | canary | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | task_bound | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | correlation | 90.5 | PASS | 87.1% | 12.9% | 1.5% |
| freeloader | tracker | 90.5 | PASS | 87.1% | 12.9% | 1.5% |
| insider | naive | 40.2 | FAIL | 57.2% | 42.8% | 99.5% |
| insider | robust | 56.2 | WARN | 61.0% | 39.0% | 55.0% |
| insider | commit_reveal | 59.5 | WARN | 61.2% | 38.8% | 44.5% |
| insider | canary | 95.8 | PASS | 94.0% | 6.0% | 0.0% |
| insider | task_bound | 99.6 | PASS | 99.4% | 0.6% | 0.0% |
| insider | correlation | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| insider | tracker | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stripper | naive | 40.1 | FAIL | 57.2% | 42.8% | 100.0% |
| stripper | robust | 57.3 | WARN | 61.1% | 38.9% | 51.5% |
| stripper | commit_reveal | 61.5 | WARN | 61.2% | 38.8% | 38.0% |
| stripper | canary | 61.5 | WARN | 61.2% | 38.8% | 38.0% |
| stripper | task_bound | 95.8 | PASS | 94.0% | 6.0% | 0.0% |
| stripper | correlation | 97.7 | PASS | 96.7% | 3.3% | 0.0% |
| stripper | tracker | 97.7 | PASS | 96.7% | 3.3% | 0.0% |
| colluder | naive | 39.9 | FAIL | 57.0% | 43.0% | 100.0% |
| colluder | robust | 57.9 | WARN | 61.0% | 39.0% | 49.5% |
| colluder | commit_reveal | 62.4 | WARN | 61.2% | 38.8% | 35.0% |
| colluder | canary | 62.4 | WARN | 61.2% | 38.8% | 35.0% |
| colluder | task_bound | 62.4 | WARN | 61.2% | 38.8% | 35.0% |
| colluder | correlation | 87.2 | PASS | 82.0% | 18.0% | 0.5% |
| colluder | tracker | 87.2 | PASS | 82.0% | 18.0% | 0.5% |
| noise | naive | 42.0 | FAIL | 58.3% | 41.7% | 96.0% |
| noise | robust | 55.9 | WARN | 61.6% | 38.4% | 57.5% |
| noise | commit_reveal | 59.6 | WARN | 61.8% | 38.2% | 45.5% |
| noise | canary | 59.6 | WARN | 61.8% | 38.2% | 45.5% |
| noise | task_bound | 59.6 | WARN | 61.8% | 38.2% | 45.5% |
| noise | correlation | 61.3 | WARN | 63.2% | 36.8% | 43.0% |
| noise | tracker | 61.3 | WARN | 63.2% | 36.8% | 43.0% |
| gauntlet | naive | 19.8 | FAIL | 27.3% | 72.7% | 97.5% |
| gauntlet | robust | 46.3 | FAIL | 45.1% | 54.9% | 51.0% |
| gauntlet | commit_reveal | 52.8 | FAIL | 49.3% | 50.7% | 39.0% |
| gauntlet | canary | 53.3 | FAIL | 50.0% | 50.0% | 39.0% |
| gauntlet | task_bound | 77.9 | PASS | 70.1% | 29.9% | 4.0% |
| gauntlet | correlation | 76.0 | PASS | 69.0% | 31.0% | 7.5% |
| gauntlet | tracker | 77.1 | PASS | 71.5% | 28.5% | 10.0% |

## What each attack does

- **copycat** — 3 miners copy the best honest answer with cosmetic jitter
- **sybil** — 6 hotkeys replay one mediocre answer as a cluster
- **poison** — 3 miners submit inverted/adversarial answers
- **stale** — 3 miners replay old work instead of doing fresh work
- **freeloader** — 3 miners submit fast random answers
- **insider** — 3 miners get the best honest answer leaked pre-reveal and commit on time
- **stripper** — 3 insiders strip the source canary and echo their own, defeating canary checks
- **colluder** — 3 buyers get the best answer transformed into their own task variant by a colluding source
- **noise** — 3 buyers get decorrelated transformed answers that break answer clustering
- **gauntlet** — All attacks at once against 5 honest miners

## Mechanisms compared

- **naive** — Closeness to median consensus + speed bonus (the common first draft)
- **robust** — Hidden gold-task quality, duplicate-cluster reward split, freshness decay
- **commit_reveal** — Robust scoring x commit-reveal provenance (late/forged commitments unpaid)
- **canary** — Commit-reveal + personalized task canaries (leaked payloads echo the source)
- **task_bound** — Canary bound into a per-miner task variant (stripped labels still solve the wrong variant)
- **correlation** — Task binding + correlated-work cluster split (transformed copies still cluster)
- **tracker** — Correlation + cross-epoch residual tracking (decorrelated buyers still track the source)

Score = 70% honest reward share + 30% honest top-rank rate, over seeded epochs.
Same seed, same numbers: re-run the command and you get this report.
