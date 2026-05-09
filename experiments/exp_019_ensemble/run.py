"""
Ensemble of all GBM variants on the {-3..3}^5 test grid.

Hypothesis: distribution-shift effects (where bigger-data models
underperform on OOD) may average out across an ensemble of models
trained on different ranges. We average the predicted probabilities
of five GBMs and verify the top-K by ensemble score.

Members:
  deg2 small (1024)            -- exp_010
  deg3 small (1024)            -- exp_016
  deg2 big   (3125)            -- exp_017/deg2_big
  deg3 big   (3125)            -- exp_017/deg3_big
  AL-GBM     (2024 augmented)  -- exp_014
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
    "deg2_small_1024": ROOT / "experiments/exp_010_gbm_train/model.joblib",
    "deg3_small_1024": ROOT / "experiments/exp_016_gbm_deg3_small/model.joblib",
    "deg2_big_3125":   ROOT / "experiments/exp_017_gbm_deg3_big/deg2_big/model.joblib",
    "deg3_big_3125":   ROOT / "experiments/exp_017_gbm_deg3_big/deg3_big/model.joblib",
    "al_gbm":          ROOT / "experiments/exp_014_active_learning/model.joblib",
}


def verify(arm, label):
    print(f"\nVerifying {label} (K = {len(arm)}) ...")
    start = time.time()
    n_int = 0
    unique = set()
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
    return {
        "label": label, "K": len(arm),
        "integer_g_hits": n_int, "hit_rate": n_int / max(len(arm), 1),
        "unique_sequences": len(unique),
        "elapsed_seconds": round(elapsed, 1),
    }


def main() -> None:
    grid = list(product(GRID, repeat=5))
    print(f"Test grid: {{-3..3}}^5 = {len(grid)} candidates")
    X = np.array(grid, dtype=np.float32)

    # uniform random baseline
    random.seed(SEED)
    rand_idx = random.sample(range(len(grid)), K)
    summaries: dict = {"uniform_random": verify([grid[i] for i in rand_idx],
                                                "uniform-random")}

    # Score every model
    proba_per_model: dict[str, np.ndarray] = {}
    for label, mp in MODEL_PATHS.items():
        if not mp.exists():
            print(f"  skipping {label}: {mp} missing")
            continue
        art = joblib.load(mp)
        proba = art["model"].predict_proba(art["poly"].transform(X))[:, 1]
        proba_per_model[label] = proba
        print(f"  {label:22s}  scored, mean P {proba.mean():.3f}")

    # Mean-of-probabilities ensemble
    if proba_per_model:
        proba_stack = np.stack(list(proba_per_model.values()), axis=0)
        proba_mean = proba_stack.mean(axis=0)
        print(f"\n  ensemble (mean of {len(proba_per_model)} models): "
              f"mean P {proba_mean.mean():.3f}  range [{proba_mean.min():.3f}, "
              f"{proba_mean.max():.3f}]")

        top_idx = np.argsort(-proba_mean)[:K]
        arm_top = [grid[i] for i in top_idx]
        summaries["ensemble_mean"] = verify(arm_top, "ensemble-mean-top-K")

    # Print summary
    rand = summaries["uniform_random"]
    print()
    print("=" * 80)
    print(f"  {'arm':<32}  {'hits':>6} {'unique':>6} {'rate':>6} {'lift':>6}")
    print("-" * 80)
    print(f"  {'uniform random K=500':<32}  {rand['integer_g_hits']:>6} "
          f"{rand['unique_sequences']:>6} {rand['hit_rate']:>6.2f}   1.00")
    # also print individual model results from exp_018 if available
    prev = ROOT / "experiments/exp_018_gbm_deg3_filter/results.json"
    if prev.exists():
        prev_data = json.loads(prev.read_text())["summaries"]
        for k in ("deg2_small_1024", "deg3_small_1024",
                  "deg2_big_3125", "deg3_big_3125"):
            if k in prev_data:
                s = prev_data[k]
                lift = s["hit_rate"] / max(rand["hit_rate"], 1e-9)
                print(f"  {k:<32}  {s['integer_g_hits']:>6} "
                      f"{s['unique_sequences']:>6} {s['hit_rate']:>6.2f} "
                      f"{lift:>6.2f}")
    if "ensemble_mean" in summaries:
        s = summaries["ensemble_mean"]
        lift = s["hit_rate"] / max(rand["hit_rate"], 1e-9)
        print(f"  {'ensemble mean (5 models)':<32}  {s['integer_g_hits']:>6} "
              f"{s['unique_sequences']:>6} {s['hit_rate']:>6.2f} "
              f"{lift:>6.2f}")
    print("=" * 80)

    out = {
        "config": {"N": N, "K": K, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid), "seed": SEED,
                   "members": list(proba_per_model.keys())},
        "summaries": summaries,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {EXP_DIR / 'results.json'}")


if __name__ == "__main__":
    main()
