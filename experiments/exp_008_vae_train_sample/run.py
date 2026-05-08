"""
Phase 2B — train VAE on positive samples, generate candidates, verify.

Setup
-----
- Training data: 208 positive (integer_g) samples from the c-grid.
- Architecture: 5 -> 16 -> (mu, logvar) -> 3 -> 16 -> 5.
- Sampling: z ~ N(0, I), decode, undo standardisation, ROUND TO NEAREST INTEGER.

Comparison
----------
We sample N candidates from the VAE, deduplicate, verify with the recursion,
and report:
  - hit rate (integer_g among samples)
  - unique sequence count
  - novelty (how many of these were not seen in the training grid?)

The classifier-filter run (exp_007) gave us a benchmark: 108 hits / 200 = 54%
with 100 unique sequences. The VAE complements this by generating candidates
the grid sweep cannot reach.
"""
from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

from psinv import make_pseudo_involution
from psinv.data.dataset import GridDataset
from psinv.model.vae import VAE, VAEConfig, train_vae
from psinv.search.grid import coefficient_tuple, is_integer_polynomial

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
DATA_PATH = ROOT / "data" / "discoveries" / "training_grid_v1.json"
N = 8
N_SAMPLES = 800     # raw VAE samples; deduped before verifying
SEED = 0


def main() -> None:
    print(f"Loading training set from {DATA_PATH} ...")
    payload = json.loads(DATA_PATH.read_text())
    ds = GridDataset.from_json(payload)
    X_pos = ds.X[ds.y == 1]
    print(f"  positive samples: {X_pos.shape[0]}")

    config = VAEConfig(
        in_dim=5, hidden=16, latent_dim=3, beta=0.1,
        lr=1e-3, batch_size=16, max_epochs=500, patience=40, seed=SEED,
    )
    print(f"\nTraining VAE on positive samples ...")
    model, result = train_vae(X_pos, config=config, save_path=EXP_DIR / "vae.pt")
    print(f"  best val loss: {result.best_val_loss:.4f}  (epoch {result.best_epoch})")

    # Sample
    print(f"\nSampling {N_SAMPLES} candidates from VAE ...")
    raw = model.sample(N_SAMPLES, mean=result.feature_mean, std=result.feature_std)
    rounded = np.rint(raw).astype(int)
    print(f"  raw values: min {raw.min():.2f}  max {raw.max():.2f}  "
          f"mean {raw.mean():.2f}")

    # Dedupe & limit range to {-3..3} (sane bounds)
    deduped = []
    seen = set()
    for row in rounded:
        if any(abs(v) > 3 for v in row):
            continue
        key = tuple(row.tolist())
        if key in seen:
            continue
        seen.add(key)
        deduped.append(key)
    print(f"  unique in-range candidates: {len(deduped)}")

    # Verify
    print(f"\nVerifying {len(deduped)} candidates ...")
    start = time.time()
    train_seen = {tuple(row.tolist()) for row in ds.X.astype(int)}
    n_int = 0
    n_novel_param = 0
    unique_sequences = set()
    novel_in_oeis_sense = []  # candidate (params, leftmost) for follow-up
    for params in deduped:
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
        if params not in train_seen:
            n_novel_param += 1
        leftmost = coefficient_tuple(g, N)
        unique_sequences.add(leftmost)

    elapsed = time.time() - start
    print(f"\nDone in {elapsed:.1f}s")
    print(f"  integer_g hits:                     {n_int} / {len(deduped)}")
    print(f"  with parameters NOT in training grid: {n_novel_param} / {len(deduped)}")
    print(f"  unique integer-g sequences:           {len(unique_sequences)}")

    out = {
        "config": config.__dict__,
        "n_train_positive": int(X_pos.shape[0]),
        "n_samples_raw": N_SAMPLES,
        "n_samples_deduped": len(deduped),
        "integer_g_hits": n_int,
        "hit_rate": n_int / max(len(deduped), 1),
        "unique_sequences": len(unique_sequences),
        "novel_param_count": n_novel_param,
        "best_val_loss": result.best_val_loss,
        "best_epoch": result.best_epoch,
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(out, indent=2, default=str))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
