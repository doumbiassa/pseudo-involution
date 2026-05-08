"""
Phase 2D --- Active learning loop.

Start from the 1024-sample baseline (AUC 0.85). Run 4 rounds, each
labelling K = 250 of the most-uncertain candidates from a 16807-point
pool, then retrain. Track test AUC across rounds.

Outputs:
  experiments/exp_014_active_learning/model.joblib    -- final GBM
  experiments/exp_014_active_learning/results.json    -- per-round log
"""
from __future__ import annotations

import json
import time
from itertools import product
from pathlib import Path

import joblib
import numpy as np

from psinv.data.dataset import GridDataset
from psinv.model.active_learning import run_active_learning
from psinv.model.gbm import GBMConfig

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
DATA_PATH = ROOT / "data" / "discoveries" / "training_grid_v1.json"
N = 8
N_ROUNDS = 4
K_PER_ROUND = 250
POOL_GRID = list(range(-3, 4))  # {-3..3}^5 = 16807 pool


def main() -> None:
    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    print(f"Seed training set: {ds.X.shape[0]} samples, "
          f"positive rate {ds.y.mean():.3f}")

    candidate_pool = np.array(list(product(POOL_GRID, repeat=5)), dtype=np.float32)
    print(f"Candidate pool: {candidate_pool.shape[0]} (= {len(POOL_GRID)}^5)")
    print(f"Active learning: {N_ROUNDS} rounds x {K_PER_ROUND} labels/round")
    print()

    raw_axes = ds.config.get("param_axes", ["b_2", "b_4", "c_1", "c_3", "c_5"])
    start = time.time()
    final, history, X_final, y_final = run_active_learning(
        ds.X, ds.y, candidate_pool, raw_axis_names=raw_axes,
        n_rounds=N_ROUNDS, k_per_round=K_PER_ROUND, N=N,
        config_factory=lambda seed: GBMConfig(seed=seed),
    )
    elapsed = time.time() - start

    print(f"Done in {elapsed:.1f}s")
    print()
    print("Per-round log:")
    print(f"  {'round':>5} {'n_before':>9} {'n_after':>8} {'n_new':>6} "
          f"{'pos':>5} {'AUC':>6} {'acc':>6} {'sec':>6}")
    for h in history:
        print(f"  {h.round_idx:>5} {h.n_train_before:>9} {h.n_train_after:>8} "
              f"{h.n_new_labeled:>6} {h.new_positives:>5} "
              f"{h.test_auc:>6.3f} {h.test_accuracy:>6.3f} "
              f"{h.elapsed_seconds:>6.1f}")
    print()
    print("Final model (trained on full augmented set):")
    print(f"  n_train: {final.test_metrics['n_train']}")
    print(f"  n_test:  {final.test_metrics['n_test']}")
    print(f"  test AUC:        {final.test_metrics['test_auc']:.4f}")
    print(f"  test accuracy:   {final.test_metrics['test_accuracy']:.4f}")
    print(f"  test precision:  {final.test_metrics['test_precision_pos']:.4f}")
    print(f"  test recall:     {final.test_metrics['test_recall_pos']:.4f}")
    print(f"  pos rate (full): {y_final.mean():.4f}")

    # Save final model + augmented dataset
    joblib.dump(
        {
            "model": final.model,
            "poly": final.poly,
            "feature_names": final.feature_names,
            "config": GBMConfig().__dict__,
            "test_metrics": final.test_metrics,
        },
        EXP_DIR / "model.joblib",
    )
    out = {
        "config": {
            "N": N,
            "n_rounds": N_ROUNDS,
            "k_per_round": K_PER_ROUND,
            "pool_grid": POOL_GRID,
            "pool_size": int(candidate_pool.shape[0]),
        },
        "elapsed_seconds": round(elapsed, 2),
        "rounds": [
            {
                "round": h.round_idx,
                "n_train_before": h.n_train_before,
                "n_train_after": h.n_train_after,
                "n_new_labeled": h.n_new_labeled,
                "new_positives": h.new_positives,
                "test_auc": h.test_auc,
                "test_accuracy": h.test_accuracy,
                "elapsed_seconds": h.elapsed_seconds,
            }
            for h in history
        ],
        "final": final.test_metrics,
        "n_train_final": int(X_final.shape[0]),
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))

    # Save augmented training set for future rounds / reproducibility
    np.savez(EXP_DIR / "augmented_training.npz", X=X_final, y=y_final)
    print(f"\nSaved final model to {EXP_DIR / 'model.joblib'}")
    print(f"Saved augmented training set ({X_final.shape[0]} samples) to "
          f"{EXP_DIR / 'augmented_training.npz'}")


if __name__ == "__main__":
    main()
