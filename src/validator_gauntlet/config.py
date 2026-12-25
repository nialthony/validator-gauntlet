"""Tune defense parameters from a JSON config file, no code edits.

Every defense knob is a fairness tradeoff a subnet owner should set
deliberately: how hard to punish late commits, canary/variant mismatch,
and how tight answers must cluster before they count as correlated work.

    {
      "late_commit_factor": 0.15,
      "canary_mismatch_factor": 0.1,
      "variant_mismatch_factor": 0.1,
      "correlation_epsilon": 0.01
    }

Unknown keys are rejected so a typo cannot silently keep a default.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import commit, mechanisms

_KNOBS = {
    "late_commit_factor": (commit, "LATE_COMMIT_FACTOR"),
    "canary_mismatch_factor": (mechanisms, "CANARY_MISMATCH_FACTOR"),
    "variant_mismatch_factor": (mechanisms, "VARIANT_MISMATCH_FACTOR"),
    "correlation_epsilon": (mechanisms, "CORRELATION_EPSILON"),
}


def apply_config(path: str | Path) -> dict[str, float]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    unknown = sorted(set(data) - set(_KNOBS))
    if unknown:
        raise ValueError(
            f"unknown config keys {unknown}; choose from {sorted(_KNOBS)}")
    applied: dict[str, float] = {}
    for key, value in data.items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise ValueError(f"config {key!r} must be a number")
        module, attr = _KNOBS[key]
        setattr(module, attr, float(value))
        applied[key] = float(value)
    return applied
