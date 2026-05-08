"""
Phase 1.6 — wider grid search using c-parameterisation.

The h-parameterisation in exp_001 only produced integer g when h_1 = 0,
which forces sparse sequences (mostly substring-matched OEIS coincidences).
The c-parameterisation samples odd c_n directly, so classical Riordan
arrays like Pascal (c_n = 1) sit on integer-c grid points and the search
can actually find them.

Sweep:
    even (b_2, b_4)        in {-1, 0, 1, 2}              -> 16 choices
    odd  (c_1, c_3, c_5)   in {-1, 0, 1, 2}              -> 64 choices
    N = 10  (slightly deeper than exp_001 to reduce OEIS false positives)

Total candidates: 1024.
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

from psinv.search.grid import grid_search

EXP_DIR = Path(__file__).parent
N = 10
EVEN_GRID = [-1, 0, 1, 2]
ODD_GRID = [-1, 0, 1, 2]
NUM_EVEN = 2
NUM_ODD = 3


def main() -> None:
    print(
        f"Grid (c-parameterisation): even={EVEN_GRID} (x{NUM_EVEN}), "
        f"odd_c={ODD_GRID} (x{NUM_ODD}), N={N}"
    )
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
        parameterise="c",
    )):
        results.append(hit)
        if (i + 1) % 100 == 0:
            print(f"  {i+1} candidates done  ({time.time() - start:.1f}s)")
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
    print(f"  oracle passes:      {oracle_pass:5d} / {total}")
    print(f"  integer g coeffs:   {integer_g:5d} / {total}")
    print(f"  integer f coeffs:   {integer_f:5d} / {total}")
    print(f"  both integer:       {both_integer:5d} / {total}")

    # ---------- group by leftmost-g column ----------
    by_leftmost = defaultdict(list)
    for r in results:
        if r["integer_g"]:
            by_leftmost[r["leftmost_g"]].append(r)

    print(f"\nUnique integer-g leftmost columns: {len(by_leftmost)}")
    print("\nTop 15 by parameter-choice frequency:")
    for col, hits in sorted(by_leftmost.items(), key=lambda x: -len(x[1]))[:15]:
        print(f"  {tuple(int(c) for c in col)}    ({len(hits)} parameter choices)")

    # ---------- save ----------
    output = {
        "config": {
            "N": N,
            "even_grid": EVEN_GRID,
            "odd_grid": ODD_GRID,
            "num_even": NUM_EVEN,
            "num_odd": NUM_ODD,
            "parameterise": "c",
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
                    "odd_c": [str(x) for x in hits[0]["odd_params"]],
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
