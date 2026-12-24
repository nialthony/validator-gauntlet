# Validator Gauntlet — Project Brief

**Track:** 2 — Developer Tools and Infrastructure
**Event:** 2026 Bittensor Global Hackathon (HackQuest), deadline 19 Jan 2027, 11:59 PM UTC+8
**Tagline:** Attack your subnet before miners do. Keep the honest paid.

## One paragraph

Validator Gauntlet stress-tests a Bittensor subnet's incentive mechanism
before launch. It simulates the miners every subnet owner fears — copycats,
Sybil clusters, poisoned answers, stale replay, fast freeloaders — against
a scoring mechanism over hundreds of seeded epochs, and reports one number
judges and owners can act on: how much reward honest miners actually keep.
A naive consensus mechanism keeps only 31.5% for honest miners under the
full gauntlet; robust gold-task scoring keeps 63.9%; adding commit-reveal
provenance keeps 72.5% and flips the verdict from WARN to PASS — and the
tool shows exactly which attack still leaks, and why.

## Why this builder, why this tool

- RLHF evaluation work (Outlier/Alignerr since 2023): gold tasks, hidden
  ground truth, and rater gaming are the daily reality of that job — the
  robust mechanism is that experience turned into code.
- CekRego (Telegram crypto bot, 107 tests): deterministic engine owns the
  decision, LLM only narrates. Same principle here: deterministic seeded
  simulation owns the verdict, no vibes.
- Kemenag data pipeline (514 locations, 187,610 records, 0 duplicates):
  duplicate/poison detection at scale is proven, shipped work.

## Problem and users

Subnet owners launch incentive mechanisms they have only tested against
honest miners. Gaming is discovered after emissions leak, when fixing the
mechanism means a public fight with miners who profit from the leak.
Primary users: subnet owners pre-launch, validators evaluating whether a
subnet's mechanism is worth staking on, and hackathon teams building
Track 1 subnets who need mechanism evidence for judges.

## Differentiation

The HackQuest gallery already has subnet dashboards, emission projectors,
and Yuma simulators. Gauntlet is none of those: it does not visualize the
network or simulate consensus math — it attacks *your* scoring function
with named adversary archetypes and grades the leak. The plugin point is
one Python function, so an owner tests their real mechanism, not a toy.

## MVP (already built and verified)

- 7 seeded attack scenarios, 4 reference mechanisms, 200-epoch runs
- CLI: `run` (single matchup) and `compare` (full matrix + reports)
- Markdown / JSON / single-file HTML reports (harvo design language:
  ice ground, cobalt commitment, coral only for failure)
- 15 unit tests passing; zero dependencies beyond Python 3.10+ stdlib
- Headline result: naive 23.8 FAIL vs robust 73.7 WARN vs commit-reveal 80.0 PASS

## Honest limitations (say them before judges find them)

- Simulated answers are scalars; real subnet payloads are richer. The
  archetypes transfer, the payload model is the extension point.
- Gold-task quality assumes the validator *has* ground truth. For subnets
  without it, Gauntlet still grades consensus mechanisms — and shows why
  they leak.
- Commit-reveal solves the naive copycat (13.5% -> 2.3% leak) but not the
  insider: a pre-reveal leak commits on time (59.5 WARN, insiders 38.8%).
  Personalized task canaries close it (95.8 PASS, insiders 6.0%) — unless
  the attacker learns to strip/rewrite the canary, which is roadmap item 1.
- Commit windows punish slow-but-honest miners if the deadline is tight;
  the 15% late factor is a tunable fairness knob, not a law.

## 7-day plan to a submittable package (25–31 Dec), buffer to 18 Jan

- Day 1: Confirm HackQuest registration; create public GitHub repo; push MVP.
- Day 2: ~~Commit-reveal v2 + insider/canary v3~~ done early. Canary-stripper next.
- Day 3: YAML mechanism config + `--fail-under` CI gate exit code.
- Day 4: Metagraph snapshot import: replay a real subnet's weights.
- Day 5: HTML report polish, screenshots, README demo GIF/terminal cast.
- Day 6: Pitch deck (problem, leak table, demo, roadmap, GTM) + demo video.
- Day 7: Full submission dry-run on HackQuest; fix every gap; submit early.
- 1–18 Jan: harden, gather one subnet-owner quote/feedback, community votes.

## Demo script (3 minutes)

1. (0:00) "Your subnet pays miners for agreeing with each other. Watch what
   that buys." Run `compare` live; naive gauntlet row: 26.0 FAIL, honest
   miners keep 31.9%.
2. (1:00) Open the HTML report. Sybil row: 6 hotkeys, one answer, honest
   share collapses to 24.5% under naive scoring.
3. (1:45) Switch to robust: honest keep 63.9%, still WARN — copycats leak
   13.5% because quality can't prove who did the work. Then commit-reveal:
   80.0 PASS, copycat leak 2.3%. "Provenance, not quality, exposes copying."
4. (2:30) Show the plugin: ten lines to test your own mechanism. Close:
   "Attack your subnet before miners do. Keep the honest paid."

## Go-to-market

Free open-source CLI as the wedge; subnet owners are a small, reachable
community (Discord, Federation hubs, Bitstarter cohort). Monetization path
post-hackathon: hosted mechanism audits for launching subnets, CI-gate
integration for subnet repos, and a public gauntlet leaderboard that
validators check before staking.

## Submission checklist

- [ ] HackQuest registration + Track 2 selection confirmed
- [ ] Public GitHub repo, README quickstart verified from a clean clone
- [ ] Disclosure statement (new code; design-language inspiration only)
- [ ] Demo video (script above) + live report link
- [ ] Pitch deck / GTM summary
- [ ] Submit by 18 Jan 2027, one day before the deadline
