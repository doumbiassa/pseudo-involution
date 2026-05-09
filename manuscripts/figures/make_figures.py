"""
Generate matplotlib figures for the ML methodology paper.

Outputs:
  manuscripts/figures/lift_comparison.pdf      -- four-arm lift comparison
                                                  bar chart (Table 1 visualised)
  manuscripts/figures/active_learning.pdf      -- per-round AUC and n_train
                                                  during the active-learning
                                                  loop (with honest caveat)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = Path(__file__).parent

# ---------------------------------------------------------------------------
# Figure 1 — four-arm lift comparison (Table 1 visualised)
# ---------------------------------------------------------------------------

methods = [
    "Uniform\nrandom",
    "MLP",
    "GBM\n+ poly",
    "AL-GBM",
    "VAE\nonly",
    "VAE →\nclassifier",
    "Ensemble\n(5 GBMs)",
]
hit_rates = [0.33, 0.54, 0.82, 0.81, 0.21, 0.34, 0.48]
unique = [66, 100, 142, 149, 46, 63, 216]
ks = [200, 200, 200, 200, 250, 200, 500]

# colour by category
colours = ["#888888", "#1f77b4", "#2ca02c", "#9467bd", "#d62728", "#ff7f0e", "#17becf"]

fig, ax1 = plt.subplots(figsize=(8.5, 4.5))
x = np.arange(len(methods))
width = 0.36

# left axis: hit rate
b1 = ax1.bar(x - width / 2, hit_rates, width, label="hit rate",
             color=colours, edgecolor="black", linewidth=0.6)
ax1.set_ylabel("hit rate at $K$", fontsize=11)
ax1.set_ylim(0, 1.0)
ax1.axhline(0.33, color="grey", linestyle=":", linewidth=0.8, alpha=0.7)
ax1.text(len(methods) - 0.5, 0.34, "uniform-random baseline",
         fontsize=8, color="grey", ha="right")

# right axis: unique sequences (lift on this axis)
ax2 = ax1.twinx()
b2 = ax2.bar(x + width / 2, unique, width, label="unique sequences",
             color="white", edgecolor="black", linewidth=0.8, hatch="////")
ax2.set_ylabel("unique sequences found", fontsize=11)
ax2.set_ylim(0, max(unique) * 1.15)

# value labels
for i, (h, u, k) in enumerate(zip(hit_rates, unique, ks)):
    ax1.text(i - width / 2, h + 0.015, f"{h:.2f}",
             ha="center", va="bottom", fontsize=8.5)
    ax2.text(i + width / 2, u + 2, f"{u}",
             ha="center", va="bottom", fontsize=8.5)
    ax1.text(i, -0.06, f"K={k}", ha="center", va="top",
             fontsize=8, color="grey", transform=ax1.get_xaxis_transform())

ax1.set_xticks(x)
ax1.set_xticklabels(methods, fontsize=10)
ax1.set_title("Discovery efficiency on the {-2..2}^5 = 3{,}125 grid"
              " at equal verification compute",
              fontsize=11)

# combined legend
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right",
           fontsize=9, framealpha=0.95)

ax1.grid(axis="y", linestyle=":", alpha=0.3)
ax1.set_axisbelow(True)

plt.tight_layout()
out1 = FIG_DIR / "lift_comparison.pdf"
plt.savefig(out1, bbox_inches="tight", dpi=150)
plt.close(fig)
print(f"Wrote {out1}")

# ---------------------------------------------------------------------------
# Figure 2 — active-learning convergence
# ---------------------------------------------------------------------------

al_results = json.loads(
    (ROOT / "experiments/exp_014_active_learning/results.json").read_text()
)
rounds = [r["round"] for r in al_results["rounds"]]
n_train_after = [r["n_train_after"] for r in al_results["rounds"]]
n_new_pos = [r["new_positives"] for r in al_results["rounds"]]
test_auc = [r["test_auc"] for r in al_results["rounds"]]

# Append round "P" for production filter test (exp_015)
prod_results = json.loads(
    (ROOT / "experiments/exp_015_active_learning_filter/results.json").read_text()
)

fig, ax1 = plt.subplots(figsize=(8.5, 4.5))
x = np.array(rounds)

# left axis: n_train (bars)
ax1.bar(x, n_train_after, width=0.6, color="#cce0ff", edgecolor="black",
        linewidth=0.6, label="cumulative training samples (after round)")
ax1.set_xlabel("active-learning round", fontsize=11)
ax1.set_ylabel("training set size (cumulative)", fontsize=11)
ax1.set_xticks(x)
ax1.set_ylim(0, max(n_train_after) * 1.18)

# annotate new positives per round
for xi, n_after, n_new in zip(x, n_train_after, n_new_pos):
    ax1.text(xi, n_after + 30, f"+{n_new} new pos",
             ha="center", va="bottom", fontsize=8, color="#1f77b4")

# right axis: per-round test AUC (line)
ax2 = ax1.twinx()
ax2.plot(x, test_auc, marker="o", color="#d62728", linewidth=1.5,
         label="per-round test AUC (with caveat)")
ax2.set_ylabel("test AUC", fontsize=11, color="#d62728")
ax2.tick_params(axis="y", labelcolor="#d62728")
ax2.set_ylim(0.5, 1.0)

# horizontal reference line: baseline (round-0) production lift
prod_lift = prod_results["AL_GBM_top_K"]["hit_rate"] / 0.33
ax2.axhline(0.853, color="grey", linestyle=":", linewidth=0.8, alpha=0.7)
ax2.text(0.05, 0.86, "baseline GBM AUC 0.853",
         transform=ax2.get_yaxis_transform(),
         fontsize=8, color="grey", va="bottom")

# value labels on AUC line
for xi, a in zip(x, test_auc):
    ax2.text(xi, a + 0.015, f"{a:.3f}", ha="center", va="bottom",
             fontsize=8.5, color="#d62728")

ax1.set_title("Active-learning loop: training-set growth and per-round AUC\n"
              f"(production-filter lift after 4 rounds: "
              f"{prod_results['hit_rate_lift']:.2f}x over uniform random)",
              fontsize=11)

# Combined legend
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left",
           fontsize=9, framealpha=0.95)

# Caveat caption (manually as a footnote-style annotation)
ax1.text(0.5, -0.18,
         "Caveat: per-round AUC is computed on a fresh stratified test split each round, "
         "so values are not directly comparable across rounds; the production-filter\n"
         "lift in exp_015 ($K{=}200$ on $\\{-2..2\\}^5$) is the apples-to-apples metric.",
         transform=ax1.transAxes, ha="center", va="top", fontsize=8.5,
         color="grey", style="italic")

plt.tight_layout()
out2 = FIG_DIR / "active_learning.pdf"
plt.savefig(out2, bbox_inches="tight", dpi=150)
plt.close(fig)
print(f"Wrote {out2}")
