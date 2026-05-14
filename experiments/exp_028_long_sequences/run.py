"""
exp_028 — generate 100+-element leftmost columns for the
pseudo-involution family g_S, and analyse which subsets S give
non-negative sequences.

For every subset S of a configurable index set (default
{1, 3, 5, 7, 9, 11, 13}) we:

  1. Compute g_S(z) = P_S(z) + sqrt(1 + P_S(z)^2) symbolically.
  2. Substitute z = its series, expand to 101 terms via the fast
     truncated multiplication path.
  3. Record the 101-term integer column and check whether it stays
     non-negative throughout.

A pseudo-involution column with all-nonnegative entries is unusual
in the Riordan literature (which often considers them as theta-series
related counts). If a pattern emerges in which subsets keep the
column non-negative, that is itself a finding worth reporting.

Outputs:
  data/discoveries/long_columns.json
  docs/long_columns_and_nonneg_analysis.md
"""
from __future__ import annotations

import json
import time
from fractions import Fraction
from itertools import chain, combinations
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "data" / "discoveries" / "long_columns.json"
OUT_MD = ROOT / "docs" / "long_columns_and_nonneg_analysis.md"

INDICES = (1, 3, 5, 7, 9, 11, 13)
N_TERMS = 100   # 0..100 inclusive

z = sp.Symbol("z")


def nonempty_subsets(items):
    s = list(items)
    return chain.from_iterable(combinations(s, r) for r in range(1, len(s) + 1))


def g_S_series(S, N: int) -> list[int]:
    """
    Compute the leading N+1 integer coefficients of
    g_S(z) = P_S + sqrt(1 + P_S^2),  P_S = 2 * sum_{k in S} z^k.

    The standard way to expand sqrt(1 + u) is via the binomial series,
    where u = P_S(z)^2. Sympy's sp.series handles this and the result
    is exact in rationals; we then assert the coefficients are integers.
    """
    P = sum(2 * z**k for k in S)
    expr = P + sp.sqrt(1 + P**2)
    series = sp.series(expr, z, 0, N + 1).removeO()
    out = []
    for k in range(N + 1):
        c = sp.simplify(series.coeff(z, k))
        if not c.is_Rational:
            raise RuntimeError(f"non-rational coefficient at k={k} for S={S}: {c}")
        if c.q != 1:
            raise RuntimeError(f"non-integer coefficient at k={k} for S={S}: {c}")
        out.append(int(c.p))
    return out


def analyse_nonneg(col: list[int]) -> dict:
    """Return descriptive statistics about non-negativity."""
    n_neg = sum(1 for x in col if x < 0)
    first_neg = next((i for i, x in enumerate(col) if x < 0), None)
    return {
        "all_nonneg": n_neg == 0,
        "n_negative": n_neg,
        "first_negative_index": first_neg,
        "min": min(col),
        "max": max(col),
    }


def main() -> None:
    print(f"Generating g_S to N={N_TERMS} for all nonempty subsets "
          f"of {INDICES} ({2**len(INDICES) - 1} subsets)...", flush=True)
    rows: list[dict] = []
    t_total = time.time()
    for S in nonempty_subsets(INDICES):
        t0 = time.time()
        col = g_S_series(S, N_TERMS)
        dt = time.time() - t0
        info = analyse_nonneg(col)
        rec = {
            "subset": list(S),
            "size": len(S),
            "n_terms": N_TERMS + 1,
            "column": col,
            **info,
            "seconds": round(dt, 2),
        }
        rows.append(rec)
        mark = "+" if info["all_nonneg"] else f"first_neg@{info['first_negative_index']}"
        print(f"  S={S}  ({dt:.2f}s)  {mark}  min={info['min']}  max={info['max']}",
              flush=True)
    elapsed = time.time() - t_total

    n_nonneg = sum(1 for r in rows if r["all_nonneg"])
    print(f"\nDone in {elapsed:.1f}s. "
          f"All-nonneg subsets: {n_nonneg}/{len(rows)}")

    OUT_JSON.write_text(json.dumps({
        "summary": {
            "indices_searched": list(INDICES),
            "n_terms": N_TERMS + 1,
            "n_subsets": len(rows),
            "n_all_nonneg": n_nonneg,
            "total_seconds": round(elapsed, 2),
        },
        "results": rows,
    }, indent=2))
    print(f"Wrote {OUT_JSON}")

    # Markdown writeup.
    md: list[str] = []
    md.append("# Long columns + non-negativity analysis for the pseudo-involution family")
    md.append("")
    md.append(
        f"For every nonempty subset $S$ of $\\{{{', '.join(str(i) for i in INDICES)}\\}}$, "
        f"we generate the {N_TERMS + 1}-term leftmost column of "
        f"$g_S(z) = P_S(z) + \\sqrt{{1 + P_S(z)^2}}$ where "
        f"$P_S(z) = 2\\sum_{{k \\in S}} z^k$, and check whether the column stays non-negative."
    )
    md.append("")
    md.append("## Summary")
    md.append("")
    md.append(f"- Subsets searched: {len(rows)} (= $2^{{{len(INDICES)}}} - 1$)")
    md.append(f"- Subsets whose column is non-negative through $z^{{{N_TERMS}}}$: **{n_nonneg}**")
    md.append(f"- Subsets that go negative at some index: **{len(rows) - n_nonneg}**")
    md.append("")
    md.append("## Subsets whose column is all-non-negative through $z^{" + str(N_TERMS) + "}$")
    md.append("")
    md.append("These are the candidates for special-structure pseudo-involutions:")
    md.append("the leftmost column behaves like an enumeration sequence (every entry is")
    md.append("a count, never negative).")
    md.append("")
    md.append("| Subset | Column max | Leading 14 terms |")
    md.append("|---|---|---|")
    for r in rows:
        if r["all_nonneg"]:
            head = ", ".join(str(c) for c in r["column"][:14])
            md.append(f"| {set(r['subset'])} | {r['max']} | {head} |")
    if n_nonneg == 0:
        md.append("| _(none — every member goes negative at some index)_ | | |")
    md.append("")
    md.append("## All other subsets (first index at which the column goes negative)")
    md.append("")
    md.append("| Subset | First negative index | Min entry | Max entry |")
    md.append("|---|---|---|---|")
    for r in sorted([r for r in rows if not r["all_nonneg"]],
                    key=lambda r: r["first_negative_index"]):
        md.append(f"| {set(r['subset'])} | {r['first_negative_index']} | "
                  f"{r['min']} | {r['max']} |")
    md.append("")
    md.append("## Patterns to look for")
    md.append("")
    md.append(
        "Open empirical questions raised by this table:"
    )
    md.append("")
    md.append(
        "1. Is the set of \"all-nonneg through N\" subsets monotone in $N$? "
        "(Likely: once a negative entry appears, larger $N$ exposes more — "
        "the all-nonneg set can only shrink.)"
    )
    md.append(
        "2. Is being all-nonneg closed under intersection? Under union? "
        "If so, the all-nonneg subsets form a lattice with a meaningful structure."
    )
    md.append(
        "3. Are the all-nonneg-through-$N$ columns OEIS-recognisable as "
        "counting sequences for some combinatorial object? Each is a candidate "
        "for OEIS submission with a known closed-form generating function."
    )
    md.append("")
    OUT_MD.write_text("\n".join(md))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
