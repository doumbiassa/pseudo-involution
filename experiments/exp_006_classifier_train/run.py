"""
Phase 2A — train an MLP classifier to predict P(integer-g | params).

Reads the labelled grid dataset from exp_003 (cached at
data/discoveries/training_grid_v1.json) and fits a small MLP.

Outputs:
  experiments/exp_006_classifier_train/model.pt        -- trained weights
  experiments/exp_006_classifier_train/results.json    -- metrics + history
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from psinv.data.dataset import GridDataset
from psinv.model.classifier import TrainConfig, train_classifier

EXP_DIR = Path(__file__).parent
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "discoveries" / "training_grid_v1.json"


def main() -> None:
    print(f"Loading dataset from {DATA_PATH} ...")
    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    print(f"  X: {ds.X.shape}, y: {ds.y.shape}, "
          f"positive rate: {ds.y.mean():.3f}")

    config = TrainConfig(
        hidden=(32, 32),
        dropout=0.1,
        lr=1e-3,
        batch_size=32,
        max_epochs=300,
        patience=25,
        seed=0,
    )

    print(f"\nTraining MLP {config.hidden} ...")
    model, result = train_classifier(
        ds.X, ds.y, config=config,
        save_path=EXP_DIR / "model.pt",
    )

    print("\nTest metrics:")
    for k, v in result.test_metrics.items():
        if isinstance(v, float):
            print(f"  {k:30s}  {v:.4f}")
        else:
            print(f"  {k:30s}  {v}")

    out = {
        "config": config.__dict__,
        "test_metrics": result.test_metrics,
        "val_history": result.val_history,
        "feature_axes": ds.config.get("param_axes", []),
        "feature_mean": result.feature_mean.tolist(),
        "feature_std": result.feature_std.tolist(),
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))
    print(f"\nSaved model to {EXP_DIR / 'model.pt'}")
    print(f"Saved results to {EXP_DIR / 'results.json'}")


if __name__ == "__main__":
    main()
