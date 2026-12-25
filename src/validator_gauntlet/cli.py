from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import mechanisms
from .config import apply_config
from .engine import run_all, run_scenario
from .mechanisms import MECHANISMS
from .brand import banner, use_color, verdict
from .scaffold import init_project, score_badge
from .snapshot import audit_snapshot, load_snapshot, render_audit
from .report import render_html, render_json, render_markdown
from .scenarios import SCENARIOS


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validator-gauntlet",
        description="Stress-test a Bittensor incentive mechanism against gaming miners.",
    )
    parser.add_argument("--no-banner", action="store_true", help="hide the logo banner")
    parser.add_argument("--no-color", action="store_true", help="disable ANSI color")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run one scenario against one mechanism")
    run.add_argument("--scenario", choices=sorted(SCENARIOS), default="gauntlet")
    run.add_argument("--mechanism", choices=sorted(MECHANISMS), default="robust")
    run.add_argument("--epochs", type=int, default=200)
    run.add_argument("--seed", type=int, default=42)
    run.add_argument("--config", help="JSON file tuning defense parameters")
    run.add_argument("--fail-under", type=float, metavar="SCORE",
                     help="exit 2 if the score is below SCORE (CI gate)")
    run.add_argument("--json", action="store_true", help="print the result as JSON")

    compare = sub.add_parser("compare", help="run every scenario x mechanism and write reports")
    compare.add_argument("--epochs", type=int, default=200)
    compare.add_argument("--seed", type=int, default=42)
    compare.add_argument("--out-dir", default="report")
    compare.add_argument("--config", help="JSON file tuning defense parameters")
    compare.add_argument("--fail-under", type=float, metavar="SCORE",
                         help="exit 2 if the best gauntlet score is below SCORE (CI gate)")

    snap = sub.add_parser("snapshot", help="audit a real subnet metagraph snapshot JSON")
    snap.add_argument("--file", required=True, help="snapshot JSON (uid + emission per miner)")
    snap.add_argument("--config", help="JSON file tuning defense parameters")
    snap.add_argument("--json", action="store_true", help="print the audit as JSON")

    init = sub.add_parser("init", help="scaffold your mechanism template + config")
    init.add_argument("--out-dir", default=".")
    init.add_argument("--force", action="store_true", help="overwrite existing files")

    board = sub.add_parser("leaderboard", help="rank mechanisms across every scenario")
    board.add_argument("--epochs", type=int, default=200)
    board.add_argument("--seed", type=int, default=42)
    board.add_argument("--config", help="JSON file tuning defense parameters")

    badge = sub.add_parser("badge", help="write an SVG score badge for your README")
    badge.add_argument("--mechanism", choices=sorted(MECHANISMS), default="task_bound")
    badge.add_argument("--epochs", type=int, default=200)
    badge.add_argument("--seed", type=int, default=42)
    badge.add_argument("--out", default="gauntlet-badge.svg")

    args = parser.parse_args(argv)

    color = use_color() and not args.no_color
    if not args.no_banner and sys.stdout.isatty() and not getattr(args, "json", False):
        print(banner(color=color))

    if args.command == "init":
        try:
            written = init_project(args.out_dir, force=args.force)
        except FileExistsError as exc:
            parser.error(str(exc))
        for path in written:
            print(f"created {path}")
        print("Next: edit my_mechanism.py, register it in MECHANISMS, run compare.")
        return 0

    if args.command == "badge":
        r = run_scenario("gauntlet", args.mechanism, epochs=args.epochs, seed=args.seed)
        Path(args.out).write_text(score_badge(r.score), encoding="utf-8")
        print(f"gauntlet vs {r.mechanism}: {r.score:.1f} ({r.verdict}) -> {args.out}")
        return 0

    if getattr(args, "config", None):
        try:
            applied = apply_config(args.config)
        except (OSError, ValueError) as exc:
            parser.error(f"config: {exc}")
        print(f"config applied: {applied}")

    if args.command == "snapshot":
        try:
            audit = audit_snapshot(load_snapshot(args.file),
                                   epsilon=mechanisms.CORRELATION_EPSILON)
        except (OSError, ValueError) as exc:
            parser.error(f"snapshot: {exc}")
        if args.json:
            import json
            print(json.dumps(audit.to_dict(), indent=2))
        else:
            print(render_audit(audit))
        return 0

    if args.command == "run":
        r = run_scenario(args.scenario, args.mechanism, epochs=args.epochs, seed=args.seed)
        if args.json:
            import json
            print(json.dumps(r.to_dict(), indent=2))
            if args.fail_under is not None and r.score < args.fail_under:
                return 2
            return 0
        print(f"{r.scenario} vs {r.mechanism}: score {r.score:.1f} ({verdict(r.verdict, color)})")
        print(f"  honest share    {r.honest_share:.1%}")
        print(f"  attacker share  {r.attacker_share:.1%}")
        print(f"  attacker #1     {r.attacker_top1_rate:.1%} of epochs")
        for arch, share in sorted(r.share_by_archetype.items()):
            print(f"  {arch:<10} {share:.1%}")
        if args.fail_under is not None and r.score < args.fail_under:
            print(f"FAIL: score {r.score:.1f} is under the {args.fail_under:.1f} gate")
            return 2
        return 0

    if args.command == "leaderboard":
        results = run_all(epochs=args.epochs, seed=args.seed)
        by_mech: dict[str, list] = {}
        for r in results:
            by_mech.setdefault(r.mechanism, []).append(r)
        rows = []
        for mech, rs in by_mech.items():
            gauntlet = next(r for r in rs if r.scenario == "gauntlet")
            avg = sum(r.score for r in rs) / len(rs)
            worst = min(rs, key=lambda r: r.score)
            rows.append((gauntlet.score, avg, mech, worst))
        print(f"{'mechanism':<14} {'gauntlet':>8} {'average':>8}  worst scenario")
        for g, avg, mech, worst in sorted(rows, reverse=True):
            print(f"{mech:<14} {g:8.1f} {avg:8.1f}  {worst.scenario} {worst.score:.1f}")
        return 0

    results = run_all(epochs=args.epochs, seed=args.seed)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(render_markdown(results), encoding="utf-8")
    (out / "report.json").write_text(render_json(results), encoding="utf-8")
    (out / "report.html").write_text(render_html(results), encoding="utf-8")
    for r in results:
        print(f"{r.scenario:<10} {r.mechanism:<13} score {r.score:5.1f} "
              f"{verdict(r.verdict, color):<4} honest {r.honest_share:.1%}")
    print(f"\nReports written to {out}/report.{{md,json,html}}")
    if args.fail_under is not None:
        best = max(r.score for r in results if r.scenario == "gauntlet")
        if best < args.fail_under:
            print(f"FAIL: best gauntlet score {best:.1f} is under the {args.fail_under:.1f} gate")
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
