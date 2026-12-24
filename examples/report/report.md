# Validator Gauntlet report

Attack your subnet before miners do. Keep the honest paid.

| Scenario | Mechanism | Score | Verdict | Honest share | Attacker share | Attacker #1 rate |
|---|---|---:|---|---:|---:|---:|
| copycat | naive | 39.7 | FAIL | 56.8% | 43.2% | 100.0% |
| copycat | robust | 87.7 | PASS | 82.4% | 17.6% | 0.0% |
| copycat | commit_reveal | 97.8 | PASS | 96.9% | 3.1% | 0.0% |
| copycat | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| sybil | naive | 17.1 | FAIL | 24.4% | 75.6% | 100.0% |
| sybil | robust | 93.5 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | commit_reveal | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| sybil | canary | 93.6 | PASS | 90.8% | 9.2% | 0.0% |
| poison | naive | 88.7 | PASS | 88.7% | 11.3% | 11.5% |
| poison | robust | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | commit_reveal | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| poison | canary | 92.3 | PASS | 89.9% | 10.1% | 2.0% |
| stale | naive | 99.3 | PASS | 99.0% | 1.0% | 0.0% |
| stale | robust | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | commit_reveal | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| stale | canary | 99.8 | PASS | 99.7% | 0.3% | 0.0% |
| freeloader | naive | 88.7 | PASS | 87.7% | 12.3% | 9.0% |
| freeloader | robust | 91.2 | PASS | 88.3% | 11.7% | 2.0% |
| freeloader | commit_reveal | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| freeloader | canary | 91.5 | PASS | 88.4% | 11.6% | 1.5% |
| insider | naive | 40.2 | FAIL | 57.2% | 42.8% | 99.5% |
| insider | robust | 56.2 | WARN | 61.0% | 39.0% | 55.0% |
| insider | commit_reveal | 59.5 | WARN | 61.2% | 38.8% | 44.5% |
| insider | canary | 95.8 | PASS | 94.0% | 6.0% | 0.0% |
| gauntlet | naive | 23.8 | FAIL | 31.5% | 68.5% | 94.0% |
| gauntlet | robust | 73.7 | WARN | 63.9% | 36.1% | 3.5% |
| gauntlet | commit_reveal | 80.0 | PASS | 72.5% | 27.5% | 2.5% |
| gauntlet | canary | 81.1 | PASS | 74.1% | 25.9% | 2.5% |

## What each attack does

- **copycat** — 3 miners copy the best honest answer with cosmetic jitter
- **sybil** — 6 hotkeys replay one mediocre answer as a cluster
- **poison** — 3 miners submit inverted/adversarial answers
- **stale** — 3 miners replay old work instead of doing fresh work
- **freeloader** — 3 miners submit fast random answers
- **insider** — 3 miners get the best honest answer leaked pre-reveal and commit on time
- **gauntlet** — All attacks at once against 5 honest miners

## Mechanisms compared

- **naive** — Closeness to median consensus + speed bonus (the common first draft)
- **robust** — Hidden gold-task quality, duplicate-cluster reward split, freshness decay
- **commit_reveal** — Robust scoring x commit-reveal provenance (late/forged commitments unpaid)
- **canary** — Commit-reveal + personalized task canaries (leaked payloads echo the source)

Score = 70% honest reward share + 30% honest top-rank rate, over seeded epochs.
Same seed, same numbers: re-run the command and you get this report.
