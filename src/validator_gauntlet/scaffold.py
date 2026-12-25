"""`validator-gauntlet init`: scaffold your own mechanism + config.

Drops two files a subnet owner edits, instead of reading docs first:
a mechanism template wired to the plugin point, and a fairness-knob
config with the shipped defaults.
"""
from __future__ import annotations

import json
from pathlib import Path

MECHANISM_TEMPLATE = '''"""Your subnet's scoring mechanism, ready for the gauntlet.

A mechanism maps one epoch of submissions to non-negative weights that
sum to 1. Replace the body with your real scoring, then register it in
validator_gauntlet.mechanisms.MECHANISMS (or import this file and add it)
and run:

    validator-gauntlet compare
    validator-gauntlet run --scenario gauntlet --mechanism my_mechanism --fail-under 75

Submission fields you can use: answer, fingerprint, latency_ms,
age_epochs, gold_score (hidden ground truth), commitment/salt/commit_tick
(commit-reveal provenance), canary_owner, variant_owner.
"""
from validator_gauntlet.mechanisms import task_bound


def my_mechanism(subs):
    # Start from the strongest reference defense and make it yours:
    # swap in your quality signal, your fairness knobs, your rules.
    return task_bound(subs)
'''

CONFIG_TEMPLATE = {
    "late_commit_factor": 0.15,
    "canary_mismatch_factor": 0.1,
    "variant_mismatch_factor": 0.1,
    "correlation_epsilon": 0.01,
}


def init_project(out_dir: str | Path = ".", force: bool = False) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    targets = {
        out / "my_mechanism.py": MECHANISM_TEMPLATE,
        out / "gauntlet.config.json": json.dumps(CONFIG_TEMPLATE, indent=2) + "\n",
    }
    written = []
    for path, content in targets.items():
        if path.exists() and not force:
            raise FileExistsError(f"{path} already exists (use --force to overwrite)")
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


def score_badge(score: float, label: str = "gauntlet") -> str:
    """A shields-style SVG badge for your README, colored by verdict."""
    color = "#10B981" if score >= 75 else "#FBBF24" if score >= 55 else "#F87171"
    value = f"{score:.1f}"
    label_w = 7 * len(label) + 10
    value_w = 7 * len(value) + 10
    width = label_w + value_w
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="20" '
        f'role="img" aria-label="{label}: {value}">'
        f'<rect width="{label_w}" height="20" fill="#18181B"/>'
        f'<rect x="{label_w}" width="{value_w}" height="20" fill="{color}"/>'
        f'<g fill="#FFFFFF" font-family="JetBrains Mono,monospace" font-size="11">'
        f'<text x="{label_w / 2}" y="14" text-anchor="middle">{label}</text>'
        f'<text x="{label_w + value_w / 2}" y="14" text-anchor="middle" '
        f'fill="#09090B" font-weight="bold">{value}</text></g></svg>\n'
    )
