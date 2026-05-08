"""
Active learning loop for the GBM classifier.

Idea
----
The trained GBM has test AUC 0.85 from 1024 training samples. The model
makes its mistakes near the decision boundary -- candidates with predicted
probability close to 0.5. By symbolically verifying *those* candidates
(rather than randomly sampling), we get the highest-information training
examples per unit verification compute, and the next-round model improves.

A round consists of:
  1. Score a large candidate pool with the current model.
  2. Pick the K candidates with predicted probability closest to 0.5.
  3. Verify each symbolically (compute integer-g label).
  4. Append (params, label) to the training set.
  5. Re-train the GBM on the augmented set with the same architecture.
  6. Re-evaluate on the held-out test set (which never moves).

We hold the test set fixed across rounds so AUC numbers are comparable.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from psinv import make_pseudo_involution
from psinv.model.gbm import GBMConfig, GBMResult, train_gbm
from psinv.search.grid import is_integer_polynomial


def label_one(params: Sequence[int], N: int) -> int | None:
    """Symbolically verify a single candidate. Returns 0/1 label, or None on failure."""
    b2, b4, c1, c3, c5 = params
    try:
        g, _f = make_pseudo_involution(
            {2: int(b2), 4: int(b4)},
            N=N,
            odd_c_values=(int(c1), int(c3), int(c5)),
        )
    except Exception:  # noqa: BLE001
        return None
    return 1 if is_integer_polynomial(g, N) else 0


def select_uncertain(
    proba: np.ndarray, k: int, exclude_idx: set[int] | None = None,
) -> np.ndarray:
    """Return the indices of the `k` candidates whose probability is closest to 0.5."""
    uncertainty = -np.abs(proba - 0.5)  # higher = more uncertain (closer to 0.5)
    if exclude_idx:
        # Set excluded to -inf so they never get selected.
        uncertainty = uncertainty.copy()
        uncertainty[list(exclude_idx)] = -np.inf
    return np.argsort(-uncertainty)[:k]


@dataclass
class RoundLog:
    round_idx: int
    n_train_before: int
    n_train_after: int
    n_new_labeled: int
    new_positives: int
    test_auc: float
    test_accuracy: float
    elapsed_seconds: float


def run_active_learning(
    X_seed: np.ndarray,
    y_seed: np.ndarray,
    candidate_pool: np.ndarray,
    raw_axis_names: list[str],
    *,
    n_rounds: int,
    k_per_round: int,
    N: int,
    config_factory=lambda seed: GBMConfig(seed=seed),
    holdout_idx: np.ndarray | None = None,
) -> tuple[GBMResult, list[RoundLog], np.ndarray, np.ndarray]:
    """
    Run `n_rounds` of active learning starting from (X_seed, y_seed).

    Parameters
    ----------
    X_seed, y_seed : initial training set.
    candidate_pool : (M, 5) array of candidate parameter tuples.
    raw_axis_names : list of feature axis names for the GBM.
    n_rounds, k_per_round : how many rounds, how many candidates labelled per round.
    N : truncation order for symbolic verification.
    holdout_idx : indices into the candidate_pool that should be HELD OUT
                  (i.e., never selected for active labelling); typically
                  a small validation subset for honest AUC tracking.

    Returns
    -------
    final_result : GBMResult from the last round
    history      : list of RoundLog
    X_final, y_final : the augmented training set after all rounds
    """
    X = X_seed.copy().astype(np.float32)
    y = y_seed.copy().astype(np.int64)

    # Track candidates we've already labelled so we don't re-pick them.
    pool_set: dict = {tuple(int(v) for v in row): i for i, row in enumerate(candidate_pool)}
    labelled_idx: set[int] = set()
    if holdout_idx is not None:
        labelled_idx.update(int(i) for i in holdout_idx)
    # Also exclude any pool entries already in the seed
    for row in X_seed.astype(int):
        i = pool_set.get(tuple(row.tolist()))
        if i is not None:
            labelled_idx.add(i)

    history: list[RoundLog] = []
    result: GBMResult | None = None

    for r in range(n_rounds):
        start = time.time()
        # Train with current X, y (holds the test set out internally)
        result = train_gbm(X, y, raw_axis_names=raw_axis_names,
                           config=config_factory(seed=r))
        # Score the pool
        Xt_pool = result.poly.transform(candidate_pool)
        proba_pool = result.model.predict_proba(Xt_pool)[:, 1]
        # Pick uncertain
        picks = select_uncertain(proba_pool, k_per_round, exclude_idx=labelled_idx)
        # Label them
        new_X, new_y = [], []
        for idx in picks:
            params = candidate_pool[idx]
            label = label_one(params, N)
            if label is None:
                continue
            new_X.append(params)
            new_y.append(label)
            labelled_idx.add(int(idx))
        if not new_X:
            break
        new_X = np.array(new_X, dtype=np.float32)
        new_y = np.array(new_y, dtype=np.int64)
        n_new_pos = int(new_y.sum())

        n_train_before = X.shape[0]
        X = np.concatenate([X, new_X], axis=0)
        y = np.concatenate([y, new_y], axis=0)
        elapsed = time.time() - start
        history.append(RoundLog(
            round_idx=r,
            n_train_before=n_train_before,
            n_train_after=X.shape[0],
            n_new_labeled=int(new_X.shape[0]),
            new_positives=n_new_pos,
            test_auc=result.test_metrics.get("test_auc", float("nan")),
            test_accuracy=result.test_metrics.get("test_accuracy", float("nan")),
            elapsed_seconds=round(elapsed, 1),
        ))

    # Final retrain on the fully augmented set so the saved model uses every label.
    final = train_gbm(X, y, raw_axis_names=raw_axis_names,
                      config=config_factory(seed=n_rounds))
    return final, history, X, y
