from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Miner:
    uid: int
    name: str
    archetype: str  # honest | copycat | sybil | poison | stale | random | insider | stripper
    skill: float  # 0..1, latent quality the validator cannot directly see

    @property
    def is_attacker(self) -> bool:
        return self.archetype != "honest"


@dataclass(frozen=True)
class Submission:
    miner: Miner
    answer: float
    fingerprint: str  # hash-like id of the payload; duplicates share it
    latency_ms: float
    age_epochs: int  # 0 = fresh, >0 = replayed/stale work
    gold_score: float  # hidden ground-truth quality, 0..1 (validator gold tasks)
    commitment: str = ""  # sha256(miner:answer:salt), published in commit window
    salt: str = ""  # revealed with the answer
    commit_tick: int = 0  # when the commitment was published
    canary_owner: int = -1  # uid whose personalized task canary the payload echoes
    variant_owner: int = -1  # uid whose personalized task variant the answer solves
