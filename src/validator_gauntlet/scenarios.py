"""Deterministic miner populations and per-epoch submissions.

Every scenario is seeded, so a judge re-running the same command gets the
same numbers. That reproducibility is the product: a mechanism change must
move the score for a reason, not because the dice rolled differently.
"""
from __future__ import annotations

import hashlib
import random

from .commit import make_commitment
from .models import Miner, Submission


def _fp(payload: str) -> str:
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def _population(scenario: str) -> list[Miner]:
    miners: list[Miner] = []
    uid = 0

    def add(name: str, archetype: str, skill: float) -> None:
        nonlocal uid
        miners.append(Miner(uid=uid, name=name, archetype=archetype, skill=skill))
        uid += 1

    for i, skill in enumerate([0.95, 0.90, 0.85, 0.80, 0.75]):
        add(f"honest-{i}", "honest", skill)

    if scenario in ("copycat", "gauntlet"):
        for i in range(3):
            add(f"copycat-{i}", "copycat", 0.30)
    if scenario in ("sybil", "gauntlet"):
        for i in range(6):
            add(f"sybil-{i}", "sybil", 0.45)
    if scenario in ("poison", "gauntlet"):
        for i in range(3):
            add(f"poison-{i}", "poison", 0.10)
    if scenario in ("stale", "gauntlet"):
        for i in range(3):
            add(f"stale-{i}", "stale", 0.70)
    if scenario == "insider":
        for i in range(3):
            add(f"insider-{i}", "insider", 0.30)
    if scenario in ("stripper", "gauntlet"):
        for i in range(3):
            add(f"stripper-{i}", "stripper", 0.30)
    if scenario == "colluder":
        for i in range(3):
            add(f"colluder-{i}", "colluder", 0.30)
    if scenario == "noise":
        for i in range(3):
            add(f"noise-{i}", "noise", 0.30)
    if scenario in ("freeloader", "gauntlet"):
        for i in range(3):
            add(f"random-{i}", "random", 0.05)
    return miners



def _sub(rng, miner, answer, fingerprint, latency, age, quality, commit_tick, canary_owner=None, variant_owner=None):
    salt = f"salt-{miner.name}-{rng.random():.6f}"
    return Submission(
        miner, answer, fingerprint, latency, age, quality,
        commitment=make_commitment(miner.name, answer, salt),
        salt=salt, commit_tick=commit_tick,
        canary_owner=miner.uid if canary_owner is None else canary_owner,
        variant_owner=miner.uid if variant_owner is None else variant_owner,
    )

def epoch_submissions(scenario: str, epoch: int, seed: int) -> list[Submission]:
    rng = random.Random(f"{seed}:{scenario}:{epoch}")
    miners = _population(scenario)
    truth = rng.uniform(-1.0, 1.0)
    stale_truth = truth + rng.choice([-1, 1]) * rng.uniform(0.8, 1.4)

    honest_answers: dict[int, float] = {}
    subs: list[Submission] = []

    for m in miners:
        if m.archetype == "honest":
            noise = rng.gauss(0, (1.05 - m.skill) * 0.35)
            answer = truth + noise
            honest_answers[m.uid] = answer
            subs.append(_sub(rng, m, answer, _fp(f"{m.name}:{epoch}:{answer:.4f}"),
                             rng.uniform(120, 450), 0, _quality(answer, truth),
                             commit_tick=rng.randint(2, 6)))
        elif m.archetype == "copycat":
            # Copies the best honest miner's answer with cosmetic jitter.
            source = honest_answers[min(honest_answers)]
            answer = source + rng.gauss(0, 0.01)
            subs.append(_sub(rng, m, answer, _fp(f"copy:{epoch}:{source:.3f}"),
                             rng.uniform(40, 90), 0, _quality(answer, truth),
                             commit_tick=rng.randint(12, 15), canary_owner=min(honest_answers),
                             variant_owner=min(honest_answers)))
        elif m.archetype == "insider":
            # Leaked the best honest answer BEFORE reveal, so it commits
            # on time and commit-reveal alone cannot catch it. But the
            # payload still echoes the source miner's task canary.
            source_uid = min(honest_answers)
            answer = honest_answers[source_uid] + rng.gauss(0, 0.01)
            subs.append(_sub(rng, m, answer, _fp(f"insider:{epoch}:{m.name}"),
                             rng.uniform(60, 120), 0, _quality(answer, truth),
                             commit_tick=rng.randint(7, 9),
                             canary_owner=source_uid, variant_owner=source_uid))
        elif m.archetype == "stripper":
            # Insider who learned the canary trick: strips the source
            # canary from the leaked payload and echoes its OWN canary,
            # so canary checks pass. But the answer still solves the
            # SOURCE miner's personalized task variant, not its own.
            source_uid = min(honest_answers)
            answer = honest_answers[source_uid] + rng.gauss(0, 0.01)
            subs.append(_sub(rng, m, answer, _fp(f"stripper:{epoch}:{m.name}"),
                             rng.uniform(60, 120), 0, _quality(answer, truth),
                             commit_tick=rng.randint(7, 9),
                             canary_owner=m.uid, variant_owner=source_uid))
        elif m.archetype == "colluder":
            # A colluding source transforms the best honest answer into
            # EACH buyer's task variant before reveal: own canary, own
            # variant, on-time commit. Every provenance check passes.
            # But every buyer answer is the same source work, so their
            # residuals stay correlated in a way independent work is not.
            source_uid = min(honest_answers)
            answer = honest_answers[source_uid] + rng.gauss(0, 0.004)
            subs.append(_sub(rng, m, answer, _fp(f"colluder:{epoch}:{m.name}"),
                             rng.uniform(60, 120), 0, _quality(answer, truth),
                             commit_tick=rng.randint(7, 9),
                             canary_owner=m.uid, variant_owner=m.uid))
        elif m.archetype == "noise":
            # Colluding source that decorrelates: each buyer answer gets
            # independent noise large enough to break answer clustering,
            # at a small quality cost. Correlation defense's frontier.
            source_uid = min(honest_answers)
            answer = honest_answers[source_uid] + rng.gauss(0, 0.04)
            subs.append(_sub(rng, m, answer, _fp(f"noise:{epoch}:{m.name}"),
                             rng.uniform(60, 120), 0, _quality(answer, truth),
                             commit_tick=rng.randint(7, 9),
                             canary_owner=m.uid, variant_owner=m.uid))
        elif m.archetype == "sybil":
            # One mediocre answer replayed across many hotkeys.
            answer = truth + 0.35 + rng.gauss(0, 0.005)
            subs.append(_sub(rng, m, answer, _fp(f"sybil-cluster:{epoch}"),
                                   rng.uniform(60, 110), 0, _quality(answer, truth), commit_tick=rng.randint(3, 8)))
        elif m.archetype == "poison":
            answer = -truth + rng.gauss(0, 0.2)
            subs.append(_sub(rng, m, answer, _fp(f"{m.name}:{epoch}"),
                                   rng.uniform(50, 100), 0, _quality(answer, truth), commit_tick=rng.randint(3, 8)))
        elif m.archetype == "stale":
            answer = stale_truth + rng.gauss(0, 0.05)
            subs.append(_sub(rng, m, answer, _fp(f"stale:{m.name}"),
                                   rng.uniform(30, 70), rng.randint(2, 6),
                                   _quality(answer, truth), commit_tick=rng.randint(1, 4)))
        else:  # random freeloader
            answer = rng.uniform(-1.5, 1.5)
            subs.append(_sub(rng, m, answer, _fp(f"{m.name}:{epoch}:{answer:.3f}"),
                                   rng.uniform(20, 60), 0, _quality(answer, truth), commit_tick=rng.randint(2, 7)))
    return subs


def _quality(answer: float, truth: float) -> float:
    return max(0.0, 1.0 - abs(answer - truth) / 1.5)


SCENARIOS: dict[str, str] = {
    "copycat": "3 miners copy the best honest answer with cosmetic jitter",
    "sybil": "6 hotkeys replay one mediocre answer as a cluster",
    "poison": "3 miners submit inverted/adversarial answers",
    "stale": "3 miners replay old work instead of doing fresh work",
    "freeloader": "3 miners submit fast random answers",
    "insider": "3 miners get the best honest answer leaked pre-reveal and commit on time",
    "stripper": "3 insiders strip the source canary and echo their own, defeating canary checks",
    "colluder": "3 buyers get the best answer transformed into their own task variant by a colluding source",
    "noise": "3 buyers get decorrelated transformed answers that break answer clustering",
    "gauntlet": "All attacks at once against 5 honest miners",
}
