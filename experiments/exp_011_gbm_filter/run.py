"""
Step 1 conclusion: re-run the classifier-filter head-to-head with GBM.

Same wider grid as exp_007: (b_2, b_4, c_1, c_3, c_5) in {-2..2}^5 = 3125
candidates. Score them all with the trained GBM. Verify top-K vs uniform
random K. Compare to the MLP run.

Reference (from exp_007):
  uniform-random K=200          66 / 200    66 unique     rate 0.33
  MLP-top K=200                108 / 200   100 unique     rate 0.54   1.64x lift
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
GBM_PATH = ROOT / "experiments" / "exp_010_gbm_train" / "model.joblib"
N = 8
GRID = list(range(-2, 3))
K = 200
SEED = 0


def main() -> None:
    print(f"Loading GBM from {GBM_PATH} ...")
    artefacts = joblib.load(GBM_PATH)
    model = artefacts["model"]
    poly = artefacts["poly"]

    grid = list(product(GRID, repeat=5))
    print(f"Grid size: {len(grid)}")

    X = np.array(grid, dtype=np.float32)
    Xt = poly.transform(X)
    proba = model.predict_proba(Xt)[:, 1]
    print(f"GBM scores: min {proba.min():.3f}  max {proba.max():.3f}  "
          f"mean {proba.mean():.3f}")

    # Top-K
    top_idx = np.argsort(-proba)[:K]
    arm_top = [grid[i] for i in top_idx]

    # Uniform random K (same seed as exp_007 for direct comparability)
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
                g, _f = make_pseudo_involution(
                    {2: int(b2), 4: int(b4)},
                    N=N,
                    odd_c_values=(int(c1), int(c3), int(c5)),
                )
            except Exception:  # noqa: BLE001
                continue
            if is_integer_polynomial(g, N):
                n_int += 1
                unique.add(coefficient_tuple(g, N))
        elapsed = time.time() - start
        return {
            "label": label,
            "K": K,
            "integer_g_hits": n_int,
            "hit_rate": n_int / K,
            "unique_sequences": len(unique),
            "elapsed_seconds": round(elapsed, 1),
        }

    summary_top = evaluate(arm_top, "GBM-top-K")
    summary_rand = evaluate(arm_rand, "uniform-random-K")
    print(f"  GBM-top:        {summary_top['integer_g_hits']:>4}/{K}  "
          f"unique {summary_top['unique_sequences']:>3}  rate {summary_top['hit_rate']:.2f}")
    print(f"  uniform-random: {summary_rand['integer_g_hits']:>4}/{K}  "
          f"unique {summary_rand['unique_sequences']:>3}  rate {summary_rand['hit_rate']:.2f}")

    lift_hit = summary_top["hit_rate"] / max(summary_rand["hit_rate"], 1e-9)
    lift_unique = summary_top["unique_sequences"] / max(summary_rand["unique_sequences"], 1)

    # Comparison vs MLP (exp_007)
    mlp_path = ROOT / "experiments/exp_007_classifier_filter/results.json"
    mlp_summary = None
    if mlp_path.exists():
        mlp_summary = json.loads(mlp_path.read_text())["classifier_top_K"]

    print()
    print("=" * 70)
    print(f"  {'arm':<32}  {'hits':>6} {'unique':>6} {'rate':>6} {'lift':>6}")
    print("-" * 70)
    print(f"  {'uniform random K=200':<32}  {summary_rand['integer_g_hits']:>6} "
          f"{summary_rand['unique_sequences']:>6} {summary_rand['hit_rate']:>6.2f} "
          f"{1.0:>6.2f}")
    if mlp_summary:
        print(f"  {'MLP-top K=200 (exp_007)':<32}  {mlp_summary['integer_g_hits']:>6} "
              f"{mlp_summary['unique_sequences']:>6} {mlp_summary['hit_rate']:>6.2f} "
              f"{mlp_summary['hit_rate']/max(summary_rand['hit_rate'], 1e-9):>6.2f}")
    print(f"  {'GBM-top K=200 (this run)':<32}  {summary_top['integer_g_hits']:>6} "
          f"{summary_top['unique_sequences']:>6} {summary_top['hit_rate']:>6.2f} "
          f"{lift_hit:>6.2f}")
    print("=" * 70)

    out = {
        "config": {"N": N, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid), "K": K, "seed": SEED},
        "GBM_top_K": summary_top,
        "uniform_random_K": summary_rand,
        "hit_rate_lift_over_random": lift_hit,
        "unique_sequence_lift_over_random": lift_unique,
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
