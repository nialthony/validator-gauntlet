from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .engine import run_all, run_scenario
from .mechanisms import MECHANISMS
from .report import render_html, render_json, render_markdown
from .scenarios import SCENARIOS


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="validator-gauntlet",
        description="Stress-test a Bittensor incentive mechanism against gaming miners.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run one scenario against one mechanism")
    run.add_argument("--scenario", choices=sorted(SCENARIOS), default="gauntlet")
    run.add_argument("--mechanism", choices=sorted(MECHANISMS), default="robust")
    run.add_argument("--epochs", type=int, default=200)
    run.add_argument("--seed", type=int, default=42)

    compare = sub.add_parser("compare", help="run every scenario x mechanism and write reports")
    compare.add_argument("--epochs", type=int, default=200)
    compare.add_argument("--seed", type=int, default=42)
    compare.add_argument("--out-dir", default="report")

    args = parser.parse_args(argv)

    if args.command == "run":
        r = run_scenario(args.scenario, args.mechanism, epochs=args.epochs, seed=args.seed)
        print(f"{r.scenario} vs {r.mechanism}: score {r.score:.1f} ({r.verdict})")
        print(f"  honest share    {r.honest_share:.1%}")
        print(f"  attacker share  {r.attacker_share:.1%}")
        print(f"  attacker #1     {r.attacker_top1_rate:.1%} of epochs")
        for arch, share in sorted(r.share_by_archetype.items()):
            print(f"  {arch:<10} {share:.1%}")
        return 0

    results = run_all(epochs=args.epochs, seed=args.seed)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.md").write_text(render_markdown(results), encoding="utf-8")
    (out / "report.json").write_text(render_json(results), encoding="utf-8")
    (out / "report.html").write_text(render_html(results), encoding="utf-8")
    for r in results:
        print(f"{r.scenario:<10} {r.mechanism:<7} score {r.score:5.1f} {r.verdict:<4} "
              f"honest {r.honest_share:.1%}")
    print(f"\nReports written to {out}/report.{{md,json,html}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
