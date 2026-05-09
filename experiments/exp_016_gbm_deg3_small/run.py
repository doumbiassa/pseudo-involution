"""
Step 1: train GBM with PolynomialFeatures(degree=3) on the existing
1024-sample training set.

The corrected recursion contains b_2^4 (in b_5) and b_2^6 (in b_7).
Degree-2 features capture only quadratic interactions; degree-3
captures cubic, exposing more of the recursion's algebraic structure.
We expect the AUC to bump from 0.85 (degree 2) toward 0.90 if the
hypothesis is right.

Honest concern: 1024 samples / 716 train / 55 polynomial features means
each tree split has limited data; we mitigate with stronger reg_lambda.
"""
from __future__ import annotations

import json
from pathlib import Path

from psinv.data.dataset import GridDataset
from psinv.model.gbm import GBMConfig, train_gbm

EXP_DIR = Path(__file__).parent
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "discoveries" / "training_grid_v1.json"


def main() -> None:
    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    print(f"Training set: {ds.X.shape[0]} samples, positive rate {ds.y.mean():.3f}")

    raw_axes = ds.config.get("param_axes", ["b_2", "b_4", "c_1", "c_3", "c_5"])

    config = GBMConfig(
        poly_degree=3,
        n_estimators=600,
        max_depth=4,
        learning_rate=0.04,
        reg_lambda=2.0,           # stronger regularisation for richer features
        early_stopping_rounds=40,
        seed=0,
    )
    print(f"\nTraining GBM with PolynomialFeatures(degree={config.poly_degree})  ...")
    result = train_gbm(
        ds.X, ds.y,
        raw_axis_names=raw_axes,
        config=config,
        save_path=EXP_DIR / "model.joblib",
    )

    print("\nTest metrics (degree 3):")
    for k, v in result.test_metrics.items():
        if isinstance(v, float):
            print(f"  {k:32s}  {v:.4f}")
        else:
            print(f"  {k:32s}  {v}")

    print(f"\nTop 12 feature importances (out of {result.test_metrics['n_features_after_poly']}):")
    for name, importance in result.feature_importances[:12]:
        print(f"  {name:25s}  {importance:.4f}")

    # Direct comparison to degree-2 baseline (exp_010)
    base_path = Path(__file__).resolve().parents[1] / "exp_010_gbm_train" / "results.json"
    if base_path.exists():
        baseline = json.loads(base_path.read_text())["test_metrics"]
        print("\n" + "=" * 64)
        print(f"  {'metric':<32}{'deg=2':>10}{'deg=3':>10}{'delta':>10}")
        print("-" * 64)
        for k in ("test_auc", "test_accuracy", "test_precision_pos", "test_recall_pos"):
            b = baseline.get(k, float("nan"))
            n = result.test_metrics.get(k, float("nan"))
            print(f"  {k:<32}{b:>10.4f}{n:>10.4f}{n - b:>+10.4f}")
        print("=" * 64)

    out = {
        "config": config.__dict__,
        "test_metrics": result.test_metrics,
        "feature_importances": result.feature_importances,
        "raw_axes": raw_axes,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))
    print(f"\nSaved model to {EXP_DIR / 'model.joblib'}")


if __name__ == "__main__":
    main()
