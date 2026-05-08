"""
Wider sweep: GBM-filter over 7^5 = 16807 candidates, verify top-K.

Scaling argument
----------------
Grid: (b_2, b_4, c_1, c_3, c_5) in {-3, -2, -1, 0, 1, 2, 3}^5 = 16807 candidates.

Symbolic verification of all 16807 at ~0.5 s each would take ~2.5 hours.
Scoring with GBM is instant; we verify only the top-K.  We use K = 500
which costs ~4 minutes -- a 30x compute saving.

Comparison
----------
Same K = 500 verified by uniform-random sampling, for an honest baseline.
"""
from __future__ import annotations

import json
import random
import time
from collections import defaultdict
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
GRID = list(range(-3, 4))   # {-3, -2, -1, 0, 1, 2, 3}
K = 500
SEED = 0


def main() -> None:
    print(f"Loading GBM from {GBM_PATH} ...")
    artefacts = joblib.load(GBM_PATH)
    model, poly = artefacts["model"], artefacts["poly"]

    grid = list(product(GRID, repeat=5))
    print(f"Grid: {{-3..3}}^5 = {len(grid)} candidates")

    X = np.array(grid, dtype=np.float32)
    proba = model.predict_proba(poly.transform(X))[:, 1]
    print(f"GBM scores: min {proba.min():.3f}  max {proba.max():.3f}  "
          f"mean {proba.mean():.3f}")

    # Top-K
    top_idx = np.argsort(-proba)[:K]
    arm_top = [grid[i] for i in top_idx]

    # Uniform random K
    random.seed(SEED)
    rand_idx = random.sample(range(len(grid)), K)
    arm_rand = [grid[i] for i in rand_idx]

    def evaluate(arm, label):
        print(f"\nVerifying {label} (K = {K}) ...")
        start = time.time()
        results = []
        unique_seqs = set()
        n_int = 0
        for params in arm:
            b2, b4, c1, c3, c5 = params
            try:
                g, f = make_pseudo_involution(
                    {2: int(b2), 4: int(b4)}, N=N,
                    odd_c_values=(int(c1), int(c3), int(c5)),
                )
            except Exception:  # noqa: BLE001
                continue
            if is_integer_polynomial(g, N):
                n_int += 1
                col = coefficient_tuple(g, N)
                unique_seqs.add(col)
                results.append({"params": params, "leftmost_g": col})
        elapsed = time.time() - start
        return {
            "label": label,
            "K": K,
            "integer_g_hits": n_int,
            "hit_rate": n_int / K,
            "unique_sequences": len(unique_seqs),
            "elapsed_seconds": round(elapsed, 1),
            "hits": results,
        }

    summary_top = evaluate(arm_top, "GBM-top-K")
    summary_rand = evaluate(arm_rand, "uniform-random-K")

    lift_hit = summary_top["hit_rate"] / max(summary_rand["hit_rate"], 1e-9)
    lift_unique = summary_top["unique_sequences"] / max(summary_rand["unique_sequences"], 1)

    print()
    print("=" * 64)
    print(f"  {'arm':<32}  {'hits':>6} {'unique':>6} {'rate':>6} {'lift':>6}")
    print("-" * 64)
    print(f"  {'uniform random K=500':<32}  {summary_rand['integer_g_hits']:>6} "
          f"{summary_rand['unique_sequences']:>6} {summary_rand['hit_rate']:>6.2f} "
          f"{1.0:>6.2f}")
    print(f"  {'GBM-top K=500':<32}  {summary_top['integer_g_hits']:>6} "
          f"{summary_top['unique_sequences']:>6} {summary_top['hit_rate']:>6.2f} "
          f"{lift_hit:>6.2f}")
    print("=" * 64)
    print(f"\nTotal compute saved by ML filter:")
    print(f"  full grid would verify     {len(grid)} candidates")
    print(f"  classifier-filtered ran    {K} candidates")
    print(f"  saving                     {len(grid) // K}x")

    # Save (drop the per-row "hits" list to keep results.json compact)
    out = {
        "config": {"N": N, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid), "K": K, "seed": SEED},
        "GBM_top_K": {k: v for k, v in summary_top.items() if k != "hits"},
        "uniform_random_K": {k: v for k, v in summary_rand.items() if k != "hits"},
        "hit_rate_lift_over_random": lift_hit,
        "unique_sequence_lift_over_random": lift_unique,
        "verification_compute_saving": f"{len(grid) // K}x",
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2))
    # Also save the unique GBM-top sequences for downstream OEIS lookup
    gbm_unique = sorted({tuple(int(c) for c in r["leftmost_g"])
                         for r in summary_top["hits"]})
    (EXP_DIR / "unique_sequences.json").write_text(
        json.dumps([list(seq) for seq in gbm_unique], indent=2),
    )
    print(f"\nSaved to {out_path}")
    print(f"Saved {len(gbm_unique)} unique GBM-top sequences to "
          f"{EXP_DIR / 'unique_sequences.json'}")


if __name__ == "__main__":
    main()
