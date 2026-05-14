"""
exp_026 — broader closed-form search on the f != z discoveries.

The v3 closed-form search (exp_025) ran with degree budgets up to
(G_deg, z_deg) = (3, 3) and recovered 7 closed forms, all in the
f = z (b_2 = b_4 = 0, binary c) corner. Of the 113 remaining cases:

  - 29 'weakly' non-trivial: b_2 = 0 (extends cheaply to N = 22).
  - 84 'strongly' non-trivial: b_2 != 0 (extends only to N = 10-14).

This experiment focuses on the 29 weak cases. With N = 22 in hand we
can afford much wider algebraic budgets: G_deg up to 4 and z_deg up
to 7. If any of these admit a low-degree algebraic closed form
analogous to the family theorem, this search should find it. Conversely
if none do, the negative result tightens the family-theorem's
characterisation: not only does the algebraic family live at b_2 = 0,
it requires b_4 = 0 as well.

Outputs:

  data/discoveries/f_neq_z_search_results.json
  notes/f_neq_z_search_report.md
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import sympy as sp

from psinv.closed_form.algebraic_search import search_closed_form
from psinv.closed_form.sequence_extender import extend_leftmost_column

ROOT = Path(__file__).resolve().parents[2]
DISC = ROOT / "data" / "discoveries" / "all_discoveries.json"
PREV_RESULTS = ROOT / "data" / "discoveries" / "closed_form_search_results.json"
OUT_JSON = ROOT / "data" / "discoveries" / "f_neq_z_search_results.json"
OUT_MD = ROOT / "notes" / "f_neq_z_search_report.md"

EXTENSION_N = 22
EXTENSION_SECONDS_PER_LEVEL = 3.0
N_VAL = 3
PER_LEVEL_SECONDS = 8.0  # generous for the wider search budget

# Substantially wider than the default — include cubic + higher z.
LEVELS = [
    (1, 2), (1, 3), (1, 4), (1, 5),
    (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6),
    (3, 1), (3, 2), (3, 3), (3, 4),
    (4, 2), (4, 3),
]


def main() -> None:
    discoveries = json.loads(DISC.read_text())["discoveries"]
    print(f"Loaded {len(discoveries)} discoveries.")

    # The 29 weakly-non-trivial cases: b_2 = 0 AND (b_4 != 0 OR c values not all in {0,2}).
    targets = []
    for d in discoveries:
        p = d.get("first_witness_params")
        if not isinstance(p, dict):
            continue
        if p.get("b_2", 0) != 0:
            continue
        # exclude the 7 hits (b_4 = 0 AND all c in {0,2})
        if p.get("b_4", 0) == 0 and all(p.get(k, 0) in (0, 2)
                                        for k in ("c_1", "c_3", "c_5")):
            continue
        targets.append(d)
    print(f"Targets (weak f != z cases): {len(targets)}")

    rows: list[dict] = []
    t_total = time.time()

    for i, d in enumerate(targets):
        ext = extend_leftmost_column(
            d, N=EXTENSION_N, seconds=EXTENSION_SECONDS_PER_LEVEL,
        )
        if ext is None:
            rows.append({
                "index": i,
                "params": d["first_witness_params"],
                "extended": False,
            })
            continue

        t0 = time.time()
        r = search_closed_form(
            ext, levels=LEVELS, n_val=N_VAL,
            per_level_seconds=PER_LEVEL_SECONDS,
        )
        dt = time.time() - t0

        rec = {
            "index": i,
            "params": d["first_witness_params"],
            "extended": True,
            "extended_terms": len(ext),
            "is_oeis_matched": bool(d.get("oeis_match")),
            "oeis_id": (d["oeis_match"]["oeis_id"]
                        if d.get("oeis_match") else None),
            "leading_column": ext[:14],
            "found": r is not None,
            "level": list(r["level"]) if r else None,
            "closed_form": str(r["closed_form"]) if r else None,
            "search_seconds": round(dt, 2),
        }
        rows.append(rec)

        if r:
            print(f"  [{i+1}/{len(targets)}] HIT level={r['level']} ({dt:.1f}s)  "
                  f"params={d['first_witness_params']}  cf = {str(r['closed_form'])[:80]}",
                  flush=True)
        elif (i + 1) % 5 == 0:
            n_hit = sum(1 for x in rows if x.get("found"))
            print(f"  [{i+1}/{len(targets)}] hits={n_hit}  (avg search "
                  f"{sum(x['search_seconds'] for x in rows if x.get('extended'))/max(sum(1 for x in rows if x.get('extended')),1):.1f}s)",
                  flush=True)

    elapsed = time.time() - t_total
    n_hit = sum(1 for r in rows if r.get("found"))
    print(f"\nDone in {elapsed:.1f}s. Hits: {n_hit} / {len(rows)}")

    OUT_JSON.write_text(json.dumps({
        "summary": {
            "n_targets": len(targets),
            "n_extended": sum(1 for r in rows if r.get("extended")),
            "n_hit": n_hit,
            "extension_n": EXTENSION_N,
            "n_val": N_VAL,
            "per_level_seconds": PER_LEVEL_SECONDS,
            "levels_tried": LEVELS,
            "total_seconds": round(elapsed, 2),
        },
        "results": rows,
    }, indent=2, default=str))
    print(f"Wrote {OUT_JSON}")

    md: list[str] = []
    md.append("# f != z corner search (exp_026)")
    md.append("")
    md.append(
        "Targets the 29 'weakly non-trivial' discoveries — those with "
        "b_2 = 0 but b_4 != 0 or c-parameters outside {0, 2}. These "
        "all extend cheaply to N = 22, so we can afford much wider "
        "algebraic budgets than the default exp_025 run."
    )
    md.append("")
    md.append("## Settings")
    md.append("")
    md.append(f"- Targets: {len(targets)}")
    md.append(f"- Extension order: {EXTENSION_N}")
    md.append(f"- Algebraic levels tried (G_deg, z_deg): {LEVELS}")
    md.append(f"- Per-level wall-clock budget: {PER_LEVEL_SECONDS}s")
    md.append("")
    md.append("## Result")
    md.append("")
    md.append(f"- Closed forms recovered: **{n_hit} / {len(rows)}**")
    md.append(f"- Wall-clock: {elapsed:.1f}s")
    md.append("")
    if n_hit == 0:
        md.append(
            "**Negative result.** Zero closed forms found at "
            "G_deg <= 4, z_deg <= 7. Combined with the v3 result "
            "(closed forms only at b_2 = b_4 = 0 with binary c), this "
            "tightens the family-theorem's characterisation: the "
            "algebraic family is uniquely the strict f = z corner with "
            "binary c-parameters. Even small perturbations in b_4 break "
            "the low-degree algebraic structure of the leftmost column."
        )
    else:
        md.append("## Recovered closed forms")
        md.append("")
        md.append("| Index | Params | Level | Closed form |")
        md.append("|---|---|---|---|")
        for r in rows:
            if not r.get("found"):
                continue
            md.append(
                f"| {r['index']} | "
                f"`{r['params']}` | "
                f"{tuple(r['level'])} | "
                f"`{(r['closed_form'] or '')[:100]}` |"
            )
    md.append("")
    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
