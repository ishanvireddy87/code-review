"""Run the learning-curve simulation from the terminal and save results.

    python scripts/run_simulation.py                 # uses keys from .env if present
    python scripts/run_simulation.py --demo          # no LLM, local memory
    python scripts/run_simulation.py --csv out.csv --plot curve.png
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reviewmemory.config import Settings  # noqa: E402
from reviewmemory.data.loader import load_pull_requests  # noqa: E402
from reviewmemory.memory import make_memory  # noqa: E402
from reviewmemory.simulator import run_simulation  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true", help="force demo mode (no LLM)")
    ap.add_argument("--local", action="store_true", help="use local memory even if Hindsight is configured")
    ap.add_argument("--no-baseline", action="store_true", help="skip the memory-off comparison")
    ap.add_argument("--csv", help="write results to this CSV file")
    ap.add_argument("--plot", help="save a learning-curve PNG (needs matplotlib)")
    args = ap.parse_args()

    settings = Settings.from_env()
    settings.force_demo = args.demo
    settings.run_baseline = not args.no_baseline
    if args.local:
        settings.hindsight_api_key = settings.hindsight_base_url = ""

    memory, warning = make_memory(settings)
    if warning:
        print("WARNING:", warning)
    print(f"memory={memory.kind}  reviewer={'groq' if settings.use_llm else 'demo'}\n")

    steps = run_simulation(load_pull_requests(), memory, settings)

    rows = [
        {
            "pr": s.index + 1,
            "title": s.title,
            "with_memory_pct": s.with_memory_rate,
            "without_memory_pct": s.baseline_rate,
            "comments_with_memory": len(s.results),
            "comments_without_memory": len(s.baseline) if s.baseline is not None else "",
        }
        for s in steps
    ]
    print(f"{'PR':<3} {'Title':<34} {'With mem':>9} {'No mem':>8} {'#cmts':>6}")
    for r in rows:
        print(f"{r['pr']:<3} {r['title'][:33]:<34} {str(r['with_memory_pct']):>9} {str(r['without_memory_pct']):>8} {r['comments_with_memory']:>6}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"\nSaved {args.csv}")

    if args.plot:
        try:
            import matplotlib

            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            sys.exit("Install matplotlib to use --plot")
        xs = [r["pr"] for r in rows]
        plt.figure(figsize=(7, 4))
        plt.plot(xs, [r["with_memory_pct"] for r in rows], "o-", label="With memory")
        if not args.no_baseline:
            plt.plot(xs, [r["without_memory_pct"] for r in rows], "o-", label="Without memory")
        plt.ylim(0, 105)
        plt.xlabel("Pull request")
        plt.ylabel("Comments accepted (%)")
        plt.title("ReviewMemory learning curve")
        plt.legend()
        plt.tight_layout()
        plt.savefig(args.plot, dpi=150)
        print(f"Saved {args.plot}")


if __name__ == "__main__":
    main()
