"""Replay a real subnet snapshot and audit it for gaming signals.

Export your metagraph however you like (btcli, subtensor RPC, your own
validator logs) into this JSON shape and Gauntlet audits the result:

    {
      "netuid": 1,
      "block": 1234567,
      "miners": [
        {"uid": 0, "hotkey": "5...", "emission": 0.012,
         "answer": 0.431, "fingerprint": "abc123"},
        ...
      ]
    }

Only ``uid`` and ``emission`` are required. ``answer`` (the miner's
payload reduced to a number, e.g. your validator's score input) enables
correlated-work cluster detection; ``fingerprint`` (any payload hash)
enables duplicate detection. The audit reports emission concentration
(HHI, Gini, top shares), zero-emission miners, duplicate payload
clusters, and answer clusters tighter than independent work produces —
the same signals the simulated attacks exploit.
"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from .mechanisms import CORRELATION_EPSILON


@dataclass
class SnapshotAudit:
    netuid: int | None
    block: int | None
    miners: int
    emission_total: float
    hhi: float  # Herfindahl index of emission shares, 0..1
    gini: float
    top1_share: float
    top5_share: float
    zero_emission: int
    duplicate_clusters: list[list[int]] = field(default_factory=list)
    correlated_clusters: list[list[int]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "netuid": self.netuid,
            "block": self.block,
            "miners": self.miners,
            "emission_total": self.emission_total,
            "hhi": round(self.hhi, 4),
            "gini": round(self.gini, 4),
            "top1_share": round(self.top1_share, 4),
            "top5_share": round(self.top5_share, 4),
            "zero_emission": self.zero_emission,
            "duplicate_clusters": self.duplicate_clusters,
            "correlated_clusters": self.correlated_clusters,
            "warnings": self.warnings,
        }


def load_snapshot(path: str | Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("miners"), list):
        raise ValueError("snapshot must be a JSON object with a 'miners' list")
    if not data["miners"]:
        raise ValueError("snapshot has no miners")
    for m in data["miners"]:
        if "uid" not in m or "emission" not in m:
            raise ValueError("each miner needs at least 'uid' and 'emission'")
    return data


def _gini(values: list[float]) -> float:
    if not values or sum(values) <= 0:
        return 0.0
    xs = sorted(values)
    n = len(xs)
    cumulative = sum((i + 1) * x for i, x in enumerate(xs))
    return (2 * cumulative) / (n * sum(xs)) - (n + 1) / n


def _clusters(pairs: list[tuple[int, float]], epsilon: float) -> list[list[int]]:
    parent = {uid: uid for uid, _ in pairs}

    def find(uid: int) -> int:
        while parent[uid] != uid:
            parent[uid] = parent[parent[uid]]
            uid = parent[uid]
        return uid

    for i, (uid_a, val_a) in enumerate(pairs):
        for uid_b, val_b in pairs[i + 1:]:
            if abs(val_a - val_b) <= epsilon:
                parent[find(uid_a)] = find(uid_b)
    groups: dict[int, list[int]] = {}
    for uid, _ in pairs:
        groups.setdefault(find(uid), []).append(uid)
    return sorted((sorted(g) for g in groups.values() if len(g) > 1),
                  key=lambda g: (-len(g), g))


def audit_snapshot(data: dict, epsilon: float = CORRELATION_EPSILON) -> SnapshotAudit:
    miners = data["miners"]
    emissions = [max(0.0, float(m["emission"])) for m in miners]
    total = sum(emissions)
    shares = sorted((e / total for e in emissions), reverse=True) if total > 0 else [0.0] * len(miners)

    fingerprints: dict[str, list[int]] = {}
    for m in miners:
        if m.get("fingerprint"):
            fingerprints.setdefault(str(m["fingerprint"]), []).append(int(m["uid"]))
    duplicate_clusters = sorted(
        (sorted(uids) for uids in fingerprints.values() if len(uids) > 1),
        key=lambda g: (-len(g), g))

    answers = [(int(m["uid"]), float(m["answer"])) for m in miners
               if isinstance(m.get("answer"), (int, float))]
    correlated_clusters = _clusters(answers, epsilon) if len(answers) > 1 else []

    audit = SnapshotAudit(
        netuid=data.get("netuid"),
        block=data.get("block"),
        miners=len(miners),
        emission_total=total,
        hhi=sum(s * s for s in shares),
        gini=_gini(emissions),
        top1_share=shares[0] if shares else 0.0,
        top5_share=sum(shares[:5]),
        zero_emission=sum(1 for e in emissions if e <= 0),
        duplicate_clusters=duplicate_clusters,
        correlated_clusters=correlated_clusters,
    )
    if audit.hhi > 0.25:
        audit.warnings.append(
            f"emission is highly concentrated (HHI {audit.hhi:.2f}); "
            "a few miners capture the subnet")
    if audit.top1_share > 0.25:
        audit.warnings.append(
            f"top miner takes {audit.top1_share:.1%} of emission")
    for cluster in duplicate_clusters:
        audit.warnings.append(
            f"duplicate payload cluster {cluster}: identical work paid "
            f"{len(cluster)} times (copycat/Sybil signal)")
    for cluster in correlated_clusters:
        audit.warnings.append(
            f"correlated answer cluster {cluster}: answers tighter than "
            "independent work (colluding-source signal)")
    if audit.zero_emission > len(miners) / 2:
        audit.warnings.append(
            f"{audit.zero_emission}/{len(miners)} miners earn zero emission")
    return audit


def render_audit(audit: SnapshotAudit) -> str:
    lines = [
        f"Snapshot audit — netuid {audit.netuid}, block {audit.block}, "
        f"{audit.miners} miners",
        f"  emission concentration  HHI {audit.hhi:.3f}  Gini {audit.gini:.3f}",
        f"  top miner {audit.top1_share:.1%}   top 5 {audit.top5_share:.1%}   "
        f"zero-emission {audit.zero_emission}",
    ]
    if audit.warnings:
        lines.append("  warnings:")
        lines += [f"    ! {w}" for w in audit.warnings]
    else:
        lines.append("  no gaming signals detected")
    return "\n".join(lines)
