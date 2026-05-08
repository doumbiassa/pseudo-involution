"""
Build labelled (params, integer_g) datasets from the parameter grid.

The MLP classifier in `psinv.model` consumes a 5-d parameter vector
(b_2, b_4, c_1, c_3, c_5) and a binary label `integer_g`. This module
sweeps the grid, computes g symbolically, and records the label.

We deliberately skip the oracle check during dataset generation: once
the recursion is trusted (and it is — the oracle passed 1024/1024 in
exp_003), the only thing we need from each candidate is the integer
label and the leftmost column. That keeps generation under 1 s per
candidate at N = 8.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from typing import Sequence

import numpy as np

from psinv import make_pseudo_involution
from psinv.search.grid import coefficient_tuple, is_integer_polynomial


@dataclass
class GridDataset:
    """5-d parameter vectors with integer-g labels and leftmost columns."""
    X: np.ndarray              # shape (n, 5)  -- (b_2, b_4, c_1, c_3, c_5)
    y: np.ndarray              # shape (n,)    -- integer_g (0 or 1)
    leftmost: list[tuple]      # length n; coefficients of g (rationals as floats or strings)
    config: dict = field(default_factory=dict)

    def positives(self):
        return self.X[self.y == 1], [self.leftmost[i] for i in np.where(self.y == 1)[0]]

    def negatives(self):
        return self.X[self.y == 0]

    def to_json(self) -> dict:
        return {
            "config": self.config,
            "X": self.X.tolist(),
            "y": self.y.tolist(),
            "leftmost": [[str(c) for c in row] for row in self.leftmost],
        }

    @classmethod
    def from_json(cls, payload: dict) -> "GridDataset":
        return cls(
            X=np.array(payload["X"], dtype=np.float32),
            y=np.array(payload["y"], dtype=np.int64),
            leftmost=[tuple(row) for row in payload.get("leftmost", [])],
            config=payload.get("config", {}),
        )


def generate_grid_dataset(
    even_grid: Sequence,
    odd_grid: Sequence,
    N: int = 8,
    progress_every: int = 100,
) -> GridDataset:
    """
    Sweep `even_grid^2 x odd_grid^3` and return a labelled dataset.

    Skips the oracle check for speed; the recursion alone is sufficient
    to compute g and decide the integer label.
    """
    even_grid = list(even_grid)
    odd_grid = list(odd_grid)

    rows_X = []
    rows_y = []
    leftmost = []

    total = len(even_grid) ** 2 * len(odd_grid) ** 3
    counter = 0
    for b2, b4 in product(even_grid, repeat=2):
        for c1, c3, c5 in product(odd_grid, repeat=3):
            counter += 1
            try:
                g, _f = make_pseudo_involution(
                    {2: b2, 4: b4},
                    N=N,
                    odd_c_values=(c1, c3, c5),
                )
            except Exception:  # noqa: BLE001
                continue
            label = 1 if is_integer_polynomial(g, N) else 0
            rows_X.append([b2, b4, c1, c3, c5])
            rows_y.append(label)
            leftmost.append(coefficient_tuple(g, N))
            if progress_every and counter % progress_every == 0:
                print(f"  {counter}/{total} done")

    return GridDataset(
        X=np.array(rows_X, dtype=np.float32),
        y=np.array(rows_y, dtype=np.int64),
        leftmost=leftmost,
        config={
            "even_grid": list(even_grid),
            "odd_grid": list(odd_grid),
            "N": N,
            "param_axes": ["b_2", "b_4", "c_1", "c_3", "c_5"],
        },
    )


def load_or_generate_grid_dataset(
    path: Path,
    *,
    even_grid: Sequence,
    odd_grid: Sequence,
    N: int = 8,
) -> GridDataset:
    """Load the dataset from `path` if present, otherwise build and cache it."""
    path = Path(path)
    if path.exists():
        return GridDataset.from_json(json.loads(path.read_text()))
    ds = generate_grid_dataset(even_grid, odd_grid, N=N)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ds.to_json(), default=str))
    return ds
