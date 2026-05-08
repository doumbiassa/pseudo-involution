"""
Phase 2C — hybrid: VAE proposes, classifier scores, top-K verified.

Pipeline
--------
1. VAE samples M candidates (large M, e.g. 4000).
2. Round to nearest integer; dedupe; restrict to a sane parameter range.
3. Score every candidate with the trained classifier (instant).
4. Verify the top-K (K = 200) symbolically.

Comparison (all at K = 200, equal verification compute)
------------------------------------------------------
  arm A:  uniform random over {-2..2}^5     (exp_007)        66 hits / 66 unique
  arm B:  classifier-top-K over {-2..2}^5    (exp_007)       108 hits / 100 unique
  arm C:  VAE-only sample (no classifier)    (exp_008)        53 hits / 46 unique
  arm D:  VAE -> classifier-top-K (this run)               <- to be measured

If arm D beats arm B, the hybrid is the headline of the ML paper.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch

from psinv import make_pseudo_involution
from psinv.data.dataset import GridDataset
from psinv.model.classifier import Classifier
from psinv.model.vae import VAE
from psinv.search.grid import coefficient_tuple, is_integer_polynomial

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
CLASSIFIER_PATH = ROOT / "experiments/exp_006_classifier_train/model.pt"
VAE_PATH = ROOT / "experiments/exp_008_vae_train_sample/vae.pt"
TRAIN_PATH = ROOT / "data/discoveries/training_grid_v1.json"
M = 4000        # raw VAE samples
K = 200         # final K to verify
N = 8
SEED = 0


def load_classifier():
    ckpt = torch.load(CLASSIFIER_PATH, weights_only=False, map_location="cpu")
    model = Classifier(in_dim=5,
                       hidden=tuple(ckpt["config"]["hidden"]),
                       dropout=ckpt["config"]["dropout"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, ckpt["feature_mean"], ckpt["feature_std"]


def load_vae():
    ckpt = torch.load(VAE_PATH, weights_only=False, map_location="cpu")
    model = VAE(in_dim=ckpt["config"]["in_dim"],
                hidden=ckpt["config"]["hidden"],
                latent_dim=ckpt["config"]["latent_dim"])
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model, ckpt["feature_mean"], ckpt["feature_std"]


def main() -> None:
    torch.manual_seed(SEED)
    np.random.seed(SEED)

    print("Loading classifier and VAE ...")
    clf, clf_mean, clf_std = load_classifier()
    vae, vae_mean, vae_std = load_vae()

    print(f"\nSampling {M} raw candidates from VAE ...")
    raw = vae.sample(M, mean=vae_mean, std=vae_std)
    rounded = np.rint(raw).astype(int)
    print(f"  raw range: [{raw.min():.2f}, {raw.max():.2f}]")

    # Dedupe & limit range
    seen = set()
    candidates = []
    for row in rounded:
        if any(abs(v) > 3 for v in row):
            continue
        key = tuple(row.tolist())
        if key in seen:
            continue
        seen.add(key)
        candidates.append(key)
    print(f"  unique in-range deduped: {len(candidates)}")

    if len(candidates) < K:
        print(f"  WARNING: only {len(candidates)} unique candidates; K={K} too large.")
        # Pad with classifier-top from a uniform grid to be honest about the comparison
        from itertools import product
        grid = list(product(range(-2, 3), repeat=5))
        # remove already-in-set
        extras = [c for c in grid if c not in seen]
        # we'll let the classifier sort merged set
        candidates = candidates + extras

    # Score with classifier
    X = np.array(candidates, dtype=np.float32)
    proba = clf.predict_proba(X, mean=clf_mean, std=clf_std)
    print(f"  classifier scores: min {proba.min():.3f}  max {proba.max():.3f}  "
          f"mean {proba.mean():.3f}")

    order = np.argsort(-proba)[:K]
    top_K = [candidates[i] for i in order]

    # Reference: training-grid params (so we can label novelty)
    payload = json.loads(TRAIN_PATH.read_text())
    ds = GridDataset.from_json(payload)
    train_params = {tuple(row.tolist()) for row in ds.X.astype(int)}

    # Verify top K
    print(f"\nVerifying top-{K} ...")
    start = time.time()
    n_int = 0
    n_novel_param = 0
    unique_sequences = set()
    for params in top_K:
        b2, b4, c1, c3, c5 = params
        try:
            g, _f = make_pseudo_involution(
                {2: int(b2), 4: int(b4)},
                N=N,
                odd_c_values=(int(c1), int(c3), int(c5)),
            )
        except Exception:  # noqa: BLE001
            continue
        if not is_integer_polynomial(g, N):
            continue
        n_int += 1
        if params not in train_params:
            n_novel_param += 1
        unique_sequences.add(coefficient_tuple(g, N))

    elapsed = time.time() - start
    print(f"\n  integer_g hits:                     {n_int} / {K}")
    print(f"  with parameters NOT in training grid: {n_novel_param} / {K}")
    print(f"  unique integer-g sequences:           {len(unique_sequences)}")
    print(f"  elapsed:                              {elapsed:.1f}s")

    # Side-by-side
    print()
    print("=" * 60)
    print(f"{'arm':<35}  {'hits':>8}  {'unique':>8}  {'rate':>6}")
    print("-" * 60)
    print(f"{'A: uniform random K=200 (exp_007)':<35}  {66:>8}  {66:>8}  {66/200:>6.2f}")
    print(f"{'B: classifier-top K=200 (exp_007)':<35}  {108:>8}  {100:>8}  {108/200:>6.2f}")
    print(f"{'C: VAE-only ~250 (exp_008)':<35}  {53:>8}  {46:>8}  {53/250:>6.2f}")
    print(f"{'D: VAE -> classifier-top K=200':<35}  {n_int:>8}  {len(unique_sequences):>8}  {n_int/K:>6.2f}")
    print("=" * 60)

    out = {
        "config": {"M": M, "K": K, "N": N, "seed": SEED},
        "n_unique_in_range": len(candidates),
        "integer_g_hits": n_int,
        "hit_rate": n_int / K,
        "unique_sequences": len(unique_sequences),
        "novel_param_count": n_novel_param,
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
