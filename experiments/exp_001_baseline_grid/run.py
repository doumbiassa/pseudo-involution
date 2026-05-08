"""
Phase 1 baseline grid search.

Sweep two even-Phi parameters and two odd-h parameters, each over the
small integer grid {-2, -1, 0, 1, 2}. Score each candidate by:

    - oracle pass (sanity check; should always pass)
    - integer g coefficients
    - integer f coefficients
    - leftmost column of g (the OEIS lookup target)

Save aggregate stats and the unique integer-g witnesses to results.json.

Run from the project root with the venv activated:

    python experiments/exp_001_baseline_grid/run.py
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

from psinv.search.grid import grid_search

EXP_DIR = Path(__file__).parent
N = 8
EVEN_GRID = [-2, -1, 0, 1, 2]
ODD_GRID = [-2, -1, 0, 1, 2]
NUM_EVEN = 2
NUM_ODD = 2


def main() -> None:
    print(f"Grid: even={EVEN_GRID} (x{NUM_EVEN}), odd={ODD_GRID} (x{NUM_ODD}), N={N}")
    print(f"Total candidates: {len(EVEN_GRID)**NUM_EVEN * len(ODD_GRID)**NUM_ODD}")
    print()

    start = time.time()
    results = []
    for i, hit in enumerate(grid_search(
        even_grid=EVEN_GRID,
        odd_grid=ODD_GRID,
        num_even=NUM_EVEN,
        num_odd=NUM_ODD,
        N=N,
    )):
        results.append(hit)
        if (i + 1) % 50 == 0:
            print(f"  {i+1} candidates processed ({time.time() - start:.1f}s elapsed)")
    elapsed = time.time() - start
    print(f"\nDone: {len(results)} candidates in {elapsed:.1f}s "
          f"({elapsed / max(len(results), 1):.2f}s per candidate)\n")

    # ---------- aggregate stats ----------
    total = len(results)
    oracle_pass = sum(1 for r in results if r["oracle_passes"])
    integer_g = sum(1 for r in results if r["integer_g"])
    integer_f = sum(1 for r in results if r["integer_f"])
    both_integer = sum(1 for r in results if r["integer_g"] and r["integer_f"])

    print("Stats:")
    print(f"  oracle passes:      {oracle_pass:4d} / {total}")
    print(f"  integer g coeffs:   {integer_g:4d} / {total}")
    print(f"  integer f coeffs:   {integer_f:4d} / {total}")
    print(f"  both integer:       {both_integer:4d} / {total}")

    # ---------- unique integer-g leftmost columns ----------
    by_leftmost = defaultdict(list)
    for r in results:
        if r["integer_g"]:
            by_leftmost[r["leftmost_g"]].append(r)

    print(f"\nUnique integer-g leftmost columns: {len(by_leftmost)}")
    print("Top 12 by frequency (the column, then how many parameter choices give it):")
    for col, hits in sorted(by_leftmost.items(), key=lambda x: -len(x[1]))[:12]:
        print(f"  {tuple(int(c) for c in col)}   ({len(hits)} parameter choices)")

    # ---------- save artifacts ----------
    output = {
        "config": {
            "N": N,
            "even_grid": EVEN_GRID,
            "odd_grid": ODD_GRID,
            "num_even": NUM_EVEN,
            "num_odd": NUM_ODD,
        },
        "stats": {
            "total": total,
            "oracle_passes": oracle_pass,
            "integer_g": integer_g,
            "integer_f": integer_f,
            "both_integer": both_integer,
            "unique_integer_g_leftmost": len(by_leftmost),
            "elapsed_seconds": round(elapsed, 2),
        },
        "unique_integer_g": [
            {
                "leftmost_g": [str(c) for c in col],
                "count": len(hits),
                "first_witness": {
                    "even_params": hits[0]["even_params"],
                    "odd_h": [str(x) for x in hits[0]["odd_h"]],
                    "first_f": [str(x) for x in hits[0]["first_f"]],
                    "integer_f": hits[0]["integer_f"],
                },
            }
            for col, hits in sorted(by_leftmost.items(), key=lambda x: -len(x[1]))
        ],
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(output, indent=2, default=str))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
