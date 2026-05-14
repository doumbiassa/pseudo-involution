"""
exp_029 -- wide parallel search for pseudo-involutions on Vista.

Grid: (b_2, b_4) in {-5..5}^2  x  (c_1, c_3, c_5) in {-5..5}^3
     = 11^5 = 161,051 candidates.

Roughly 10x wider than exp_012 (7^5 = 16,807). Designed to be run on a
single Vista compute node with all 144 cores active. The work is
embarrassingly parallel: each grid point is verified independently.

Survival criterion
------------------
A candidate (g, f) survives if the oracle (Theorem 3.2) passes up to
order N. We do NOT require integer-g coefficients -- rationals are
admissible Riordan pseudo-involutions too, and many classical examples
sit on rational lattice points. We still record `integer_g` /
`integer_f` flags so downstream experiments (exp_030, exp_031) can
slice the survivor set if they want.

Outputs
-------
data/discoveries/exp_029_wide_search.json
    config + stats + list of survivors. Each survivor stores
    g and f coefficients as ["p", "q"] rational pairs.
"""
from __future__ import annotations

import json
import os
import time
from itertools import product
from multiprocessing import Pool
from pathlib import Path

import sympy as sp

from psinv import make_pseudo_involution
from psinv.oracle.verify import is_pseudo_involution
from psinv.search.grid import coefficient_tuple

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
OUT_JSON = ROOT / "data" / "discoveries" / "exp_029_wide_search.json"

N = 10
EVEN_GRID = list(range(-5, 6))   # {-5..5}
ODD_GRID = list(range(-5, 6))
NUM_EVEN = 2
NUM_ODD = 3

# Chunk size for the multiprocessing pool. Larger = less IPC overhead;
# smaller = better load balancing. 256 is a reasonable middle ground.
CHUNKSIZE = 256


def _enumerate_grid():
    """Yield (even_vals, odd_vals) tuples covering the whole grid."""
    for even_vals in product(EVEN_GRID, repeat=NUM_EVEN):
        for odd_vals in product(ODD_GRID, repeat=NUM_ODD):
            yield even_vals, odd_vals


def _coeff_to_pair(c):
    """Serialise a sympy coefficient to ['p', 'q'] for a rational, or
    str(c) for anything else (parametric residuals etc.)."""
    c = sp.nsimplify(sp.simplify(c), rational=True)
    if c.is_Rational:
        return [int(c.p), int(c.q)]
    return str(c)


def _classify_coeffs(coeffs) -> tuple[bool, bool, list]:
    """Return (is_integer, is_rational, serialised). is_rational implies
    every coefficient is a sympy Rational (or Integer)."""
    serialised = []
    all_int = True
    all_rat = True
    for c in coeffs:
        c = sp.nsimplify(sp.simplify(c), rational=True)
        if c.is_Rational:
            serialised.append([int(c.p), int(c.q)])
            if c.q != 1:
                all_int = False
        else:
            serialised.append(str(c))
            all_int = False
            all_rat = False
    return all_int, all_rat, serialised


def evaluate(point) -> dict | None:
    """Build (g, f), run the oracle, classify coefficients. Return a
    survivor dict (rational pseudo-involutions accepted) or None."""
    even_vals, odd_vals = point
    even_params = {2 * (i + 1): int(v) for i, v in enumerate(even_vals)}
    try:
        g, f = make_pseudo_involution(
            even_params, N=N, odd_c_values=tuple(int(v) for v in odd_vals),
        )
    except Exception:
        return None

    try:
        if not is_pseudo_involution(g, f, N=N):
            return None
    except Exception:
        return None

    g_coeffs = coefficient_tuple(g, N)
    f_coeffs = coefficient_tuple(f, N)
    g_int, g_rat, g_ser = _classify_coeffs(g_coeffs)
    f_int, f_rat, f_ser = _classify_coeffs(f_coeffs)

    # Skip survivors with non-rational coefficients (e.g. symbolic
    # residuals) -- those would explode the downstream pipeline.
    if not (g_rat and f_rat):
        return None

    return {
        "even_params": even_params,
        "odd_c_values": [int(v) for v in odd_vals],
        "integer_g": bool(g_int),
        "integer_f": bool(f_int),
        "leftmost_g": g_ser,    # list of [p, q] rationals
        "first_f": f_ser,
    }


def main():
    n_cpu = int(os.environ.get("SLURM_CPUS_ON_NODE", os.cpu_count() or 1))
    grid = list(_enumerate_grid())
    n_total = len(grid)
    print(f"Wide search: {n_total} candidates on {n_cpu} cores "
          f"(N={N}, even={EVEN_GRID}, odd={ODD_GRID})", flush=True)
    print("Survival = oracle passes; coefficients may be integer OR rational.",
          flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    survivors = []
    n_int = 0
    last_report = t0
    with Pool(processes=n_cpu) as pool:
        for i, result in enumerate(
            pool.imap_unordered(evaluate, grid, chunksize=CHUNKSIZE), 1
        ):
            if result is not None:
                survivors.append(result)
                if result["integer_g"]:
                    n_int += 1
            now = time.time()
            if now - last_report >= 30.0 or i == n_total:
                rate = i / (now - t0)
                eta = (n_total - i) / rate if rate > 0 else float("inf")
                print(f"  [{i}/{n_total}]  rational_survivors={len(survivors)}  "
                      f"integer_g={n_int}  rate={rate:.0f}/s  eta={eta:.0f}s",
                      flush=True)
                last_report = now

    elapsed = time.time() - t0
    summary = {
        "config": {
            "N": N,
            "even_grid": EVEN_GRID,
            "odd_grid": ODD_GRID,
            "num_even": NUM_EVEN,
            "num_odd": NUM_ODD,
            "total_candidates": n_total,
            "parameterise": "c",
            "survival_filter": "oracle_passes AND rational (integer OR fraction)",
        },
        "stats": {
            "n_survivors_rational": len(survivors),
            "n_survivors_integer_g": n_int,
            "survival_rate_rational": len(survivors) / n_total if n_total else 0.0,
            "survival_rate_integer": n_int / n_total if n_total else 0.0,
            "elapsed_seconds": round(elapsed, 1),
            "n_cores_used": n_cpu,
        },
        "survivors": survivors,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2))
    print(f"\nDone in {elapsed:.1f}s.")
    print(f"  rational survivors: {len(survivors)}")
    print(f"  integer-g subset:   {n_int}")
    print(f"  written to: {OUT_JSON}")


if __name__ == "__main__":
    main()
