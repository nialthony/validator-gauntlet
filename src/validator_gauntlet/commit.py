"""Commit-reveal provenance.

Two-phase epoch:
  ticks 0..COMMIT_DEADLINE  commit window — miners publish
                            sha256(miner:answer:salt), answer stays hidden
  tick REVEAL_TICK          reveal — miners publish answer + salt,
                            validator recomputes the hash

A copycat cannot commit to an answer it has not seen yet. It can only
commit late (after reveal) or commit a guess and fail verification.
Either way, provenance — not quality — exposes it.
"""
from __future__ import annotations

import hashlib

COMMIT_DEADLINE = 10
REVEAL_TICK = 11
LATE_COMMIT_FACTOR = 0.15  # late work is not worthless, just mostly unpaid


def make_commitment(miner_name: str, answer: float, salt: str) -> str:
    payload = f"{miner_name}:{answer:.6f}:{salt}"
    return hashlib.sha256(payload.encode()).hexdigest()


def verify_commitment(miner_name: str, answer: float, salt: str, commitment: str) -> bool:
    return bool(commitment) and make_commitment(miner_name, answer, salt) == commitment


def provenance_factor(miner_name: str, answer: float, salt: str,
                      commitment: str, commit_tick: int) -> float:
    """1.0 = committed on time and revealed honestly.
    LATE_COMMIT_FACTOR = honest reveal, but committed after seeing others.
    0.0 = missing or forged commitment."""
    if not verify_commitment(miner_name, answer, salt, commitment):
        return 0.0
    return 1.0 if commit_tick <= COMMIT_DEADLINE else LATE_COMMIT_FACTOR
