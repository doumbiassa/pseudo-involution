"""
OEIS validation of the ensemble's discoveries on {-3..3}^5.

We re-score the ensemble (mean of 5 GBMs), verify top-K = 500
candidates, save the unique integer-g leftmost columns, and OEIS
prefix-match each. Then we compare with the OEIS connections found
by previous single-model runs (exp_004 and exp_013) to identify any
NEW connections that emerged only from the ensemble.
"""
from __future__ import annotations

import json
import time
from itertools import product
from pathlib import Path

import joblib
import numpy as np

from psinv import make_pseudo_involution
from psinv.search.grid import coefficient_tuple, is_integer_polynomial
from psinv.search.oeis import lookup

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
N = 8
GRID = list(range(-3, 4))
K = 500
PREFIX_TERMS = 8

MODEL_PATHS = {
    "deg2_small_1024": ROOT / "experiments/exp_010_gbm_train/model.joblib",
    "deg3_small_1024": ROOT / "experiments/exp_016_gbm_deg3_small/model.joblib",
    "deg2_big_3125":   ROOT / "experiments/exp_017_gbm_deg3_big/deg2_big/model.joblib",
    "deg3_big_3125":   ROOT / "experiments/exp_017_gbm_deg3_big/deg3_big/model.joblib",
    "al_gbm":          ROOT / "experiments/exp_014_active_learning/model.joblib",
}


def main() -> None:
    grid = list(product(GRID, repeat=5))
    print(f"Test grid: {{-3..3}}^5 = {len(grid)} candidates")
    X = np.array(grid, dtype=np.float32)

    # Score every model
    proba_per_model = {}
    for label, mp in MODEL_PATHS.items():
        if not mp.exists():
            continue
        art = joblib.load(mp)
        proba_per_model[label] = art["model"].predict_proba(art["poly"].transform(X))[:, 1]

    proba_stack = np.stack(list(proba_per_model.values()), axis=0)
    proba_mean = proba_stack.mean(axis=0)
    top_idx = np.argsort(-proba_mean)[:K]
    arm_top = [(grid[i], float(proba_mean[i])) for i in top_idx]

    # Verify the top K and store params + leftmost columns of integer-g hits
    print(f"\nVerifying ensemble top-K = {K} ...")
    start = time.time()
    hits: list[dict] = []
    unique_columns: dict[tuple, dict] = {}   # leftmost -> first witness dict
    for params, score in arm_top:
        b2, b4, c1, c3, c5 = params
        try:
            g, _f = make_pseudo_involution(
                {2: int(b2), 4: int(b4)}, N=N,
                odd_c_values=(int(c1), int(c3), int(c5)),
            )
        except Exception:  # noqa: BLE001
            continue
        if not is_integer_polynomial(g, N):
            continue
        col = tuple(int(c) for c in coefficient_tuple(g, N))
        rec = {
            "params": list(params),
            "score": score,
            "leftmost_g": list(col),
        }
        hits.append(rec)
        if col not in unique_columns:
            unique_columns[col] = rec
    elapsed = time.time() - start
    print(f"  total hits: {len(hits)} / {K}")
    print(f"  unique sequences: {len(unique_columns)}")
    print(f"  elapsed: {elapsed:.1f}s")

    # OEIS prefix-match each unique sequence (cached lookups are fast)
    print(f"\nOEIS prefix-matching (>= {PREFIX_TERMS} leading terms) ...")
    matched: list[dict] = []
    novel: list[tuple] = []
    skipped_trivial: list[tuple] = []
    start = time.time()
    for col, rec in unique_columns.items():
        if col[0] == 1 and all(v == 0 for v in col[1:]):
            skipped_trivial.append(col)
            continue
        prefix = col[:PREFIX_TERMS]
        try:
            res = lookup(prefix, require_prefix=True)
        except Exception as e:  # noqa: BLE001
            print(f"  lookup error for {col}: {e}")
            continue
        if res:
            matched.append({
                "leftmost_g": list(col),
                "params": rec["params"],
                "score": rec["score"],
                "matches": res[:3],
            })
        else:
            novel.append(col)
    elapsed = time.time() - start
    print(f"  prefix-matched: {len(matched)}")
    print(f"  novel:          {len(novel)}")
    print(f"  trivial skipped: {len(skipped_trivial)}")

    # Group by OEIS id
    by_oeis: dict = {}
    for m in matched:
        for hit in m["matches"]:
            by_oeis.setdefault(hit["id"], []).append(m)

    print(f"  distinct OEIS ids: {len(by_oeis)}")
    if by_oeis:
        print()
        print("  matched OEIS ids:")
        for oid, ms in sorted(by_oeis.items(), key=lambda x: -len(x[1])):
            name = ms[0]["matches"][0]["name"][:80]
            print(f"    {oid}  ({len(ms):2d} of our sequences) -- {name}")

    # ----- Compare with previous single-model OEIS connections -----
    prev_ids: set[str] = set()
    for prev_path in [
        ROOT / "experiments/exp_004_oeis_validation_v2/results.json",
        ROOT / "experiments/exp_013_gbm_wider_oeis/results.json",
    ]:
        if prev_path.exists():
            data = json.loads(prev_path.read_text())
            for oid in data.get("by_oeis_id", {}):
                prev_ids.add(oid)
    new_ids = set(by_oeis) - prev_ids
    repeat_ids = set(by_oeis) & prev_ids
    print()
    print("=" * 70)
    print("OEIS connections vs prior runs (exp_004 and exp_013)")
    print("=" * 70)
    print(f"  previously found: {sorted(prev_ids)}")
    print(f"  ensemble found:   {sorted(by_oeis)}")
    print(f"  REPEATED:         {sorted(repeat_ids)}")
    print(f"  NEW connections:  {sorted(new_ids)}")
    if new_ids:
        print()
        print("  new OEIS connections (not seen by any single-model run):")
        for oid in sorted(new_ids):
            ms = by_oeis[oid]
            name = ms[0]["matches"][0]["name"][:80]
            seq = ms[0]["leftmost_g"]
            print(f"    {oid}  -- {name}")
            print(f"      sequence: {seq}")
            print(f"      params:   {ms[0]['params']}")

    # Save
    output = {
        "config": {"N": N, "K": K, "grid_range": [min(GRID), max(GRID)],
                   "grid_size": len(grid), "prefix_terms": PREFIX_TERMS},
        "stats": {
            "k_verified": K,
            "integer_g_hits": len(hits),
            "unique_sequences": len(unique_columns),
            "matched": len(matched),
            "novel": len(novel),
            "trivial_skipped": len(skipped_trivial),
            "distinct_oeis_ids": len(by_oeis),
            "new_oeis_ids_vs_prior": sorted(new_ids),
            "repeat_oeis_ids_vs_prior": sorted(repeat_ids),
        },
        "matched": matched,
        "novel": [list(s) for s in novel],
        "by_oeis_id": {
            oid: {
                "name": ms[0]["matches"][0]["name"],
                "count": len(ms),
                "witnesses": [{"leftmost_g": m["leftmost_g"],
                               "params": m["params"]}
                              for m in ms[:5]],
            }
            for oid, ms in sorted(by_oeis.items(), key=lambda x: -len(x[1]))
        },
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(output, indent=2, default=str))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
