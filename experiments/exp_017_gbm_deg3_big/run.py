"""
Step 2: train GBM with PolynomialFeatures(degree=3) on the bigger
3125-sample training set (training_grid_v2.json, 5^5 grid {-2..2}^5).

The hypothesis is that degree-3 features need more data to avoid
overfitting. With 3125 samples (vs 1024) and 55 polynomial features,
the train/feature ratio improves from ~13:1 to ~40:1.

For an honest A/B, we also re-train degree-2 on the same 3125-sample
set so we can isolate the effect of (a) more data alone, vs
(b) more data + higher-order features.
"""
from __future__ import annotations

import json
from pathlib import Path

from psinv.data.dataset import GridDataset
from psinv.model.gbm import GBMConfig, train_gbm

EXP_DIR = Path(__file__).parent
ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "discoveries" / "training_grid_v2.json"


def train_one(label, ds, raw_axes, config, save_subdir):
    print(f"\n--- Training {label}: deg={config.poly_degree}, "
          f"n_est={config.n_estimators}, max_depth={config.max_depth} ---")
    save_path = EXP_DIR / save_subdir / "model.joblib"
    save_path.parent.mkdir(parents=True, exist_ok=True)
    result = train_gbm(
        ds.X, ds.y,
        raw_axis_names=raw_axes,
        config=config,
        save_path=save_path,
    )
    metrics = result.test_metrics
    for k, v in metrics.items():
        if isinstance(v, float):
            print(f"  {k:32s}  {v:.4f}")
        else:
            print(f"  {k:32s}  {v}")
    print(f"  saved -> {save_path}")
    return result, save_path


def main() -> None:
    if not DATA_PATH.exists():
        raise SystemExit(f"Bigger training set not found at {DATA_PATH}; "
                         f"generate it first (data/discoveries/training_grid_v2.json).")

    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    print(f"Training set: {ds.X.shape[0]} samples, "
          f"positive rate {ds.y.mean():.3f}")
    raw_axes = ds.config.get("param_axes", ["b_2", "b_4", "c_1", "c_3", "c_5"])

    # Configurations to compare
    configs = {
        "deg2_big": GBMConfig(
            poly_degree=2, n_estimators=400, max_depth=4,
            learning_rate=0.05, reg_lambda=1.0,
            early_stopping_rounds=30, seed=0,
        ),
        "deg3_big": GBMConfig(
            poly_degree=3, n_estimators=600, max_depth=4,
            learning_rate=0.04, reg_lambda=2.0,
            early_stopping_rounds=40, seed=0,
        ),
    }

    results = {}
    for label, cfg in configs.items():
        r, _ = train_one(label, ds, raw_axes, cfg, save_subdir=label)
        results[label] = {"config": cfg.__dict__, "test_metrics": r.test_metrics,
                          "feature_importances": r.feature_importances[:15]}

    # Final side-by-side, also pulling the small-data GBM (exp_010, deg=2) for
    # an apples-vs-grapes-vs-mangoes comparison.
    small_path = ROOT / "experiments/exp_010_gbm_train/results.json"
    deg3_small_path = ROOT / "experiments/exp_016_gbm_deg3_small/results.json"
    print()
    print("=" * 72)
    print(f"  {'metric':<28}{'deg2/1024':>12}{'deg3/1024':>12}{'deg2/3125':>12}{'deg3/3125':>12}")
    print("-" * 72)
    cols = []
    cols.append(json.loads(small_path.read_text())["test_metrics"]
                if small_path.exists() else {})
    cols.append(json.loads(deg3_small_path.read_text())["test_metrics"]
                if deg3_small_path.exists() else {})
    cols.append(results["deg2_big"]["test_metrics"])
    cols.append(results["deg3_big"]["test_metrics"])
    for k in ("test_auc", "test_accuracy", "test_precision_pos", "test_recall_pos"):
        row = [k] + [c.get(k, float("nan")) for c in cols]
        print(f"  {row[0]:<28}", end="")
        for v in row[1:]:
            print(f"{v:>12.4f}", end="")
        print()
    print("=" * 72)

    out = {
        "data_path": str(DATA_PATH),
        "n_samples": int(ds.X.shape[0]),
        "results": results,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
