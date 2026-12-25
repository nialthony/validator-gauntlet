from __future__ import annotations

import html
import json

from .engine import RunResult
from .mechanisms import MECHANISM_DESCRIPTIONS
from .scenarios import SCENARIOS


def render_markdown(results: list[RunResult]) -> str:
    lines = [
        "# Validator Gauntlet report",
        "",
        "Attack your subnet before miners do. Keep the honest paid.",
        "",
        "| Scenario | Mechanism | Score | Verdict | Honest share | Attacker share | Attacker #1 rate |",
        "|---|---|---:|---|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r.scenario} | {r.mechanism} | {r.score:.1f} | {r.verdict} | "
            f"{r.honest_share:.1%} | {r.attacker_share:.1%} | {r.attacker_top1_rate:.1%} |"
        )
    lines += ["", "## What each attack does", ""]
    for name, desc in SCENARIOS.items():
        lines.append(f"- **{name}** — {desc}")
    lines += ["", "## Mechanisms compared", ""]
    for name, desc in MECHANISM_DESCRIPTIONS.items():
        lines.append(f"- **{name}** — {desc}")
    lines += [
        "",
        "Score = 70% honest reward share + 30% honest top-rank rate, over seeded epochs.",
        "Same seed, same numbers: re-run the command and you get this report.",
        "",
    ]
    return "\n".join(lines)


def render_json(results: list[RunResult]) -> str:
    return json.dumps([r.to_dict() for r in results], indent=2) + "\n"


def render_html(results: list[RunResult]) -> str:
    """Single-file report in the saved harvo design language:
    ice ground, one cobalt commitment field, coral only for failure."""
    rows = []
    for r in results:
        verdict_cls = {"PASS": "pos", "WARN": "warn", "FAIL": "neg"}[r.verdict]
        rows.append(
            "<tr>"
            f"<td>{html.escape(r.scenario)}</td><td>{html.escape(r.mechanism)}</td>"
            f"<td class='num'>{r.score:.1f}</td>"
            f"<td><span class='chip {verdict_cls}'>{r.verdict}</span></td>"
            f"<td class='num'>{r.honest_share:.1%}</td>"
            f"<td class='num'>{r.attacker_share:.1%}</td>"
            f"<td class='num'>{r.attacker_top1_rate:.1%}</td></tr>"
        )
    best = max(results, key=lambda r: r.score)
    worst = min(results, key=lambda r: r.score)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#09090B">
<title>Validator Gauntlet report</title>
<style>
:root{{--bg:#09090B;--panel:#18181B;--tint:#18181B;--line:#27272A;--ink:#FFFFFF;
--muted:#D4D4D8;--cobalt:#10B981;--cobalt-tint:rgba(16,185,129,.14);--chip-pos:#10B981;
--coral:#F87171;--red:#F87171;--red-bg:rgba(248,113,113,.12);--red-ink:#F87171;
--amber:#FBBF24;--amber-bg:rgba(251,191,36,.12);
--shadow:0 1px 2px rgba(0,0,0,.4),0 12px 32px -16px rgba(16,185,129,.25)}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);
font-family:"Space Grotesk",system-ui,sans-serif;line-height:1.55}}
main{{max-width:1080px;margin:0 auto;padding:20px}}
.band{{background:var(--panel);border:1px solid var(--line);color:#fff;border-radius:36px;padding:40px;margin:12px 0 24px}}
.band h1{{font-size:clamp(36px,5vw,60px);line-height:.98;letter-spacing:-.04em;margin:0 0 12px;font-weight:900}}
.band p{{color:rgba(255,255,255,.86);font-size:19px;margin:0;max-width:640px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:0 0 24px}}
.card{{background:var(--panel);border-radius:24px;padding:22px;box-shadow:var(--shadow)}}
.label{{color:var(--muted);font-size:14px;font-weight:600}}
.big{{font-size:44px;font-weight:900;letter-spacing:-.03em;line-height:1.05}}
.big.loss{{color:var(--red)}}.note{{color:var(--muted);font-size:14px}}
table{{width:100%;border-collapse:collapse;background:var(--panel);border-radius:24px;
overflow:hidden;box-shadow:var(--shadow)}}
th,td{{text-align:left;padding:14px 16px;border-bottom:1px solid var(--line)}}
th{{color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.04em}}
td.num{{font-weight:800}}
.chip{{border-radius:999px;padding:3px 10px;font-size:13px;font-weight:700}}
.chip.pos{{background:var(--cobalt-tint);color:var(--chip-pos)}}
.chip.warn{{background:var(--amber-bg);color:var(--amber)}}
.chip.neg{{background:var(--red-bg);color:var(--red-ink)}}
footer{{color:var(--muted);font-size:14px;padding:20px 4px}}
@media(max-width:640px){{.band{{padding:28px 22px}}th,td{{padding:10px}}}}
</style></head><body><main>
<section class="band"><h1>Attack your subnet<br>before miners do.</h1>
<p>Keep the honest paid. Every score below is seeded and reproducible —
re-run the command, get the same report.</p></section>
<section class="grid">
<div class="card"><div class="label">Best mechanism score</div>
<div class="big">{best.score:.1f}</div>
<div class="note">{html.escape(best.mechanism)} vs {html.escape(best.scenario)}</div></div>
<div class="card"><div class="label">Worst mechanism score</div>
<div class="big loss">{worst.score:.1f}</div>
<div class="note">{html.escape(worst.mechanism)} vs {html.escape(worst.scenario)} — red means money leaking to attackers</div></div>
<div class="card"><div class="label">Attacks simulated</div>
<div class="big">{len(SCENARIOS)}</div>
<div class="note">copycat, Sybil, poison, stale, freeloader, insider, stripper, colluder, and all at once</div></div>
</section>
<table><thead><tr><th>Scenario</th><th>Mechanism</th><th>Score</th><th>Verdict</th>
<th>Honest share</th><th>Attacker share</th><th>Attacker #1</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<footer>Validator Gauntlet — built for the 2026 Bittensor Global Hackathon, Track 2.
Simulated miners, deterministic seeds, no wallet and no TAO required.</footer>
</main></body></html>
"""
