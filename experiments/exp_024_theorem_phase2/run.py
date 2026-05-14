"""
Phase 2 of automatic theorem generation: closed-form recognition for
the one-parameter families produced by Phase 1.

For each of the 25 verified parametric families, try in this order:

  (a) rational fit  G(a, z) = P(a, z) / Q(a, z), polynomial in a, z.
  (b) algebraic fit R(a, z, G) = 0, polynomial in a, z, G.

For each fit, validate by extrapolation: fit on the first n_fit
coefficients in z, require the same identity to hold on a held-out
tail of n_val coefficients. Each family is built to truncation N
sufficient for n_fit + n_val.

Outputs:

  data/discoveries/auto_theorems_phase2.json       machine-readable
  notes/auto_theorems_phase2.md                    human-readable
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import sympy as sp

from psinv.theorems.cluster_detector import detect_one_param_clusters
from psinv.theorems.conjecture_generator import build_symbolic_family
from psinv.theorems.closed_form_fitter import (
    fit_algebraic_in_z,
    fit_rational_in_z,
)

ROOT = Path(__file__).resolve().parents[2]
DISC = ROOT / "data" / "discoveries" / "all_discoveries.json"
PHASE1 = ROOT / "data" / "discoveries" / "auto_theorems_phase1.json"
OUT_JSON = ROOT / "data" / "discoveries" / "auto_theorems_phase2.json"
OUT_MD = ROOT / "notes" / "auto_theorems_phase2.md"

# Generous-but-bounded budgets. The series for f and g are built to
# TRUNCATION_N = N_FIT + N_VAL coefficients.
N_FIT = 12
N_VAL = 4
TRUNCATION_N = N_FIT + N_VAL - 1  # = 15

# Increasing algebraic budgets. Each level is (G_deg, z_deg, a_deg).
# Tried in order; first successful fit wins.
ALG_LEVELS = [
    (2, 2, 2),
    (2, 3, 2),
    (3, 2, 2),
    (3, 3, 3),
    (2, 4, 4),
    (4, 3, 3),
]


def _format_for_md(expr) -> str:
    return sp.sstr(sp.simplify(expr))


def _try_family(family: dict) -> dict:
    """Run rational and algebraic fits on g(a, z) and f(a, z)."""
    a = family["a"]
    g = family["g"]
    f = family["f"]
    out: dict = {"g_fit": None, "f_fit": None}

    for label, expr in (("g", g), ("f", f)):
        result = None

        # 1. Rational
        t0 = time.time()
        rat = fit_rational_in_z(expr, a, n_fit=N_FIT, n_val=N_VAL, max_q=5)
        dt_rat = time.time() - t0
        if rat:
            result = {
                "kind": "rational",
                "P": _format_for_md(rat["P"]),
                "Q": _format_for_md(rat["Q"]),
                "expr": _format_for_md(rat["expr"]),
                "degrees": list(rat["degrees"]),
                "n_validation": rat["n_validation"],
                "seconds": round(dt_rat, 2),
            }
        else:
            # 2. Algebraic, escalating
            t0 = time.time()
            alg = None
            level_used = None
            for level in ALG_LEVELS:
                alg = fit_algebraic_in_z(
                    expr, a,
                    n_fit=N_FIT, n_val=N_VAL,
                    G_deg=level[0], z_deg=level[1], a_deg=level[2],
                )
                if alg:
                    level_used = level
                    break
            dt_alg = time.time() - t0
            if alg:
                rel = _format_for_md(alg["relation"])
                result = {
                    "kind": "algebraic",
                    "relation": rel,
                    "G_symbol": str(alg["G_symbol"]),
                    "level": list(level_used),
                    "n_validation": alg["n_validation"],
                    "seconds": round(dt_alg, 2),
                }

        out[f"{label}_fit"] = result
    return out


def main() -> None:
    data = json.loads(DISC.read_text())
    discoveries = data["discoveries"]
    print(f"Loaded {len(discoveries)} discoveries.")

    phase1 = json.loads(PHASE1.read_text())
    phase1_records = {r["conjecture_id"]: r for r in phase1["theorems"]}
    print(f"Loaded {len(phase1_records)} Phase-1 records.")

    clusters = detect_one_param_clusters(discoveries, min_size=3)
    print(f"Detected {len(clusters)} clusters.")

    results: list[dict] = []
    t_total = time.time()
    for i, cluster in enumerate(clusters):
        cid_prefix = "PF" + f"{i:03d}"
        # Locate the matching Phase-1 record by index.
        # (clusters are in the same order as Phase 1, since
        # detect_one_param_clusters is deterministic.)
        phase1_match = next(
            (r for r in phase1["theorems"] if r["conjecture_id"].startswith(cid_prefix)),
            None,
        )
        if phase1_match is None:
            print(f"  [{i+1}/{len(clusters)}] (no Phase-1 record, skip)")
            continue

        t0 = time.time()
        fam = build_symbolic_family(cluster, N=TRUNCATION_N)
        build_dt = time.time() - t0
        if not fam["construction_ok"]:
            print(f"  [{i+1}/{len(clusters)}] BUILD FAIL")
            results.append({
                "conjecture_id": phase1_match["conjecture_id"],
                "construction_ok": False,
                "build_seconds": round(build_dt, 2),
            })
            continue

        t0 = time.time()
        fit = _try_family(fam)
        fit_dt = time.time() - t0

        n_recognised = sum(1 for v in fit.values() if v is not None)
        kinds = [(k, v["kind"]) for k, v in fit.items() if v is not None]
        print(f"  [{i+1}/{len(clusters)}] {phase1_match['conjecture_id']} "
              f"(build {build_dt:.1f}s, fit {fit_dt:.1f}s)  "
              f"recognised: {n_recognised}/2  {kinds}")

        results.append({
            "conjecture_id": phase1_match["conjecture_id"],
            "varying_axis": phase1_match["varying_axis"],
            "fixed_params": phase1_match["fixed_params"],
            "oeis_rediscoveries": phase1_match["oeis_rediscoveries"],
            "construction_ok": True,
            "build_seconds": round(build_dt, 2),
            "fit_seconds": round(fit_dt, 2),
            "g_fit": fit["g_fit"],
            "f_fit": fit["f_fit"],
        })

    elapsed = time.time() - t_total
    n_g = sum(1 for r in results if r.get("g_fit"))
    n_f = sum(1 for r in results if r.get("f_fit"))
    print(f"\nDone in {elapsed:.1f}s. "
          f"Recognised g(a, z) for {n_g}/{len(results)} families, "
          f"f(a, z) for {n_f}/{len(results)}.")

    OUT_JSON.write_text(json.dumps({
        "summary": {
            "n_families": len(results),
            "n_g_recognised": n_g,
            "n_f_recognised": n_f,
            "n_fit": N_FIT,
            "n_val": N_VAL,
            "truncation_n": TRUNCATION_N,
            "alg_levels": ALG_LEVELS,
            "total_seconds": round(elapsed, 2),
        },
        "families": results,
    }, indent=2, default=str))
    print(f"Wrote {OUT_JSON}")

    md: list[str] = []
    md.append("# Phase 2 auto-generated theorems: closed forms for parametric families")
    md.append("")
    md.append(
        "For each of the 25 one-parameter families from Phase 1, we "
        "attempted to recognise the symbolic generating functions "
        "`g(a, z)` and `f(a, z)` as low-degree closed forms in three "
        "indeterminates (a, z, G):"
    )
    md.append("")
    md.append("- **Rational fit** — `g(a, z) = P(a, z) / Q(a, z)` with "
              "P, Q polynomial in z, coefficients in Q[a].")
    md.append("- **Algebraic fit** — a polynomial relation "
              "`R(a, z, G) = 0` of bounded degree in (G, z, a).")
    md.append("")
    md.append(
        "Each candidate is **validated by extrapolation**: the fit is "
        "set up on the first n_fit coefficients in z, and required to "
        "reproduce a further n_val held-out coefficients exactly as a "
        "polynomial in a. A fit that lacks an extrapolation tail is "
        "not reported."
    )
    md.append("")
    md.append(f"- n_fit = {N_FIT}, n_val = {N_VAL}, truncation = {TRUNCATION_N}")
    md.append(f"- Algebraic levels tried (G_deg, z_deg, a_deg): "
              + ", ".join(str(x) for x in ALG_LEVELS))
    md.append("")
    md.append("## Summary")
    md.append("")
    md.append(f"- Families tried: {len(results)}")
    md.append(f"- g(a, z) recognised: **{n_g} / {len(results)}**")
    md.append(f"- f(a, z) recognised: **{n_f} / {len(results)}**")
    md.append(f"- Total wall-clock: {elapsed:.1f}s")
    md.append("")

    successes = [r for r in results if r.get("g_fit") or r.get("f_fit")]
    if successes:
        md.append("## Recognised closed forms")
        md.append("")
        for r in successes:
            md.append(f"### {r['conjecture_id']}")
            md.append("")
            md.append(f"**Varying parameter:** `{r['varying_axis']} = a`")
            md.append("")
            md.append("**Fixed parameters:** "
                      + ", ".join(f"`{k} = {v}`"
                                  for k, v in r["fixed_params"].items()))
            md.append("")
            for label, key in (("g(a, z)", "g_fit"), ("f(a, z)", "f_fit")):
                fit = r.get(key)
                if not fit:
                    continue
                if fit["kind"] == "rational":
                    md.append(f"**{label} (rational, degree "
                              f"{fit['degrees'][0]} / {fit['degrees'][1]}):**")
                    md.append("")
                    md.append("```")
                    md.append(f"{label} = ({fit['P']}) / ({fit['Q']})")
                    md.append("```")
                else:
                    G_sym = fit.get("G_symbol", "_G")
                    md.append(f"**{label} (algebraic, level "
                              f"(G_deg, z_deg, a_deg) = {fit['level']}):**")
                    md.append("")
                    md.append("```")
                    md.append(f"{fit['relation']} = 0   (with {G_sym} = {label})")
                    md.append("```")
                md.append("")
                md.append(f"_validated on {fit['n_validation']} held-out "
                          f"coefficients in z_")
                md.append("")
    else:
        md.append("## Recognised closed forms")
        md.append("")
        md.append(
            "No closed forms were recognised at the chosen degree budgets. "
            "This is itself a substantive finding: the one-parameter "
            "families derived from the recursion sit outside the "
            "low-degree algebraic locus in (G, z, a). They may still be "
            "algebraic of higher degree, or D-finite, or transcendental. "
            "The Phase 3 prover will attempt a different strategy: lift "
            "the truncated identities directly from the recursion, which "
            "does not require guessing the closed form.")
        md.append("")

    md.append("## Per-family detail")
    md.append("")
    for r in results:
        if not r.get("construction_ok"):
            md.append(f"- `{r['conjecture_id']}`: build failed.")
            continue
        gk = r["g_fit"]["kind"] if r.get("g_fit") else "—"
        fk = r["f_fit"]["kind"] if r.get("f_fit") else "—"
        md.append(f"- `{r['conjecture_id']}`: g = {gk}, f = {fk}  "
                  f"(build {r['build_seconds']}s, fit {r['fit_seconds']}s)")
    md.append("")

    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
