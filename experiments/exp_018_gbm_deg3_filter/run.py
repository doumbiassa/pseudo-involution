"""
Filter-test the four GBM variants on the {-3..3}^5 grid (16807 candidates).

Why {-3..3}^5 instead of {-2..2}^5? The bigger training set v2
({-2..2}^5) is now SAME as the previous test grid; using it again
would leak training into test. Move the test grid to {-3..3}^5 so
the values -3 and 3 are out-of-distribution for v2-trained models.

Variants compared:
  uniform random (baseline)
  deg=2 small (1024)   -- exp_011 baseline (already published in
                          exp_012 at this same wider grid: lift 1.92x)
  deg=3 small (1024)   -- this paper's exp_016
  deg=2 big   (3125)   -- exp_017/deg2_big
  deg=3 big   (3125)   -- exp_017/deg3_big

We pick K = 500 to match exp_012 (33x compute saving vs full grid).
"""
from __future__ import annotations

import json
import random
import time
from itertools import product
from pathlib import Path

import joblib
import numpy as np

from psinv import make_pseudo_involution
from psinv.search.grid import coefficient_tuple, is_integer_polynomial

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
N = 8
GRID = list(range(-3, 4))
K = 500
SEED = 0


MODEL_PATHS = {
    "deg2_small_1024":
        ROOT / "experiments/exp_010_gbm_train/model.joblib",
    "deg3_small_1024":
        ROOT / "experiments/exp_016_gbm_deg3_small/model.joblib",
    "deg2_big_3125":
        ROOT / "experiments/exp_017_gbm_deg3_big/deg2_big/model.joblib",
    "deg3_big_3125":
        ROOT / "experiments/exp_017_gbm_deg3_big/deg3_big/model.joblib",
}


def verify(arm, label, N=N):
    print(f"\nVerifying {label} (K = {len(arm)}) ...")
    start = time.time()
    n_int, unique = 0, set()
    for params in arm:
        b2, b4, c1, c3, c5 = params
        try:
            g, _ = make_pseudo_involution(
                {2: int(b2), 4: int(b4)}, N=N,
                odd_c_values=(int(c1), int(c3), int(c5)),
            )
        except Exception:  # noqa: BLE001
            continue
        if is_integer_polynomial(g, N):
            n_int += 1
            unique.add(coefficient_tuple(g, N))
    elapsed = time.time() - start
    return {"label": label, "K": len(arm),
            "integer_g_hits": n_int, "hit_rate": n_int / max(len(arm), 1),
            "unique_sequences": len(unique),
            "elapsed_seconds": round(elapsed, 1)}


def main() -> None:
    grid = list(product(GRID, repeat=5))
    print(f"Test grid: {{-3..3}}^5 = {len(grid)} candidates")
    X = np.array(grid, dtype=np.float32)

    # uniform random baseline
    random.seed(SEED)
    rand_idx = random.sample(range(len(grid)), K)
    arm_rand = [grid[i] for i in rand_idx]
    summaries = {"uniform_random": verify(arm_rand, "uniform-random")}

    # each model
    for label, mp in MODEL_PATHS.items():
        if not mp.exists():
            print(f"  skipping {label}: {mp} not found")
            continue
        art = joblib.load(mp)
        proba = art["model"].predict_proba(art["poly"].transform(X))[:, 1]
        top_idx = np.argsort(-proba)[:K]
        arm_top = [grid[i] for i in top_idx]
        summaries[label] = verify(arm_top, label)

    # comparison table
    rand = summaries["uniform_random"]
    print()
    print("=" * 80)
    print(f"  {'arm':<28}  {'hits':>6} {'unique':>6} {'rate':>6} {'lift':>6}")
    print("-" * 80)
    print(f"  {'uniform random K=500':<28}  {rand['integer_g_hits']:>6} "
          f"{rand['unique_sequences']:>6} {rand['hit_rate']:>6.2f}   1.00")
    for label in ("deg2_small_1024", "deg3_small_1024",
                  "deg2_big_3125", "deg3_big_3125"):
        if label not in summaries:
            continue
        s = summaries[label]
        lift = s["hit_rate"] / max(rand["hit_rate"], 1e-9)
        print(f"  {label:<28}  {s['integer_g_hits']:>6} "
              f"{s['unique_sequences']:>6} {s['hit_rate']:>6.2f} "
              f"{lift:>6.2f}")
    print("=" * 80)
    print(f"\nVerification compute saving: {len(grid) // K}x "
          f"(verifying {K} of {len(grid)} candidates).")

    out = {
        "config": {"N": N, "K": K, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid), "seed": SEED},
        "summaries": summaries,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {EXP_DIR / 'results.json'}")


if __name__ == "__main__":
    main()
