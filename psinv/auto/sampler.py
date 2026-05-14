"""
Adaptive sampler for the autonomous research runner.

The sampler maintains a probability distribution over each parameter
axis (b_2, b_4, c_1, c_3, c_5). Initially uniform over a discrete
grid. After every successful discovery (integer-coefficient
pseudo-involution), the winning parameter tuple is fed back and the
distribution updates: the values that participated in the win get a
small bump in weight.

The result is an "on-line learning" sampler: in the long run it
concentrates on the productive regions of parameter space without
ever excluding the unproductive ones (so it can still find rare
discoveries outside the productive zone).

This is genuinely a machine-learning component, though a simple one:
empirical-Bayes update with a Dirichlet prior, no neural net required.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field


PARAM_AXES = ("b_2", "b_4", "c_1", "c_3", "c_5")
DEFAULT_GRID = {
    "b_2": (-2, -1, 0, 1, 2),
    "b_4": (-2, -1, 0, 1, 2),
    "c_1": (-2, -1, 0, 1, 2),
    "c_3": (-2, -1, 0, 1, 2),
    "c_5": (-2, -1, 0, 1, 2),
}


@dataclass
class AdaptiveSampler:
    """A one-axis-at-a-time weighted sampler over a finite integer grid."""
    grid: dict[str, tuple[int, ...]] = field(
        default_factory=lambda: dict(DEFAULT_GRID)
    )
    # Pseudocounts (Dirichlet prior). Initially 1 for every grid value.
    weights: dict[str, dict[int, float]] = field(init=False)
    bonus: float = 1.0  # per-axis bonus added on each successful hit
    rng: random.Random = field(default_factory=random.Random)

    def __post_init__(self):
        self.weights = {
            axis: {v: 1.0 for v in self.grid[axis]}
            for axis in self.grid
        }

    def sample(self) -> dict[str, int]:
        """Draw one parameter tuple."""
        out: dict[str, int] = {}
        for axis in self.grid:
            ws = self.weights[axis]
            values = list(ws.keys())
            wlist = [ws[v] for v in values]
            out[axis] = self.rng.choices(values, weights=wlist, k=1)[0]
        return out

    def record_hit(self, params: dict[str, int]) -> None:
        """Bump the weight of each axis's chosen value on a successful hit."""
        for axis, v in params.items():
            if axis in self.weights and v in self.weights[axis]:
                self.weights[axis][v] += self.bonus

    def snapshot(self) -> dict:
        """Return current weights for logging / inspection."""
        return {
            axis: {int(v): round(w, 3) for v, w in self.weights[axis].items()}
            for axis in self.weights
        }
