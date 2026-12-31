"""Reference scoring mechanisms a subnet owner can compare.

A mechanism maps one epoch of submissions to non-negative weights that sum
to 1. Plug in your own by adding a function with the same signature and
registering it in MECHANISMS — that plugin point is the Track 2 product.
"""
from __future__ import annotations

import math
import statistics
from collections import Counter

from .commit import provenance_factor
from .models import Submission


def _normalize(raw: dict[int, float]) -> dict[int, float]:
    total = sum(max(0.0, v) for v in raw.values())
    if total <= 0:
        n = len(raw)
        return {uid: 1.0 / n for uid in raw}
    return {uid: max(0.0, v) / total for uid, v in raw.items()}


def naive_consensus(subs: list[Submission]) -> dict[int, float]:
    """Reward closeness to the median answer, plus a speed bonus.

    This is the mechanism many first-draft subnets ship. It is exactly what
    copycats and Sybil clusters exploit: agree with the crowd, be fast,
    get paid — without doing the work.
    """
    median = statistics.median(s.answer for s in subs)
    raw: dict[int, float] = {}
    for s in subs:
        closeness = max(0.0, 1.0 - abs(s.answer - median))
        speed = max(0.0, 1.0 - s.latency_ms / 500.0)
        raw[s.miner.uid] = (closeness ** 2) * (0.7 + 0.3 * speed)
    return _normalize(raw)


def robust_gold(subs: list[Submission]) -> dict[int, float]:
    """Reward verified quality; split duplicates; decay stale work.

    - Gold tasks: score against hidden ground truth, not crowd agreement.
    - Duplicate fingerprints split one reward across the whole cluster,
      so copying/Sybil replay stops multiplying income.
    - Freshness decay makes replayed work worth less every epoch.
    - Latency is only a tiebreak, never a substitute for quality.
    """
    cluster_size = Counter(s.fingerprint for s in subs)
    raw: dict[int, float] = {}
    for s in subs:
        quality = s.gold_score ** 3
        duplicate_split = 1.0 / cluster_size[s.fingerprint]
        freshness = 0.55 ** s.age_epochs
        tiebreak = 1.0 + 0.02 * max(0.0, 1.0 - s.latency_ms / 500.0)
        raw[s.miner.uid] = quality * duplicate_split * freshness * tiebreak
    return _normalize(raw)


def commit_reveal(subs: list[Submission]) -> dict[int, float]:
    """Robust gold-task scoring, multiplied by commit-reveal provenance.

    Quality scoring cannot tell who did the work — a copied answer is
    genuinely good. Provenance can: miners commit a hash of their answer
    before anyone reveals, so a copycat can only commit late (paid at
    LATE_COMMIT_FACTOR) or forge a commitment (paid zero).
    """
    cluster_size = Counter(s.fingerprint for s in subs)
    raw: dict[int, float] = {}
    for s in subs:
        quality = s.gold_score ** 3
        duplicate_split = 1.0 / cluster_size[s.fingerprint]
        freshness = 0.55 ** s.age_epochs
        provenance = provenance_factor(
            s.miner.name, s.answer, s.salt, s.commitment, s.commit_tick)
        raw[s.miner.uid] = quality * duplicate_split * freshness * provenance
    return _normalize(raw)


CANARY_MISMATCH_FACTOR = 0.1


def canary(subs: list[Submission]) -> dict[int, float]:
    """Commit-reveal provenance + personalized task canaries.

    Each miner's task carries a unique canary the correct payload echoes.
    An insider who leaks an answer pre-reveal can commit on time, but the
    copied payload echoes the SOURCE miner's canary, not its own — so the
    leak is visible even when timing is clean. Mismatch pays 10%.
    """
    base = commit_reveal(subs)
    raw = {
        s.miner.uid: base[s.miner.uid] * (
            1.0 if s.canary_owner in (-1, s.miner.uid) else CANARY_MISMATCH_FACTOR)
        for s in subs
    }
    return _normalize(raw)


VARIANT_MISMATCH_FACTOR = 0.1


def task_bound(subs: list[Submission]) -> dict[int, float]:
    """Canaries bound into the task itself, not pasted on the payload.

    A canary echoed in the payload is a label, and labels can be stripped:
    an insider who learns the trick rewrites the canary and passes. So bind
    the personalization into the work — each miner gets its own task
    variant (its own parameters, seed, or slice), and the validator checks
    the answer solves THAT variant. A leaked answer solves the source
    miner's variant; stripping the label does not change whose work it is.
    Variant mismatch pays 10%.
    """
    base = canary(subs)
    raw = {
        s.miner.uid: base[s.miner.uid] * (
            1.0 if s.variant_owner in (-1, s.miner.uid) else VARIANT_MISMATCH_FACTOR)
        for s in subs
    }
    return _normalize(raw)


CORRELATION_EPSILON = 0.01


def correlation(subs: list[Submission]) -> dict[int, float]:
    """Task binding + correlated-work cluster split.

    A colluding source can transform one answer into every buyer's task
    variant, so canary and variant checks both pass. What it cannot hide
    is that every buyer submits the SAME work: their answers cluster far
    tighter than independent miners solving the same task ever do.
    Submissions within CORRELATION_EPSILON of each other form one cluster
    and split one reward, exactly like duplicate fingerprints.
    """
    base = task_bound(subs)
    parent = {s.miner.uid: s.miner.uid for s in subs}

    def find(uid: int) -> int:
        while parent[uid] != uid:
            parent[uid] = parent[parent[uid]]
            uid = parent[uid]
        return uid

    for i, a in enumerate(subs):
        for b in subs[i + 1:]:
            if abs(a.answer - b.answer) <= CORRELATION_EPSILON:
                parent[find(a.miner.uid)] = find(b.miner.uid)
    cluster_size = Counter(find(s.miner.uid) for s in subs)
    raw = {
        s.miner.uid: base[s.miner.uid] / cluster_size[find(s.miner.uid)]
        for s in subs
    }
    return _normalize(raw)


TRACKER_MIN_EPOCHS = 12
TRACKER_CORRELATION = 0.9


class _ResidualTracker:
    """Cross-epoch residual correlation: the decorrelation frontier.

    A noise-injecting source breaks within-epoch answer clustering, but
    every buyer still tracks the SOURCE miner's residual (answer minus
    epoch median) epoch after epoch. Independent miners' residuals are
    uncorrelated; buyers' residuals correlate with the source. After a
    warm-up window, miners whose residual series correlate above the
    threshold split one reward. Stateful by design — validators see
    history, and so does this defense. reset() runs per scenario.
    """

    def __init__(self) -> None:
        self.history: dict[int, list[float]] = {}

    def reset(self) -> None:
        self.history = {}

    def __call__(self, subs: list[Submission]) -> dict[int, float]:
        base = correlation(subs)
        median = statistics.median(s.answer for s in subs)
        for s in subs:
            self.history.setdefault(s.miner.uid, []).append(s.answer - median)
        epochs_seen = min((len(v) for v in self.history.values()), default=0)
        if epochs_seen < TRACKER_MIN_EPOCHS:
            return base
        parent = {s.miner.uid: s.miner.uid for s in subs}

        def find(uid: int) -> int:
            while parent[uid] != uid:
                parent[uid] = parent[parent[uid]]
                uid = parent[uid]
            return uid

        def pearson(a: list[float], b: list[float]) -> float:
            n = min(len(a), len(b))
            a, b = a[-n:], b[-n:]
            ma, mb = statistics.fmean(a), statistics.fmean(b)
            num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
            den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
            return num / den if den > 0 else 0.0

        uids = [s.miner.uid for s in subs]
        for i, uid_a in enumerate(uids):
            for uid_b in uids[i + 1:]:
                if pearson(self.history[uid_a], self.history[uid_b]) > TRACKER_CORRELATION:
                    parent[find(uid_a)] = find(uid_b)
        cluster_size = Counter(find(uid) for uid in uids)
        raw = {uid: base[uid] / cluster_size[find(uid)] for uid in uids}
        return _normalize(raw)


tracker = _ResidualTracker()


ECHO_MIN_EPOCHS = 20
ECHO_RMS_THRESHOLD = 0.055


class _EchoTracker:
    """Cross-epoch pairwise distance: the noise frontier, answered.

    A noise-injecting source breaks within-epoch clustering and median
    residuals are contaminated by the buyers themselves. What noise
    cannot hide is distance: each buyer stays within noise-sigma of the
    source epoch after epoch, while independent miners solving the same
    task drift apart by their combined skill variance. Miners whose
    answers stay within ECHO_RMS_THRESHOLD RMS of each other across the
    warm-up window form one echo cluster and split one reward. The
    source is clustered too; that is the price, and it is small next to
    paying three buyers for one miner's work. A source that raises its
    noise sigma past the threshold pays for it in answer quality.
    Stateful by design; reset() runs per scenario.
    """

    def __init__(self) -> None:
        self.history: dict[int, list[float]] = {}

    def reset(self) -> None:
        self.history = {}

    def __call__(self, subs: list[Submission]) -> dict[int, float]:
        base = correlation(subs)
        for s in subs:
            self.history.setdefault(s.miner.uid, []).append(s.answer)
        epochs_seen = min((len(v) for v in self.history.values()), default=0)
        if epochs_seen < ECHO_MIN_EPOCHS:
            return base
        parent = {s.miner.uid: s.miner.uid for s in subs}

        def find(uid: int) -> int:
            while parent[uid] != uid:
                parent[uid] = parent[parent[uid]]
                uid = parent[uid]
            return uid

        uids = [s.miner.uid for s in subs]
        for i, uid_a in enumerate(uids):
            for uid_b in uids[i + 1:]:
                ha, hb = self.history[uid_a], self.history[uid_b]
                n = min(len(ha), len(hb))
                rms = math.sqrt(
                    sum((ha[-n:][k] - hb[-n:][k]) ** 2 for k in range(n)) / n)
                if rms < ECHO_RMS_THRESHOLD:
                    parent[find(uid_a)] = find(uid_b)
        cluster_size = Counter(find(uid) for uid in uids)
        raw = {uid: base[uid] / cluster_size[find(uid)] for uid in uids}
        return _normalize(raw)


echo = _EchoTracker()


MECHANISMS = {
    "naive": naive_consensus,
    "robust": robust_gold,
    "commit_reveal": commit_reveal,
    "canary": canary,
    "task_bound": task_bound,
    "correlation": correlation,
    "tracker": tracker,
    "echo": echo,
}

MECHANISM_DESCRIPTIONS = {
    "naive": "Closeness to median consensus + speed bonus (the common first draft)",
    "robust": "Hidden gold-task quality, duplicate-cluster reward split, freshness decay",
    "commit_reveal": "Robust scoring x commit-reveal provenance (late/forged commitments unpaid)",
    "canary": "Commit-reveal + personalized task canaries (leaked payloads echo the source)",
    "task_bound": "Canary bound into a per-miner task variant (stripped labels still solve the wrong variant)",
    "correlation": "Task binding + correlated-work cluster split (transformed copies still cluster)",
    "tracker": "Correlation + cross-epoch residual tracking (decorrelated buyers still track the source)",
    "echo": "Correlation + cross-epoch echo distance (noise buyers stay within sigma of the source)",
}
