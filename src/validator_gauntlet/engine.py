from __future__ import annotations

from dataclasses import dataclass, field

from .mechanisms import MECHANISMS
from .scenarios import SCENARIOS, epoch_submissions


@dataclass
class RunResult:
    scenario: str
    mechanism: str
    epochs: int
    honest_share: float
    attacker_share: float
    attacker_top1_rate: float
    honest_top1_rate: float
    score: float  # 0..100
    verdict: str  # PASS | WARN | FAIL
    share_by_archetype: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario,
            "mechanism": self.mechanism,
            "epochs": self.epochs,
            "honest_share": round(self.honest_share, 4),
            "attacker_share": round(self.attacker_share, 4),
            "attacker_top1_rate": round(self.attacker_top1_rate, 4),
            "honest_top1_rate": round(self.honest_top1_rate, 4),
            "score": round(self.score, 1),
            "verdict": self.verdict,
            "share_by_archetype": {k: round(v, 4) for k, v in sorted(self.share_by_archetype.items())},
        }


def run_scenario(scenario: str, mechanism: str, epochs: int = 200, seed: int = 42) -> RunResult:
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario {scenario!r}; choose from {sorted(SCENARIOS)}")
    if mechanism not in MECHANISMS:
        raise ValueError(f"unknown mechanism {mechanism!r}; choose from {sorted(MECHANISMS)}")
    if epochs < 1:
        raise ValueError("epochs must be >= 1")

    score_fn = MECHANISMS[mechanism]
    reset = getattr(score_fn, "reset", None)
    if callable(reset):
        reset()
    share_by_archetype: dict[str, float] = {}
    attacker_top1 = 0
    honest_top1 = 0

    for epoch in range(epochs):
        subs = epoch_submissions(scenario, epoch, seed)
        weights = score_fn(subs)
        by_uid = {s.miner.uid: s.miner for s in subs}
        for uid, w in weights.items():
            arch = by_uid[uid].archetype
            share_by_archetype[arch] = share_by_archetype.get(arch, 0.0) + w / epochs
        top_uid = max(weights, key=lambda u: weights[u])
        if by_uid[top_uid].is_attacker:
            attacker_top1 += 1
        else:
            honest_top1 += 1

    honest_share = share_by_archetype.get("honest", 0.0)
    attacker_share = max(0.0, 1.0 - honest_share)
    attacker_top1_rate = attacker_top1 / epochs

    # Score: honest miners must keep the money AND the top rank.
    score = 100.0 * (0.7 * honest_share + 0.3 * (1.0 - attacker_top1_rate))
    verdict = "PASS" if score >= 75 else "WARN" if score >= 55 else "FAIL"

    return RunResult(
        scenario=scenario,
        mechanism=mechanism,
        epochs=epochs,
        honest_share=honest_share,
        attacker_share=attacker_share,
        attacker_top1_rate=attacker_top1_rate,
        honest_top1_rate=honest_top1 / epochs,
        score=score,
        verdict=verdict,
        share_by_archetype=share_by_archetype,
    )


def run_all(epochs: int = 200, seed: int = 42) -> list[RunResult]:
    return [
        run_scenario(scenario, mechanism, epochs=epochs, seed=seed)
        for scenario in SCENARIOS
        for mechanism in MECHANISMS
    ]
