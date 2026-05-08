"""
Gradient-boosted classifier with polynomial-feature expansion.

Tabular ML lore (and many AutoML benchmarks) suggests gradient boosting
beats small MLPs at <10K samples. The recursion that defines our labels
involves products of parameters (e.g. b_3 = -b_2^2, b_5 = 2 b_2^4 - 3 b_2 b_4),
so a degree-2 polynomial expansion of the 5-d input gives the model
direct access to the kinds of interactions that determine integer-g.

Architecture
------------
  raw 5-d  ->  PolynomialFeatures(degree=2)  ->  20-d
       (5 linear + 5 squared + 10 pairwise cross terms, no bias)

  XGBClassifier with scale_pos_weight set automatically from the
  training-data class balance.

Same 70/15/15 stratified split and same seed (0) as the MLP, so the
comparison is honest.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures
from xgboost import XGBClassifier


@dataclass
class GBMConfig:
    poly_degree: int = 2
    poly_interaction_only: bool = False
    poly_include_bias: bool = False
    n_estimators: int = 400
    max_depth: int = 4
    learning_rate: float = 0.05
    subsample: float = 0.9
    colsample_bytree: float = 0.9
    reg_alpha: float = 0.0
    reg_lambda: float = 1.0
    early_stopping_rounds: int = 30
    seed: int = 0


@dataclass
class GBMResult:
    model: XGBClassifier
    poly: PolynomialFeatures
    feature_names: list[str]
    test_metrics: dict
    feature_importances: list[tuple[str, float]] = field(default_factory=list)


def _split(X, y, seed):
    """70/15/15 stratified split — identical to the MLP path."""
    X_tv, X_test, y_tv, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=seed,
    )
    X_train, X_val, y_train, y_val = train_test_split(
        X_tv, y_tv, test_size=0.15 / 0.85, stratify=y_tv, random_state=seed,
    )
    return X_train, X_val, X_test, y_train, y_val, y_test


def train_gbm(
    X: np.ndarray,
    y: np.ndarray,
    raw_axis_names: list[str],
    config: Optional[GBMConfig] = None,
    save_path: Optional[Path] = None,
) -> GBMResult:
    """Train XGBoost on PolynomialFeatures(degree=2) of (X) with the standard split."""
    config = config or GBMConfig()

    X_train, X_val, X_test, y_train, y_val, y_test = _split(X, y, config.seed)

    poly = PolynomialFeatures(
        degree=config.poly_degree,
        interaction_only=config.poly_interaction_only,
        include_bias=config.poly_include_bias,
    )
    Xt_train = poly.fit_transform(X_train)
    Xt_val = poly.transform(X_val)
    Xt_test = poly.transform(X_test)

    feature_names = poly.get_feature_names_out(raw_axis_names).tolist()

    n_pos = int(y_train.sum())
    n_neg = int(len(y_train) - n_pos)
    pos_weight = n_neg / max(n_pos, 1)

    model = XGBClassifier(
        n_estimators=config.n_estimators,
        max_depth=config.max_depth,
        learning_rate=config.learning_rate,
        subsample=config.subsample,
        colsample_bytree=config.colsample_bytree,
        reg_alpha=config.reg_alpha,
        reg_lambda=config.reg_lambda,
        scale_pos_weight=pos_weight,
        eval_metric="auc",
        random_state=config.seed,
        # Apple Silicon + xgboost 3.x segfaults with multi-thread for this
        # tiny dataset; single-thread is plenty fast at n=716.
        n_jobs=1,
        tree_method="hist",
        early_stopping_rounds=config.early_stopping_rounds,
    )
    model.fit(
        Xt_train, y_train,
        eval_set=[(Xt_val, y_val)],
        verbose=False,
    )

    proba_test = model.predict_proba(Xt_test)[:, 1]
    yhat = (proba_test > 0.5).astype(int)
    test_metrics = {
        "n_train": int(len(y_train)),
        "n_val": int(len(y_val)),
        "n_test": int(len(y_test)),
        "test_accuracy": float(accuracy_score(y_test, yhat)),
        "test_auc": float(roc_auc_score(y_test, proba_test))
                    if len(set(y_test)) > 1 else float("nan"),
        "test_precision_pos": float(precision_score(y_test, yhat, zero_division=0)),
        "test_recall_pos": float(recall_score(y_test, yhat, zero_division=0)),
        "best_iteration": int(getattr(model, "best_iteration", 0)),
        "best_val_auc": float(getattr(model, "best_score", float("nan"))),
        "scale_pos_weight": float(pos_weight),
        "n_features_after_poly": int(Xt_train.shape[1]),
    }

    importances = sorted(
        zip(feature_names, model.feature_importances_.tolist()),
        key=lambda kv: -kv[1],
    )

    if save_path is not None:
        import joblib
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "model": model,
                "poly": poly,
                "feature_names": feature_names,
                "config": config.__dict__,
                "test_metrics": test_metrics,
            },
            save_path,
        )

    return GBMResult(
        model=model,
        poly=poly,
        feature_names=feature_names,
        test_metrics=test_metrics,
        feature_importances=importances,
    )


def predict_proba_with_artifact(model, poly, X_raw: np.ndarray) -> np.ndarray:
    """Compute P(integer_g | params) given a saved (model, poly) pair."""
    return model.predict_proba(poly.transform(X_raw))[:, 1]
