"""
Phase 2D follow-up --- does the active-learned GBM beat the baseline GBM
on the production filter task?

Same setup as exp_011: grid {-2..2}^5 = 3125 candidates, score with
classifier, verify top K = 200, compare to uniform random K = 200.

We have already established:
  uniform random K=200       66 hits   66 unique   rate 0.33   lift 1.00
  baseline GBM K=200        164 hits  142 unique   rate 0.82   lift 2.48
  (seed-trained on 1024 samples)

This run uses the active-learned GBM (trained on 2024 samples).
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
GBM_PATH = ROOT / "experiments/exp_014_active_learning/model.joblib"
N = 8
GRID = list(range(-2, 3))
K = 200
SEED = 0


def main() -> None:
    print(f"Loading active-learned GBM from {GBM_PATH} ...")
    art = joblib.load(GBM_PATH)
    model, poly = art["model"], art["poly"]

    grid = list(product(GRID, repeat=5))
    print(f"Grid size: {len(grid)}")

    X = np.array(grid, dtype=np.float32)
    proba = model.predict_proba(poly.transform(X))[:, 1]
    print(f"Active-learned GBM scores: min {proba.min():.3f}  max {proba.max():.3f}  "
          f"mean {proba.mean():.3f}")

    top_idx = np.argsort(-proba)[:K]
    arm_top = [grid[i] for i in top_idx]
    random.seed(SEED)
    rand_idx = random.sample(range(len(grid)), K)
    arm_rand = [grid[i] for i in rand_idx]

    def evaluate(arm, label):
        print(f"\nVerifying {label} (K = {K}) ...")
        start = time.time()
        n_int, unique = 0, set()
        for params in arm:
            b2, b4, c1, c3, c5 = params
            try:
                g, _ = make_pseudo_involution({2: int(b2), 4: int(b4)}, N=N,
                                              odd_c_values=(int(c1), int(c3), int(c5)))
            except Exception:  # noqa: BLE001
                continue
            if is_integer_polynomial(g, N):
                n_int += 1
                unique.add(coefficient_tuple(g, N))
        elapsed = time.time() - start
        return {
            "label": label, "K": K,
            "integer_g_hits": n_int, "hit_rate": n_int / K,
            "unique_sequences": len(unique),
            "elapsed_seconds": round(elapsed, 1),
        }

    summary_top = evaluate(arm_top, "AL-GBM-top-K")
    summary_rand = evaluate(arm_rand, "uniform-random-K")
    print(f"\n  AL-GBM-top:     {summary_top['integer_g_hits']:>4}/{K}  "
          f"unique {summary_top['unique_sequences']:>3}  rate {summary_top['hit_rate']:.2f}")
    print(f"  uniform-random: {summary_rand['integer_g_hits']:>4}/{K}  "
          f"unique {summary_rand['unique_sequences']:>3}  rate {summary_rand['hit_rate']:.2f}")

    lift_hit = summary_top["hit_rate"] / max(summary_rand["hit_rate"], 1e-9)
    lift_unique = summary_top["unique_sequences"] / max(summary_rand["unique_sequences"], 1)

    print()
    print("=" * 70)
    print(f"  {'arm':<32}  {'hits':>6} {'unique':>6} {'rate':>6} {'lift':>6}")
    print("-" * 70)
    print(f"  {'uniform random K=200':<32}  {66:>6} {66:>6} {0.33:>6.2f} {1.0:>6.2f}")
    print(f"  {'MLP-top K=200 (exp_007)':<32}  {108:>6} {100:>6} {0.54:>6.2f} {1.64:>6.2f}")
    print(f"  {'baseline GBM-top K=200 (exp_011)':<32}  {164:>6} {142:>6} {0.82:>6.2f} {2.48:>6.2f}")
    print(f"  {'AL-GBM-top K=200 (this run)':<32}  {summary_top['integer_g_hits']:>6} "
          f"{summary_top['unique_sequences']:>6} {summary_top['hit_rate']:>6.2f} "
          f"{lift_hit:>6.2f}")
    print("=" * 70)

    out = {
        "config": {"N": N, "K": K, "seed": SEED, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid)},
        "AL_GBM_top_K": summary_top,
        "uniform_random_K": summary_rand,
        "hit_rate_lift": lift_hit,
        "unique_sequence_lift": lift_unique,
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
