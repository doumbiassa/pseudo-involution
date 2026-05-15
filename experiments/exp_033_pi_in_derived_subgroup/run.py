"""
exp_033 -- ML-guided search for pseudo-involutions in the derived subgroup.

Background
----------
The derived (commutator) subgroup of P is [P,P] = <{[a,b] : a,b in P}>.
From exp_032 we know:
  - Only ~0.5% of sampled commutators are pseudo-involutions
  - The two found both involve a pair with negated parameters (b_2,c_1)
    vs (-b_2,-c_1)

This experiment:

  Phase 1 — Exhaust
    Compute ALL ordered commutators of the 120 known pseudo-involutions
    (14,280 pairs). Label each: is the commutator a pseudo-involution?
    This is the ground-truth training set.

  Phase 2 — Feature engineering + ML
    Build a 26-feature vector for each ordered pair (a, b):
      - 5 parameters of a:  b_2, b_4, c_1, c_3, c_5
      - 5 parameters of b:  same
      - 5 difference features: a_param - b_param
      - 5 product features:  a_param * b_param
      - 5 sum features:      a_param + b_param
      - 1 'negation score': fraction of params where b_k = -a_k
    Train an XGBoost classifier (handles class imbalance via scale_pos_weight).
    Report cross-validated precision/recall.

  Phase 3 — Wider grid generation
    Using the fast recursion, generate pseudo-involutions for a wider
    parameter grid: (b_2, b_4) in {-3..3}^2, (c_1, c_3, c_5) in {-3..3}^3.
    Filter to integer-g, yielding hundreds of new candidate elements.

  Phase 4 — ML-guided search
    For every ordered pair (a, b) in the wider pool, score with the
    classifier. Only compute the actual commutator for pairs with score
    above a threshold. Track all discovered PI commutators.

Outputs
-------
  experiments/exp_033_pi_in_derived_subgroup/results.json
  experiments/exp_033_pi_in_derived_subgroup/pi_commutators.json
  experiments/exp_033_pi_in_derived_subgroup/model_report.txt
"""
from __future__ import annotations

import json
import time
from fractions import Fraction
from itertools import product as iproduct
from multiprocessing import Pool, cpu_count
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DISC_JSON = ROOT / "data" / "discoveries" / "discoveries.json"
OUT_DIR = Path(__file__).resolve().parent

N_EXACT = 14          # truncation order for commutator computation
N_WIDE  = 10          # truncation order for wide grid (faster)
ML_THRESHOLD = 0.3    # classifier score threshold for wide search

# ---------------------------------------------------------------------------
import sys
sys.path.insert(0, str(ROOT))

from psinv.subgroups.derivative import (
    riordan_commutator, riordan_product, riordan_inverse,
    is_pseudo_involution_fast, is_in_appell,
    _coeffs_to_key, _zero,
)
from psinv.representation.fast_recursion import (
    fast_phi_from_even_params,
    fast_f_from_phi,
    fast_g_from_f_via_c,
)

# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def _load_frac(coeffs: list, N: int) -> list[Fraction]:
    out = [Fraction(int(x)) for x in coeffs]
    return (out + [Fraction(0)] * (N + 1))[:N + 1]


def load_known(path: Path, N: int) -> list[dict]:
    raw = json.loads(path.read_text())
    records = raw.get("matched", []) + raw.get("novel", [])
    out = []
    for r in records:
        if not r.get("g_coeffs") or not r.get("f_coeffs"):
            continue
        g = _load_frac(r["g_coeffs"], N)
        f = _load_frac(r["f_coeffs"], N)
        out.append({
            "g": g, "f": f,
            "params": r.get("params", {}),
        })
    return out


# ---------------------------------------------------------------------------
# Phase 1 — exhaustive commutator computation
# ---------------------------------------------------------------------------

def _compute_pair(args):
    i, j, gi, fi, gj, fj, N = args
    try:
        cg, cf = riordan_commutator(gi, fi, gj, fj, N)
        is_pi = is_pseudo_involution_fast(cg, cf, N)
        in_app = is_in_appell(cf, N)
    except Exception:
        return None
    return {
        "i": i, "j": j,
        "is_pseudo_involution": bool(is_pi),
        "in_appell": bool(in_app),
        "cg": [str(x) for x in cg[:8]],
        "cf": [str(x) for x in cf[:8]],
    }


def phase1_exhaust(records: list[dict], N: int) -> list[dict]:
    n = len(records)
    print(f"\n[Phase 1] Exhaustive commutators: {n}x{n-1} = {n*(n-1)} pairs "
          f"at N={N}")
    t0 = time.time()
    args = [
        (i, j, records[i]["g"], records[i]["f"],
               records[j]["g"], records[j]["f"], N)
        for i in range(n) for j in range(n) if i != j
    ]
    results = []
    n_cpu = min(cpu_count() or 1, 4)
    # Multiprocessing can't pickle Fraction lists directly in all envs;
    # use single-threaded for safety (still < 3 min).
    for k, a in enumerate(args):
        r = _compute_pair(a)
        if r is not None:
            results.append(r)
        if (k + 1) % 2000 == 0:
            elapsed = time.time() - t0
            rate = (k + 1) / elapsed
            remaining = (len(args) - k - 1) / rate
            print(f"  {k+1}/{len(args)}  "
                  f"({elapsed:.0f}s elapsed, ~{remaining:.0f}s left)")
    elapsed = time.time() - t0
    n_pi = sum(1 for r in results if r["is_pseudo_involution"])
    n_app = sum(1 for r in results if r["in_appell"])
    print(f"  Done in {elapsed:.1f}s")
    print(f"  PI commutators found:     {n_pi} / {len(results)}")
    print(f"  Appell commutators:       {n_app} / {len(results)}")
    return results


# ---------------------------------------------------------------------------
# Phase 2 — feature engineering + ML
# ---------------------------------------------------------------------------

PARAM_KEYS = ["b_2", "b_4", "c_1", "c_3", "c_5"]


def _param_vec(params: dict) -> np.ndarray:
    return np.array([float(params.get(k, 0)) for k in PARAM_KEYS])


def build_features(records: list[dict], pairs: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """
    26-feature vector per ordered pair (i, j):
      [5] params of i
      [5] params of j
      [5] differences (i - j)
      [5] products (i * j)
      [5] sums (i + j)
      [1] negation score: fraction of params where p_j == -p_i
    """
    X, y = [], []
    for pair in pairs:
        pi = _param_vec(records[pair["i"]]["params"])
        pj = _param_vec(records[pair["j"]]["params"])
        diff  = pi - pj
        prod  = pi * pj
        ssum  = pi + pj
        neg_score = np.mean(pj == -pi).reshape(1)
        feat = np.concatenate([pi, pj, diff, prod, ssum, neg_score])
        X.append(feat)
        y.append(int(pair["is_pseudo_involution"]))
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.int32)


def phase2_train(records, pairs):
    from sklearn.model_selection import StratifiedKFold, cross_validate
    from sklearn.metrics import make_scorer, precision_score, recall_score, f1_score
    try:
        import xgboost as xgb
        USE_XGB = True
    except ImportError:
        from sklearn.ensemble import GradientBoostingClassifier
        USE_XGB = False

    print(f"\n[Phase 2] Building ML model")
    X, y = build_features(records, pairs)
    n_pos = int(y.sum())
    n_neg = int((1 - y).sum())
    print(f"  Positive (PI): {n_pos}   Negative: {n_neg}  "
          f"  Imbalance ratio: {n_neg/max(n_pos,1):.1f}:1")

    if n_pos < 2:
        print("  Too few positives for CV — skipping model training.")
        return None, X, y

    scale = n_neg / max(n_pos, 1)
    if USE_XGB:
        clf = xgb.XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            scale_pos_weight=scale,
            subsample=0.8,
            colsample_bytree=0.8,
            use_label_encoder=False,
            eval_metric="logloss",
            verbosity=0,
            random_state=42,
        )
        model_name = "XGBoost"
    else:
        from sklearn.ensemble import GradientBoostingClassifier
        clf = GradientBoostingClassifier(
            n_estimators=200, max_depth=3, learning_rate=0.05,
            random_state=42
        )
        model_name = "GradientBoosting"

    cv = StratifiedKFold(n_splits=min(5, n_pos), shuffle=True, random_state=42)
    scoring = {
        "precision": make_scorer(precision_score, zero_division=0),
        "recall":    make_scorer(recall_score,    zero_division=0),
        "f1":        make_scorer(f1_score,        zero_division=0),
    }
    try:
        cv_res = cross_validate(clf, X, y, cv=cv, scoring=scoring)
        prec = cv_res["test_precision"].mean()
        rec  = cv_res["test_recall"].mean()
        f1   = cv_res["test_f1"].mean()
        print(f"  {model_name} CV: precision={prec:.3f} recall={rec:.3f} F1={f1:.3f}")
    except Exception as e:
        print(f"  CV failed: {e}")
        prec = rec = f1 = float("nan")

    # Train on full data
    clf.fit(X, y)

    # Feature importances
    if USE_XGB:
        fi = clf.feature_importances_
        feat_names = (
            [f"a_{k}" for k in PARAM_KEYS] +
            [f"b_{k}" for k in PARAM_KEYS] +
            [f"diff_{k}" for k in PARAM_KEYS] +
            [f"prod_{k}" for k in PARAM_KEYS] +
            [f"sum_{k}" for k in PARAM_KEYS] +
            ["negation_score"]
        )
        top = sorted(zip(fi, feat_names), reverse=True)[:8]
        print("  Top features:")
        for imp, name in top:
            print(f"    {name}: {imp:.4f}")

    report = {
        "model": model_name,
        "cv_precision": float(prec),
        "cv_recall":    float(rec),
        "cv_f1":        float(f1),
        "n_positive": n_pos,
        "n_negative": n_neg,
    }
    return clf, X, y, report


# ---------------------------------------------------------------------------
# Phase 3 — wider grid generation
# ---------------------------------------------------------------------------

def phase3_wide_grid(N: int) -> list[dict]:
    print(f"\n[Phase 3] Generating wider pseudo-involution grid at N={N}")
    t0 = time.time()
    param_range = range(-3, 4)   # -3..3
    c_range     = range(-3, 4)
    found = []
    seen_keys = set()

    for b2, b4 in iproduct(param_range, param_range):
        even_params = {2: b2, 4: b4}
        try:
            phi = fast_phi_from_even_params(even_params, N)
            f   = fast_f_from_phi(phi)
        except Exception:
            continue
        for c1, c3, c5 in iproduct(c_range, c_range, c_range):
            try:
                g = fast_g_from_f_via_c(f, N, [c1, c3, c5])
            except Exception:
                continue
            # Integer-g filter
            if any(x.denominator != 1 for x in g):
                continue
            # Quick PI check (the recursion already guarantees it,
            # but verify for safety at low N)
            if not is_pseudo_involution_fast(g, f, min(N, 10)):
                continue
            key = tuple(int(x) for x in g[:8])
            if key in seen_keys:
                continue
            seen_keys.add(key)
            found.append({
                "g": g, "f": f,
                "params": {"b_2": b2, "b_4": b4, "c_1": c1, "c_3": c3, "c_5": c5},
            })

    elapsed = time.time() - t0
    print(f"  Found {len(found)} integer-g pseudo-involutions in {elapsed:.1f}s")
    return found


# ---------------------------------------------------------------------------
# Phase 4 — ML-guided search on wider pool
# ---------------------------------------------------------------------------

def phase4_guided_search(
    clf, wide_pool: list[dict], N: int, threshold: float
) -> list[dict]:
    print(f"\n[Phase 4] ML-guided search over wider pool "
          f"({len(wide_pool)} elements, threshold={threshold})")
    t0 = time.time()
    n = len(wide_pool)
    total_pairs = n * (n - 1)

    if clf is None:
        print("  No classifier — falling back to negation heuristic only.")
        scored_pairs = [
            (i, j)
            for i in range(n) for j in range(n) if i != j
            and _param_vec(wide_pool[i]["params"]) @ _param_vec(wide_pool[j]["params"]) < 0
        ]
    else:
        # Build feature matrix for all ordered pairs
        print(f"  Scoring {total_pairs} pairs ...")
        X_all = []
        pair_indices = []
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                pi = _param_vec(wide_pool[i]["params"])
                pj = _param_vec(wide_pool[j]["params"])
                diff = pi - pj; prod = pi * pj; ssum = pi + pj
                neg_score = np.mean(pj == -pi).reshape(1)
                feat = np.concatenate([pi, pj, diff, prod, ssum, neg_score])
                X_all.append(feat)
                pair_indices.append((i, j))

        X_all = np.array(X_all, dtype=np.float32)
        probs = clf.predict_proba(X_all)[:, 1]
        scored_pairs = [
            pair_indices[k] for k in range(len(pair_indices))
            if probs[k] >= threshold
        ]
        print(f"  Pairs above threshold: {len(scored_pairs)} / {total_pairs} "
              f"({100*len(scored_pairs)/max(total_pairs,1):.1f}%)")

    # Compute commutators for shortlisted pairs
    pi_found = []
    n_checked = 0
    for i, j in scored_pairs:
        gi, fi = wide_pool[i]["g"], wide_pool[i]["f"]
        gj, fj = wide_pool[j]["g"], wide_pool[j]["f"]
        try:
            cg, cf = riordan_commutator(gi, fi, gj, fj, N)
            is_pi  = is_pseudo_involution_fast(cg, cf, N)
        except Exception:
            continue
        n_checked += 1
        if is_pi:
            pi_found.append({
                "i": i, "j": j,
                "params_i": {k: int(v) for k, v in wide_pool[i]["params"].items()},
                "params_j": {k: int(v) for k, v in wide_pool[j]["params"].items()},
                "cg": [str(x) for x in cg],
                "cf": [str(x) for x in cf],
                "in_appell": bool(is_in_appell(cf, N)),
            })
        if n_checked % 500 == 0:
            print(f"    checked {n_checked}, PI found so far: {len(pi_found)}")

    elapsed = time.time() - t0
    print(f"  Commutators checked: {n_checked}  PI found: {len(pi_found)}  "
          f"({elapsed:.1f}s)")
    return pi_found


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    t_start = time.time()
    print("=" * 65)
    print("exp_033: ML-guided search for PI elements in the derived subgroup")
    print("=" * 65)

    # ---- Phase 1: Exhaustive commutators on 120 known elements ----
    known = load_known(DISC_JSON, N_EXACT)
    print(f"Loaded {len(known)} known pseudo-involutions.")
    exhaust_pairs = phase1_exhaust(known, N_EXACT)

    pi_in_exhaust = [p for p in exhaust_pairs if p["is_pseudo_involution"]]
    print(f"\n  PI commutators in exhaustive run: {len(pi_in_exhaust)}")
    for p in pi_in_exhaust:
        pi_i = known[p["i"]]["params"]
        pi_j = known[p["j"]]["params"]
        print(f"    [{p['i']},{p['j']}]  "
              f"a={pi_i}  b={pi_j}  "
              f"in_appell={p['in_appell']}")

    # ---- Phase 2: Train ML classifier ----
    result2 = phase2_train(known, exhaust_pairs)
    if result2 is None or result2[0] is None:
        clf = None
        ml_report = {}
    else:
        clf, X_train, y_train, ml_report = result2

    # ---- Phase 3: Wider grid ----
    wide = phase3_wide_grid(N_WIDE)

    # Deduplicate wide pool against known (by g prefix)
    known_keys = {tuple(int(g) for g in rec["g"][:8]) for rec in known}
    wide_new = [
        r for r in wide
        if tuple(int(x) for x in r["g"][:8]) not in known_keys
    ]
    print(f"  New elements (not in known 120): {len(wide_new)}")

    # Full pool = known (at N_WIDE) + wide_new
    known_wide = load_known(DISC_JSON, N_WIDE)
    full_pool = known_wide + wide_new
    print(f"  Full pool for Phase 4: {len(full_pool)} elements")

    # ---- Phase 4: ML-guided search ----
    pi_guided = phase4_guided_search(clf, full_pool, N_WIDE, ML_THRESHOLD)

    # Deduplicate PI commutators by cg prefix
    seen_cg = set()
    unique_pi = []
    for p in pi_in_exhaust + pi_guided:
        key = tuple(p["cg"][:6])
        if key not in seen_cg:
            seen_cg.add(key)
            unique_pi.append(p)

    # ---- Summary ----
    elapsed = time.time() - t_start
    print("\n" + "=" * 65)
    print("FINAL SUMMARY")
    print("=" * 65)
    print(f"  Known pseudo-involutions used:         {len(known)}")
    print(f"  Exhaustive pairs computed:             {len(exhaust_pairs)}")
    print(f"  PI commutators (exhaustive):           {len(pi_in_exhaust)}")
    print(f"  Wider grid elements generated:         {len(wide)}")
    print(f"  New elements in wider pool:            {len(wide_new)}")
    print(f"  Full pool for ML search:               {len(full_pool)}")
    print(f"  PI commutators (ML-guided):            {len(pi_guided)}")
    print(f"  Unique PI commutators (total):         {len(unique_pi)}")
    print(f"  Wall-clock: {elapsed:.1f}s")

    # ---- Write outputs ----
    summary = {
        "config": {
            "N_exact": N_EXACT,
            "N_wide": N_WIDE,
            "threshold": ML_THRESHOLD,
        },
        "stats": {
            "known_elements": len(known),
            "exhaustive_pairs": len(exhaust_pairs),
            "exhaustive_pi": len(pi_in_exhaust),
            "wide_pool_size": len(full_pool),
            "guided_pi": len(pi_guided),
            "unique_pi_total": len(unique_pi),
            "elapsed_seconds": round(elapsed, 1),
        },
        "ml_report": ml_report,
        "exhaustive_pi_commutators": pi_in_exhaust,
        "guided_pi_commutators": pi_guided,
    }
    (OUT_DIR / "results.json").write_text(
        json.dumps(summary, indent=2, default=str)
    )
    (OUT_DIR / "pi_commutators.json").write_text(
        json.dumps(unique_pi, indent=2, default=str)
    )
    print(f"\nOutputs:")
    print(f"  {(OUT_DIR/'results.json').relative_to(ROOT)}")
    print(f"  {(OUT_DIR/'pi_commutators.json').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
