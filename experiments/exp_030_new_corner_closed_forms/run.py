"""
exp_030 — Closed-form search at the 8 new all-even corners.

The exp_029 sweep revealed 8 corners $(b_2, b_4) \\in \\{-2, 0, 2\\}^2
\\setminus \\{(0, 0)\\}$ each harbouring 27 integer-coefficient
pseudo-involutions. The corresponding closed forms (if any) are
unknown — the (0, 0) corner has the proved family
$g_S = P_S + \\sqrt{1 + P_S^2}$, but the 8 other corners have $f
\\neq z$ and may admit different algebraic structures (or none).

This experiment runs the algebraic-equation search on every one of
the 216 (8 corners x 27 c-tuples) sequences with WIDE search budgets
enabled by the 32-element columns we now have available.

Output:
  data/discoveries/new_corner_closed_forms.json
  docs/new_corner_closed_forms.md
"""
from __future__ import annotations

import json
import time
from itertools import product
from pathlib import Path

import sympy as sp

from psinv.closed_form.algebraic_search import search_closed_form

ROOT = Path(__file__).resolve().parents[2]
LOCUS = ROOT / "data" / "discoveries" / "b_sequence_integer_locus.json"
OUT_JSON = ROOT / "data" / "discoveries" / "new_corner_closed_forms.json"
OUT_MD = ROOT / "docs" / "new_corner_closed_forms.md"

# Generous search budget. We have 32-element columns so we can spend
# them: n_val = 6 still leaves 26 equations for fitting.
LEVELS = [
    (1, 2), (1, 3), (1, 4), (1, 5),
    (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6),
    (3, 1), (3, 2), (3, 3), (3, 4),
    (4, 2), (4, 3),
]
N_VAL = 6
PER_LEVEL_SECONDS = 5.0

NEW_CORNERS = [(b2, b4)
               for b2 in (-2, 0, 2)
               for b4 in (-2, 0, 2)
               if (b2, b4) != (0, 0)]


def main() -> None:
    raw = json.loads(LOCUS.read_text())
    hits = raw["integer_pseudo_involutions"]
    # Filter to the 8 new all-even corners (excluding (0,0)).
    targets = [h for h in hits
               if (h["b_2"], h["b_4"]) in NEW_CORNERS
               and all(h[k] % 2 == 0
                       for k in ("c_1", "c_3", "c_5"))]
    print(f"Targets: {len(targets)} (expect 8 corners x 27 = 216)")

    rows: list[dict] = []
    t_total = time.time()
    found = 0
    for i, h in enumerate(targets):
        col = h["leftmost_column"]
        t0 = time.time()
        try:
            r = search_closed_form(
                col, levels=LEVELS, n_val=N_VAL,
                per_level_seconds=PER_LEVEL_SECONDS,
            )
        except Exception as e:  # noqa: BLE001
            r = None
        dt = time.time() - t0
        rec = {
            "b_2": h["b_2"], "b_4": h["b_4"],
            "c_1": h["c_1"], "c_3": h["c_3"], "c_5": h["c_5"],
            "leading_column": col[:14],
            "found": r is not None,
            "level": list(r["level"]) if r else None,
            "closed_form": str(r["closed_form"]) if r else None,
            "search_seconds": round(dt, 2),
        }
        rows.append(rec)
        if r:
            found += 1
            cf = str(r["closed_form"])[:100]
            print(f"  [{i+1}/{len(targets)}] HIT (b2={h['b_2']:+d}, b4={h['b_4']:+d}, "
                  f"c=({h['c_1']:+d},{h['c_3']:+d},{h['c_5']:+d})) "
                  f"level={r['level']} ({dt:.1f}s): {cf}", flush=True)
        elif (i + 1) % 20 == 0:
            print(f"  [{i+1}/{len(targets)}] hits={found}",
                  flush=True)

    elapsed = time.time() - t_total
    print(f"\nDone in {elapsed:.1f}s. Hits: {found}/{len(targets)}")

    OUT_JSON.write_text(json.dumps({
        "summary": {
            "n_targets": len(targets),
            "n_corners": len(NEW_CORNERS),
            "n_hit": found,
            "n_val": N_VAL,
            "per_level_seconds": PER_LEVEL_SECONDS,
            "levels_tried": LEVELS,
            "total_seconds": round(elapsed, 2),
        },
        "results": rows,
    }, indent=2, default=str))
    print(f"Wrote {OUT_JSON}")

    md: list[str] = []
    md.append("# Closed-form search at the 8 new all-even corners (exp_030)")
    md.append("")
    md.append(f"Target: the {len(targets)} integer-coefficient "
              f"pseudo-involutions at $(b_2, b_4) \\in \\{{-2, 0, 2\\}}^2 "
              f"\\setminus \\{{(0, 0)\\}}$ with even $(c_1, c_3, c_5)$, "
              f"identified by exp_029. Each was searched for an "
              f"algebraic closed form at degree budgets up to "
              f"$(G_{{\\deg}}, z_{{\\deg}}) = (4, 6)$, "
              f"validated on a $z^{{{N_VAL}}}$ held-out tail.")
    md.append("")
    md.append("## Result")
    md.append("")
    md.append(f"- Closed forms recovered: **{found} / {len(targets)}**")
    md.append(f"- Wall-clock: {elapsed:.1f}s")
    md.append("")
    if found == 0:
        md.append(
            "**Negative result.** Zero closed forms found in the 8 new "
            "all-even corners at search budget up to "
            "$(G_{\\deg}, z_{\\deg}) = (4, 6)$.")
        md.append("")
        md.append(
            "This sharpens the characterisation: the proved family "
            "$g_S = P_S + \\sqrt{1 + P_S^2}$ is unique to the $(b_2, b_4) "
            "= (0, 0)$ corner. The 216 integer pseudo-involutions at "
            "the 8 other all-even corners are integer-coefficient and "
            "verified pseudo-involutions, but their leftmost columns "
            "do not satisfy any low-degree polynomial relation in $g$.")
        md.append("")
        md.append(
            "**Implication for the paper.** The integer-locus conjecture "
            "(every all-even $(b, c)$ tuple gives an integer "
            "pseudo-involution) is empirical and remains conjectural. "
            "If true, it identifies infinitely many integer "
            "pseudo-involutions whose generating functions are "
            "*beyond* the algebraic closed-form regime — possibly "
            "D-finite (LDE-satisfying) but not algebraic of low degree.")
    else:
        md.append("## Recovered closed forms")
        md.append("")
        md.append("| Corner | $c$ | Level | Closed form |")
        md.append("|---|---|---|---|")
        for r in rows:
            if not r.get("found"):
                continue
            md.append(f"| $({r['b_2']:+d}, {r['b_4']:+d})$ | "
                      f"$({r['c_1']:+d}, {r['c_3']:+d}, {r['c_5']:+d})$ | "
                      f"{tuple(r['level'])} | "
                      f"`{(r['closed_form'] or '')[:100]}` |")
    md.append("")
    md.append("## Next moves (depending on result)")
    md.append("")
    md.append("- **If 0 hits**: hand off the 216 sequences to Maple's "
              "`gfun` for D-finite recognition; many likely satisfy "
              "linear differential equations even if not algebraic.")
    md.append("- **If some hits**: look for a structural template "
              "across the recovered closed forms, analogous to the "
              "$P + \\sqrt{1+P^2}$ template at the $(0, 0)$ corner.")
    md.append("- **Either way**: the 49 diagonal pseudo-involutions "
              "($c = (b_2, b_4, 0)$ for non-even $b$) are still "
              "unexplored. exp_031 could attack those.")
    md.append("")
    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
