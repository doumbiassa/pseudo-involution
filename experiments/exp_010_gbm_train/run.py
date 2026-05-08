"""
Step 1 of the ML-strengthening plan:
   Replace the MLP classifier with PolynomialFeatures(deg=2) + XGBoost.

Trained on the *same* labelled c-grid as the MLP (data/discoveries/training_grid_v1.json),
with the *same* 70/15/15 stratified split and seed=0, so the AUC comparison
to exp_006 is honest.

Produces:
  experiments/exp_010_gbm_train/model.joblib
  experiments/exp_010_gbm_train/results.json
  - test AUC, accuracy, precision/recall on positives
  - feature importances over the 20-d polynomial expansion
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from psinv.data.dataset import GridDataset
from psinv.model.gbm import GBMConfig, train_gbm

EXP_DIR = Path(__file__).parent
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "discoveries" / "training_grid_v1.json"


def main() -> None:
    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    print(f"Loaded {ds.X.shape[0]} samples, positive rate {ds.y.mean():.3f}")

    raw_axes = ds.config.get("param_axes", ["x0", "x1", "x2", "x3", "x4"])
    print(f"Raw axes: {raw_axes}")

    config = GBMConfig(seed=0)
    print(f"\nTraining GBM with PolynomialFeatures(degree={config.poly_degree}) ...")
    result = train_gbm(
        ds.X, ds.y,
        raw_axis_names=raw_axes,
        config=config,
        save_path=EXP_DIR / "model.joblib",
    )

    print("\nTest metrics:")
    for k, v in result.test_metrics.items():
        if isinstance(v, float):
            print(f"  {k:32s}  {v:.4f}")
        else:
            print(f"  {k:32s}  {v}")

    print("\nTop 10 feature importances:")
    for name, importance in result.feature_importances[:10]:
        print(f"  {name:25s}  {importance:.4f}")

    out = {
        "config": config.__dict__,
        "test_metrics": result.test_metrics,
        "feature_importances": result.feature_importances,
        "raw_axes": raw_axes,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))

    # Direct comparison vs MLP (exp_006)
    mlp_results = Path(__file__).resolve().parents[1] / "exp_006_classifier_train" / "results.json"
    if mlp_results.exists():
        mlp = json.loads(mlp_results.read_text())["test_metrics"]
        print("\n" + "=" * 60)
        print(f"  {'metric':<32}{'MLP':>10}{'GBM':>10}")
        print("-" * 60)
        for k in ("test_auc", "test_accuracy", "test_precision_pos", "test_recall_pos"):
            mv = mlp.get(k, float("nan"))
            gv = result.test_metrics.get(k, float("nan"))
            print(f"  {k:<32}{mv:>10.4f}{gv:>10.4f}")
        print("=" * 60)


if __name__ == "__main__":
    main()
