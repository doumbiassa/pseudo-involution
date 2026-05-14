"""
Phase 1 of automatic theorem generation.

Mine the 357 deduplicated discoveries for one-parameter clusters,
build symbolic families (g(a, z), f(a, z)) by re-running the
Theorem-4.1 + g_from_f_via_c recursion with a sympy indeterminate
substituted for the varying parameter, and verify the resulting
families are pseudo-involutions mod z^N. Output the verified
families as candidate theorems to notes/auto_theorems_phase1.md and
a machine-readable JSON.

This is Phase 1 of a multi-phase pipeline:

    Phase 1 (this script)   parametric-family conjectures
    Phase 2                 algebraic closed-form recognition
                            for individual leftmost columns
    Phase 3                 lift truncated identities to
                            all-order theorems where possible
    Phase 4                 LaTeX theorem compilation
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import sympy as sp

from psinv.theorems.cluster_detector import (
    detect_one_param_clusters,
    summarize_clusters,
)
from psinv.theorems.conjecture_generator import (
    build_symbolic_family,
    family_f_column,
    family_leftmost_column,
)
from psinv.theorems.verifier import verify_family

ROOT = Path(__file__).resolve().parents[2]
IN_PATH = ROOT / "data" / "discoveries" / "all_discoveries.json"
OUT_JSON = ROOT / "data" / "discoveries" / "auto_theorems_phase1.json"
OUT_MD = ROOT / "notes" / "auto_theorems_phase1.md"

TRUNCATION_ORDER = 10
SYMBOLIC_CHECK_ORDER = 10


def _format_symbolic_series(expr, n_terms: int) -> str:
    """Pretty-print a power series in z with a-polynomial coefficients."""
    z = sp.Symbol("z")
    out = ""
    for k in range(n_terms):
        c = sp.expand(expr.coeff(z, k))
        if c == 0:
            continue
        z_part = "" if k == 0 else ("z" if k == 1 else f"z^{k}")

        if k == 0:
            term, sign = sp.sstr(c).lstrip("-"), ("-" if sp.sstr(c).startswith("-") else "+")
            term_full = term
        elif c == 1:
            term_full, sign = z_part, "+"
        elif c == -1:
            term_full, sign = z_part, "-"
        else:
            c_str = sp.sstr(c)
            # Single-term coefficient may start with "-"; multi-term gets parens.
            inner = c_str[1:] if c_str.startswith("-") else c_str
            negative = c_str.startswith("-")
            if " + " in inner or " - " in inner:
                # multi-term polynomial in a — keep its leading sign inside the parens
                term_full = f"({c_str})*{z_part}"
                sign = "+"
            else:
                term_full = f"{inner}*{z_part}"
                sign = "-" if negative else "+"

        if not out:
            out = term_full if sign == "+" else f"-{term_full}"
        else:
            out += f" {sign} {term_full}"
    return out or "0"


def _conjecture_id(cluster: dict, idx: int) -> str:
    axis = cluster["varying_axis"]
    sig = "_".join(f"{k}={v}" for k, v in sorted(cluster["fixed_params"].items()))
    return f"PF{idx:03d}_{axis}__{sig}"


def main() -> None:
    data = json.loads(IN_PATH.read_text())
    discoveries = data["discoveries"]
    print(f"Loaded {len(discoveries)} discoveries from {IN_PATH.name}.")

    print("\nStep 1: cluster detection ...")
    clusters = detect_one_param_clusters(discoveries, min_size=3)
    print(summarize_clusters(clusters))

    print(f"\nStep 2: building + verifying symbolic families "
          f"(truncation order {TRUNCATION_ORDER}, symbolic check order "
          f"{SYMBOLIC_CHECK_ORDER}) ...")

    results: list[dict] = []
    t_total = time.time()
    for i, cluster in enumerate(clusters):
        cid = _conjecture_id(cluster, i)
        t0 = time.time()
        fam = build_symbolic_family(cluster, N=TRUNCATION_ORDER)
        rep = verify_family(
            fam, cluster["members"], symbolic_order=SYMBOLIC_CHECK_ORDER
        )
        dt = time.time() - t0
        if fam["construction_ok"]:
            g_str = _format_symbolic_series(fam["g"], TRUNCATION_ORDER + 1)
            f_str = _format_symbolic_series(fam["f"], TRUNCATION_ORDER + 1)
            g_col = [str(c) for c in family_leftmost_column(fam, N=TRUNCATION_ORDER)]
            f_col = [str(c) for c in family_f_column(fam, N=TRUNCATION_ORDER)]
        else:
            g_str = f_str = ""
            g_col = f_col = []

        record = {
            "conjecture_id": cid,
            "varying_axis": cluster["varying_axis"],
            "fixed_params": cluster["fixed_params"],
            "witness_a_values": sorted({m[0] for m in cluster["members"]}),
            "n_witnesses": len(cluster["members"]),
            "construction_ok": fam["construction_ok"],
            "construction_error": fam.get("error"),
            "verified": rep.get("verified", False),
            "witness_check_all_match": (
                rep.get("witness_check", {}).get("all_match")
                if "witness_check" in rep else None
            ),
            "symbolic_phi_is_involution": (
                rep.get("symbolic_check", {}).get("phi_is_involution")
                if "symbolic_check" in rep else None
            ),
            "symbolic_g_equation_holds": (
                rep.get("symbolic_check", {}).get("g_equation_holds")
                if "symbolic_check" in rep else None
            ),
            "symbolic_check_order": SYMBOLIC_CHECK_ORDER,
            "g_symbolic": g_str,
            "f_symbolic": f_str,
            "g_leftmost_column": g_col,
            "f_column": f_col,
            "elapsed_seconds": round(dt, 2),
        }
        # Witness OEIS rediscoveries for downstream reporting.
        oeis_hits = sorted({
            d["oeis_match"]["oeis_id"]
            for _, d in cluster["members"]
            if d.get("oeis_match")
        })
        record["oeis_rediscoveries"] = oeis_hits
        results.append(record)
        status = "OK" if record["verified"] else "FAIL"
        print(f"  [{i+1}/{len(clusters)}] {cid}: {status}  ({dt:.1f}s)")

    elapsed = time.time() - t_total
    n_verified = sum(1 for r in results if r["verified"])
    print(f"\nDone. {n_verified}/{len(results)} families verified  "
          f"({elapsed:.1f}s)")

    # ----- write JSON -----
    OUT_JSON.write_text(json.dumps({
        "summary": {
            "n_clusters": len(clusters),
            "n_verified": n_verified,
            "truncation_order": TRUNCATION_ORDER,
            "symbolic_check_order": SYMBOLIC_CHECK_ORDER,
            "total_elapsed_seconds": round(elapsed, 2),
        },
        "theorems": results,
    }, indent=2, default=str))
    print(f"Wrote {OUT_JSON}")

    # ----- write Markdown -----
    md: list[str] = []
    md.append("# Phase 1 auto-generated theorems: parametric pseudo-involution families")
    md.append("")
    md.append(
        "Each entry below is a candidate theorem of the form *for every value "
        "of the indeterminate `a`, the Riordan array `(g(a, z), f(a, z))` "
        "defined by the truncated power series below is a pseudo-involution* "
        "mod z^{order}. The truncation order is set in the experiment driver."
    )
    md.append("")
    md.append(
        "**Construction.** Fix four of the five parameters "
        "(b_2, b_4, c_1, c_3, c_5). Replace the fifth with a fresh "
        "indeterminate `a`. Run the Theorem 4.1 recursion to obtain "
        "Phi(z) = -z + b_2 z^2 + ..., then f(z) = Phi(-z), then "
        "g(z) by the c-parameterisation of the multi-parameter family "
        "(Proposition 4.3). The resulting f(a, z) and g(a, z) are "
        "polynomials in a with coefficients in Q[z]."
    )
    md.append("")
    md.append(
        "**Verification.** Each candidate is checked by (i) substituting "
        "the integer `a`-values of the original cluster witnesses into "
        "g(a, z) and confirming the column matches the recorded leftmost "
        "column coefficient-by-coefficient; (ii) symbolically evaluating "
        "the two defining identities Phi(Phi(z)) - z and g(z) g(-f(z)) - 1 "
        "with `a` left free, requiring each coefficient up to z^{order} "
        "to simplify to identically zero in Q[a]."
    )
    md.append("")
    md.append(
        "These are **truncated** identities: the certificate covers "
        "coefficients of z up to the chosen order. Lifting to all orders "
        "is the job of the Phase 3 prover."
    )
    md.append("")
    md.append(f"## Summary")
    md.append("")
    md.append(f"- Clusters detected: {len(clusters)}")
    md.append(f"- Families verified at order {SYMBOLIC_CHECK_ORDER}: "
              f"{n_verified}")
    md.append(f"- Wall-clock: {elapsed:.1f}s")
    md.append("")
    md.append(summarize_clusters(clusters))
    md.append("")
    md.append("## Verified parametric families")
    md.append("")

    for r in results:
        if not r["verified"]:
            continue
        md.append(f"### {r['conjecture_id']}")
        md.append("")
        md.append(f"**Varying parameter:** `{r['varying_axis']} = a`")
        md.append("")
        md.append("**Fixed parameters:** "
                  + ", ".join(f"`{k} = {v}`"
                              for k, v in r["fixed_params"].items()))
        md.append("")
        md.append("**Independently-verified witnesses (integer `a`-values):** "
                  + ", ".join(str(a) for a in r["witness_a_values"]))
        if r["oeis_rediscoveries"]:
            md.append("")
            md.append("**OEIS sequences appearing in this family:** "
                      + ", ".join(f"[{oid}](https://oeis.org/{oid})"
                                  for oid in r["oeis_rediscoveries"]))
        md.append("")
        md.append("**Symbolic family (mod z^{N+1} with N = "
                  f"{TRUNCATION_ORDER}):**")
        md.append("")
        md.append(f"```\nf(a, z) = {r['f_symbolic']}\n```")
        md.append("")
        md.append(f"```\ng(a, z) = {r['g_symbolic']}\n```")
        md.append("")
        md.append(
            "**Verification status:** "
            f"witness reproduction = {r['witness_check_all_match']}; "
            f"Phi involutory = {r['symbolic_phi_is_involution']}; "
            f"g(z) g(-f(z)) = 1 ... "
            f"= {r['symbolic_g_equation_holds']} "
            f"(mod z^{r['symbolic_check_order']+1})."
        )
        md.append("")

    failed = [r for r in results if not r["verified"]]
    if failed:
        md.append("## Unverified or failed candidates")
        md.append("")
        for r in failed:
            md.append(f"- `{r['conjecture_id']}`: "
                      f"construction_ok={r['construction_ok']}, "
                      f"error={r['construction_error']}, "
                      f"witness_match={r['witness_check_all_match']}, "
                      f"phi_inv={r['symbolic_phi_is_involution']}, "
                      f"g_eq={r['symbolic_g_equation_holds']}")
        md.append("")

    md.append("## Next phases")
    md.append("")
    md.append(
        "- **Phase 2** will attempt to recognise each leftmost-column "
        "polynomial coefficient as a rational, algebraic, or "
        "hypergeometric function of `a` (closed-form recognition).")
    md.append(
        "- **Phase 3** will attempt to lift each truncated identity "
        "to an all-order theorem by combining the symbolic family with "
        "a generating-function characterisation of the recursion.")
    md.append(
        "- **Phase 4** will compile verified theorems into proper LaTeX "
        "theorem environments for `manuscripts/auto_theorems.tex`.")
    md.append("")

    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
