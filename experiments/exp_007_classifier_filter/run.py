"""
Phase 2A.2 — does the classifier filter actually help?

Setup
-----
Wider grid: (b_2, b_4, c_1, c_3, c_5) in {-2, -1, 0, 1, 2}^5 = 3125 candidates.

Comparison
----------
  (a) Score all 3125 with the trained classifier (fast).
  (b) Verify top-K predicted-positive with the recursion -> count discoveries.
  (c) Verify a uniform random sample of size K from the same 3125.
  (d) Compare hit rates and unique-sequence counts.

Metric of interest: discoveries found per unit verification compute.
A classifier-filter that beats uniform random by 2-3x at K = 200 would
be a publishable Phase 1 result.
"""
from __future__ import annotations

import json
import random
import time
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
import torch

from psinv import make_pseudo_involution
from psinv.model.classifier import Classifier
from psinv.search.grid import coefficient_tuple, is_integer_polynomial

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
MODEL_PATH = ROOT / "experiments" / "exp_006_classifier_train" / "model.pt"
N = 8
GRID = list(range(-2, 3))     # {-2, -1, 0, 1, 2}
K = 200                        # how many to verify in each arm
SEED = 0


def verify_one(params):
    """Run the symbolic pipeline; return dict with integer_g, leftmost."""
    b2, b4, c1, c3, c5 = params
    try:
        g, _f = make_pseudo_involution(
            {2: int(b2), 4: int(b4)},
            N=N,
            odd_c_values=(int(c1), int(c3), int(c5)),
        )
    except Exception:  # noqa: BLE001
        return {"integer_g": False, "leftmost": None, "ok": False}
    return {
        "integer_g": is_integer_polynomial(g, N),
        "leftmost": tuple(int(c) if c.is_integer else float(c)
                          for c in [g_coef for g_coef in
                                    [_simplify(g, k) for k in range(N + 1)]]),
        "ok": True,
    }


def _simplify(expr, k):
    import sympy as sp
    return sp.simplify(sp.expand(expr).coeff(sp.Symbol("z"), k))


def main() -> None:
    print(f"Loading classifier from {MODEL_PATH} ...")
    ckpt = torch.load(MODEL_PATH, weights_only=False, map_location="cpu")
    model = Classifier(in_dim=5, hidden=tuple(ckpt["config"]["hidden"]),
                       dropout=ckpt["config"]["dropout"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    mean = ckpt["feature_mean"]
    std = ckpt["feature_std"]

    # Build full grid
    grid = list(product(GRID, repeat=5))
    X = np.array(grid, dtype=np.float32)
    print(f"Grid size: {len(grid)}  (was {5**5})")

    # Score with classifier
    proba = model.predict_proba(X, mean=mean, std=std)
    print(f"Classifier scores:  min {proba.min():.3f}  max {proba.max():.3f}  "
          f"mean {proba.mean():.3f}")

    # ---- Arm A: top-K by classifier score
    order_top = np.argsort(-proba)[:K]
    arm_top = [grid[i] for i in order_top]

    # ---- Arm B: uniform random K from the same grid
    random.seed(SEED)
    rand_idx = random.sample(range(len(grid)), K)
    arm_rand = [grid[i] for i in rand_idx]

    # Verify both arms
    def evaluate(arm, label):
        print(f"\nVerifying {label} (K = {K}) ...")
        start = time.time()
        results = []
        for params in arm:
            results.append(verify_one(params))
        elapsed = time.time() - start
        n_int = sum(1 for r in results if r["integer_g"])
        unique = {r["leftmost"] for r in results if r["integer_g"]}
        print(f"  integer_g hits:        {n_int} / {K}")
        print(f"  unique sequences:      {len(unique)}")
        print(f"  elapsed:               {elapsed:.1f}s")
        return {
            "label": label,
            "K": K,
            "integer_g_hits": n_int,
            "hit_rate": n_int / K,
            "unique_sequences": len(unique),
            "elapsed_seconds": round(elapsed, 1),
        }

    summary_top = evaluate(arm_top, "classifier-top-K")
    summary_rand = evaluate(arm_rand, "uniform-random-K")

    lift = summary_top["hit_rate"] / max(summary_rand["hit_rate"], 1e-9)
    unique_lift = summary_top["unique_sequences"] / max(summary_rand["unique_sequences"], 1)

    print()
    print("=" * 60)
    print(f"Hit-rate lift (classifier vs random):     {lift:.2f}x")
    print(f"Unique-sequence lift (classifier vs random): {unique_lift:.2f}x")
    print("=" * 60)

    out = {
        "config": {
            "N": N,
            "grid_range": [min(GRID), max(GRID)],
            "grid_size": len(grid),
            "K": K,
            "seed": SEED,
        },
        "classifier_top_K": summary_top,
        "uniform_random_K": summary_rand,
        "hit_rate_lift": lift,
        "unique_sequence_lift": unique_lift,
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
