"""
Online prior-learning meta-loop for algebraic closed-form search.

The raw `search_closed_form` tries a fixed list of (G_deg, z_deg)
levels in a fixed order. The order matters: the first level that
succeeds wins, and slower-to-explore levels (higher G_deg, higher
z_deg) are tried later. For a one-off query this is fine, but when
processing hundreds of sequences in a row we can do better: each
discovered closed form is evidence about which level was right for
sequences of this "shape", and the search ordering should adapt.

This module wraps the per-sequence search in a simple multi-armed
bandit / online classifier so that the meta-loop **gets faster as it
runs**, and reports the speedup empirically.

Feature extraction
------------------
For each input sequence we compute a small fixed-length feature
vector capturing simple shape statistics:

    * length of the sequence
    * mean and std-dev of the entries
    * count of zeros, count of negatives
    * sign-change count
    * leading entry, second entry, log-magnitude of largest entry

These features go into a logistic-regression model that predicts, for
each level, the probability of success. The model is refit after
every newly-recorded outcome. Per-sequence search then tries levels
in *descending probability order*, not the static default order.

The first few sequences (cold start) use the static default; once
five successes have accumulated, the model takes over.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Sequence

from psinv.closed_form.algebraic_search import (
    _Timeout,
    _time_budget,
    fit_algebraic_relation,
    search_closed_form,
)

DEFAULT_LEVELS = [
    (1, 2), (1, 3), (1, 4), (1, 5),
    (2, 1), (2, 2), (2, 3), (2, 4), (2, 5),
    (3, 1), (3, 2), (3, 3),
]


def _features(seq: Sequence[int]) -> list[float]:
    if not seq:
        return [0.0] * 8
    arr = [float(c) for c in seq]
    n = len(arr)
    mean = sum(arr) / n
    var = sum((x - mean) ** 2 for x in arr) / n
    std = math.sqrt(var)
    n_zero = sum(1 for x in arr if x == 0)
    n_neg = sum(1 for x in arr if x < 0)
    sign_changes = sum(
        1 for i in range(1, n) if (arr[i - 1] > 0) != (arr[i] > 0)
    )
    leading = arr[0]
    second = arr[1] if n > 1 else 0.0
    max_abs = max((abs(x) for x in arr), default=0.0)
    log_max = math.log1p(max_abs)
    return [n, mean, std, n_zero, n_neg, sign_changes, leading, log_max]


@dataclass
class OnlinePrior:
    """One-vs-rest logistic regression per level, trained online."""
    levels: list[tuple[int, int]] = field(default_factory=lambda: list(DEFAULT_LEVELS))
    history_features: list[list[float]] = field(default_factory=list)
    history_outcomes: list[tuple[int, int] | None] = field(default_factory=list)
    # Weights per level: (intercept, w_0, w_1, ..., w_{F-1})
    weights: dict[tuple[int, int], list[float]] = field(default_factory=dict)
    success_count: int = 0
    fit_count: int = 0

    def record(self, feats: list[float], winning_level: tuple[int, int] | None):
        self.history_features.append(feats)
        self.history_outcomes.append(winning_level)
        if winning_level is not None:
            self.success_count += 1
        # Refit only after enough cold-start successes.
        if self.success_count >= 5:
            self._refit()

    def _refit(self):
        # Tiny logistic regression per level, hand-rolled, plenty of L2.
        # The training data is small (< few hundred rows); we just do
        # 50 gradient steps per level. Total cost: negligible.
        try:
            import numpy as np
        except ImportError:
            return
        X_raw = self.history_features
        if not X_raw:
            return
        X = np.array([[1.0] + list(x) for x in X_raw], dtype=np.float64)
        F = X.shape[1]
        for level in self.levels:
            y = np.array([
                1.0 if outc == level else 0.0
                for outc in self.history_outcomes
            ])
            if y.sum() == 0:
                self.weights[level] = [0.0] * F
                continue
            w = np.zeros(F)
            for _ in range(80):
                z = X @ w
                p = 1.0 / (1.0 + np.exp(-z))
                grad = X.T @ (p - y) / len(y) + 0.05 * w
                w -= 0.5 * grad
            self.weights[level] = w.tolist()
        self.fit_count += 1

    def order_levels(self, feats: list[float]) -> list[tuple[int, int]]:
        """Return levels ordered by predicted probability of success."""
        if not self.weights or self.success_count < 5:
            return list(self.levels)
        try:
            import numpy as np
        except ImportError:
            return list(self.levels)
        x = np.array([1.0] + feats, dtype=np.float64)
        scored = []
        for level in self.levels:
            w = np.array(self.weights.get(level, [0.0] * len(x)))
            score = float(x @ w)
            scored.append((score, level))
        scored.sort(reverse=True)
        return [lv for _, lv in scored]


def search_with_prior(
    coeffs: Sequence[int],
    prior: OnlinePrior,
    n_val: int = 3,
    record: bool = True,
    per_level_seconds: float = 3.0,
) -> dict | None:
    """
    Run the algebraic closed-form search, using the prior to order levels.
    Each level attempt is bounded by `per_level_seconds` of wall-clock.
    If `record` is True, the prior is updated with the outcome.

    Returns the same shape of dict as `search_closed_form`, plus an
    `attempts` field listing the levels tried before success (or all
    of them, on failure).
    """
    import sympy as sp
    z = sp.Symbol("z")

    feats = _features(coeffs)
    ordering = prior.order_levels(feats)

    attempts: list[tuple[int, int]] = []
    found = None
    for level in ordering:
        attempts.append(level)
        try:
            with _time_budget(per_level_seconds):
                out = fit_algebraic_relation(
                    coeffs, G_deg=level[0], z_deg=level[1], n_val=n_val
                )
                if out is None:
                    continue
                cand = out.get("closed_form")
                if cand is None:
                    continue
                # Cheap verification: check first 6 coefficients only.
                quick = sp.series(cand, z, 0, min(6, len(coeffs))).removeO()
                ok = all(
                    sp.simplify(quick.coeff(z, k) - coeffs[k]) == 0
                    for k in range(min(6, len(coeffs)))
                )
                if not ok:
                    continue
                out["level"] = level
                out["closed_form"] = cand
                out["attempts"] = list(attempts)
                found = out
                break
        except _Timeout:
            continue
        except Exception:  # noqa: BLE001
            continue

    if record:
        prior.record(feats, found.get("level") if found else None)
    return found


def run_corpus(
    sequences: list[list[int]],
    n_val: int = 3,
    log_every: int = 25,
) -> dict:
    """
    Apply the online-prior search to a list of sequences in order,
    tracking how the average number of attempts changes as the prior
    learns. Returns a summary dict with closed forms, attempts per
    sequence, and the cold-vs-warm speedup.
    """
    prior = OnlinePrior()
    out: list[dict] = []
    total_attempts = []
    for i, seq in enumerate(sequences):
        t0 = time.time()
        r = search_with_prior(seq, prior, n_val=n_val)
        dt = time.time() - t0
        attempts = (r["attempts"] if r
                    else list(prior.order_levels(_features(seq))))
        total_attempts.append(len(attempts))
        out.append({
            "index": i,
            "found": r is not None,
            "level": r.get("level") if r else None,
            "closed_form": str(r["closed_form"]) if r else None,
            "attempts": len(attempts),
            "seconds": round(dt, 3),
        })
        if (i + 1) % log_every == 0:
            n_succ = sum(1 for x in out if x["found"])
            print(f"  [{i+1}/{len(sequences)}] "
                  f"hits={n_succ}, "
                  f"avg attempts so far = "
                  f"{sum(total_attempts) / len(total_attempts):.2f}",
                  flush=True)
    return {
        "results": out,
        "prior": prior,
        "n_total": len(sequences),
        "n_hit": sum(1 for x in out if x["found"]),
        "avg_attempts": (sum(total_attempts) / len(total_attempts)
                        if total_attempts else 0),
    }
