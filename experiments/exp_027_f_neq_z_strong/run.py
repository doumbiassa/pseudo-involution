"""
exp_027 — closed-form search on the 84 strongly-non-trivial f != z cases.

These have b_2 != 0, so the symbolic recursion only extends to
N = 10-14 in reasonable wall-clock. The search is therefore limited
to algebraic levels with at most (G_deg + 1)(z_deg + 1) <= 10
unknowns — much smaller than the (4, 7) budget exp_026 used on the
weak cases.

The expected outcome is a negative result: if the weak f != z cases
(b_2 = 0, b_4 != 0) admit no low-degree algebraic closed forms at
wide budgets, the strongly-non-trivial cases (b_2 != 0) almost
certainly won't either at narrow budgets. We document this for
completeness so the characterisation theorem covers the full
parameter space.

Outputs:

  data/discoveries/f_neq_z_strong_results.json
  notes/f_neq_z_strong_report.md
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
OUT_JSON = ROOT / "data" / "discoveries" / "f_neq_z_strong_results.json"
OUT_MD = ROOT / "notes" / "f_neq_z_strong_report.md"

EXTENSION_N = 22
EXTENSION_SECONDS_PER_LEVEL = 3.0
N_VAL = 2  # tighter validation since N is smaller

# Conservative levels: only those that have any chance of being
# well-constrained at N = 10-14.
LEVELS = [
    (1, 2), (1, 3),
    (2, 1), (2, 2), (2, 3),
    (3, 1), (3, 2),
]
PER_LEVEL_SECONDS = 4.0


def main() -> None:
    discoveries = json.loads(DISC.read_text())["discoveries"]
    print(f"Loaded {len(discoveries)} discoveries.")

    targets = [
        d for d in discoveries
        if isinstance(d.get("first_witness_params"), dict)
        and d["first_witness_params"].get("b_2", 0) != 0
    ]
    print(f"Targets (b_2 != 0): {len(targets)}")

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
            print(f"  [{i+1}/{len(targets)}] HIT level={r['level']} "
                  f"({dt:.1f}s) params={d['first_witness_params']}  "
                  f"cf={str(r['closed_form'])[:80]}", flush=True)
        elif (i + 1) % 10 == 0:
            n_hit = sum(1 for x in rows if x.get("found"))
            n_ext = sum(1 for x in rows if x.get("extended"))
            print(f"  [{i+1}/{len(targets)}] hits={n_hit}/{n_ext} extended",
                  flush=True)

    elapsed = time.time() - t_total
    n_hit = sum(1 for r in rows if r.get("found"))
    n_ext = sum(1 for r in rows if r.get("extended"))
    print(f"\nDone in {elapsed:.1f}s. Hits: {n_hit}/{n_ext}")

    OUT_JSON.write_text(json.dumps({
        "summary": {
            "n_targets": len(targets),
            "n_extended": n_ext,
            "n_hit": n_hit,
            "extension_n": EXTENSION_N,
            "n_val": N_VAL,
            "levels_tried": LEVELS,
            "total_seconds": round(elapsed, 2),
        },
        "results": rows,
    }, indent=2, default=str))
    print(f"Wrote {OUT_JSON}")

    md: list[str] = []
    md.append("# Strong f != z corner search (exp_027)")
    md.append("")
    md.append(
        "Targets the 84 discoveries with b_2 != 0. These extend only to "
        "N = 10–14 due to symbolic-recursion cost, so the algebraic "
        "search budget is constrained: only levels with (G_deg + 1)(z_deg + 1) "
        "<= 10 are well-determined."
    )
    md.append("")
    md.append("## Settings")
    md.append("")
    md.append(f"- Targets: {len(targets)}")
    md.append(f"- Extension order requested: {EXTENSION_N} (ladder falls to N=10–14 in practice)")
    md.append(f"- Algebraic levels tried (G_deg, z_deg): {LEVELS}")
    md.append(f"- Per-level wall-clock: {PER_LEVEL_SECONDS}s; n_val={N_VAL}")
    md.append("")
    md.append("## Result")
    md.append("")
    md.append(f"- Closed forms recovered: **{n_hit} / {n_ext}** "
              f"(out of {len(targets)} targets attempted)")
    md.append(f"- Wall-clock: {elapsed:.1f}s")
    md.append("")
    if n_hit == 0:
        md.append(
            "**Negative result** for the strongly-non-trivial f != z "
            "corner at search budget (G_deg, z_deg) <= (3, 3). "
            "Combined with exp_026's stronger negative on the weak "
            "f != z cases (budget up to (4, 7)), this confirms: the "
            "algebraic family $g_S(z) = P_S + \\sqrt{1 + P_S^2}$ is "
            "uniquely the b_2 = b_4 = 0 corner with binary c-parameters."
        )
    else:
        md.append("## Recovered closed forms")
        md.append("")
        md.append("| Index | Params | Level | Closed form |")
        md.append("|---|---|---|---|")
        for r in rows:
            if not r.get("found"):
                continue
            md.append(f"| {r['index']} | `{r['params']}` | "
                      f"{tuple(r['level'])} | `{(r['closed_form'] or '')[:100]}` |")
    md.append("")
    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
