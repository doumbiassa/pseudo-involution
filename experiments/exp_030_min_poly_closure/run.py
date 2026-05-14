"""
exp_030 -- minimal-polynomial closure for exp_029 survivors.

For every unique leftmost-column sequence produced by exp_029, find the
minimal algebraic relation

    sum_{i, j} c_{ij}  g(z)^i  z^j  =  0

at the smallest (G_deg, z_deg) budget for which a relation extrapolates
beyond the fit window. This is the "closure" of the sequence in the
algebraic-functions sense: g satisfies a polynomial equation over Q(z).

Pipeline
--------
1. Load exp_029 survivors.
2. Deduplicate by the rational leftmost_g sequence (same sequence from
   different parameter points is the same math object).
3. For each unique sequence, pick the lex-smallest representative and
   reconstruct (g, f) at N_EXTEND so we have enough terms for the
   algebraic search.
4. Run search_closed_form across a tiered (G_deg, z_deg) budget. First
   match (lowest total degree) wins.
5. Persist: relation, G_deg, z_deg, validation order, and the closed
   form if quadratic.

Parallelisation
---------------
Outer loop over unique sequences (typically hundreds to a few thousand);
each job is independent. The algebraic search inside each job is itself
single-threaded, so we get clean 144-way parallelism on Vista.
"""
from __future__ import annotations

import json
import os
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import sympy as sp

from psinv import make_pseudo_involution
from psinv.closed_form.algebraic_search import search_closed_form
from psinv.search.grid import coefficient_tuple

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
IN_JSON = ROOT / "data" / "discoveries" / "exp_029_wide_search.json"
OUT_JSON = ROOT / "data" / "discoveries" / "exp_030_min_poly_closure.json"

# Reconstruction order. exp_029 ran at N=10; we recompute at N_EXTEND
# to give the algebraic search enough terms for higher-degree budgets.
N_EXTEND = 22

# Tiered budget. Each (G_deg, z_deg) requires (G+1)(z+1) <= n_fit, where
# n_fit = N_EXTEND + 1 - n_val. With N_EXTEND=22 and n_val=3 the cap is 20.
BUDGET = [
    (1, 3),   #  8 unknowns
    (2, 1),   #  6
    (2, 2),   #  9
    (2, 3),   # 12
    (3, 1),   #  8
    (3, 2),   # 12
    (3, 3),   # 16
    (2, 4),   # 15
    (4, 1),   # 10
    (4, 3),   # 20  -- tight
]
N_VAL = 3
PER_LEVEL_SECONDS = 4.0


def _pair_to_rational(pair) -> sp.Rational:
    """Convert ['p','q'] (from exp_029 JSON) back to sympy Rational."""
    if isinstance(pair, list) and len(pair) == 2:
        return sp.Rational(int(pair[0]), int(pair[1]))
    return sp.sympify(pair)


def _sequence_key(leftmost_g) -> tuple:
    """Canonical, hashable key for a rational sequence."""
    return tuple((int(p[0]), int(p[1])) if isinstance(p, list) else p
                 for p in leftmost_g)


def _deduplicate(survivors):
    """Group survivors by their leftmost_g sequence; return one
    representative per group plus the multiplicity."""
    groups: dict[tuple, list] = defaultdict(list)
    for s in survivors:
        groups[_sequence_key(s["leftmost_g"])].append(s)
    unique = []
    for key, members in groups.items():
        members.sort(key=lambda m: (
            tuple(m["even_params"].values()), tuple(m["odd_c_values"])))
        rep = members[0]
        unique.append({
            "sequence_key": key,
            "representative": rep,
            "multiplicity": len(members),
            "any_integer_g": any(m["integer_g"] for m in members),
        })
    return unique


def process_one(unique_entry) -> dict:
    """Reconstruct g at N_EXTEND, run the closure search."""
    rep = unique_entry["representative"]
    even_params = {int(k): int(v) for k, v in rep["even_params"].items()}
    odd_c_values = tuple(int(v) for v in rep["odd_c_values"])
    t0 = time.time()
    try:
        g, _f = make_pseudo_involution(
            even_params, N=N_EXTEND, odd_c_values=odd_c_values,
        )
    except Exception as exc:
        return {
            **unique_entry,
            "status": "reconstruction_failed",
            "error": str(exc),
            "seconds": round(time.time() - t0, 2),
        }

    coeffs_sym = coefficient_tuple(g, N_EXTEND)
    coeffs = [sp.nsimplify(sp.simplify(c), rational=True) for c in coeffs_sym]

    try:
        match = search_closed_form(
            coeffs, levels=BUDGET, n_val=N_VAL,
            verify_order=N_EXTEND, per_level_seconds=PER_LEVEL_SECONDS,
        )
    except Exception as exc:
        return {
            **unique_entry,
            "status": "search_error",
            "error": str(exc),
            "seconds": round(time.time() - t0, 2),
        }

    elapsed = round(time.time() - t0, 2)
    if match is None:
        return {
            **unique_entry,
            "status": "no_closed_form",
            "budget_tried": BUDGET,
            "seconds": elapsed,
        }

    out = {
        **unique_entry,
        "status": "closed_form_found",
        "relation": str(match.get("relation")),
        "degrees": list(match.get("degrees", ())),
        "n_validation": match.get("n_validation"),
        "seconds": elapsed,
    }
    cf = match.get("closed_form_explicit")
    if cf is not None:
        out["closed_form_explicit"] = str(cf)
    return out


def main():
    if not IN_JSON.exists():
        raise SystemExit(f"Missing input: {IN_JSON} -- run exp_029 first.")
    n_cpu = int(os.environ.get("SLURM_CPUS_ON_NODE", os.cpu_count() or 1))

    with open(IN_JSON) as fh:
        wide = json.load(fh)
    survivors = wide["survivors"]
    print(f"Loaded {len(survivors)} survivors from exp_029", flush=True)
    unique = _deduplicate(survivors)
    print(f"Deduplicated to {len(unique)} unique sequences "
          f"(integer-g subset: {sum(1 for u in unique if u['any_integer_g'])})",
          flush=True)
    print(f"Searching min-poly closure on {n_cpu} cores "
          f"(N_EXTEND={N_EXTEND}, budget={BUDGET}, n_val={N_VAL})", flush=True)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    results = []
    found = 0
    last_report = t0
    with Pool(processes=n_cpu) as pool:
        for i, res in enumerate(
            pool.imap_unordered(process_one, unique, chunksize=4), 1
        ):
            results.append(res)
            if res["status"] == "closed_form_found":
                found += 1
            now = time.time()
            if now - last_report >= 30.0 or i == len(unique):
                rate = i / (now - t0)
                eta = (len(unique) - i) / rate if rate > 0 else float("inf")
                print(f"  [{i}/{len(unique)}]  closed_forms={found}  "
                      f"rate={rate:.1f}/s  eta={eta:.0f}s", flush=True)
                last_report = now

    elapsed = time.time() - t0
    by_status = defaultdict(int)
    by_degrees = defaultdict(int)
    for r in results:
        by_status[r["status"]] += 1
        if r["status"] == "closed_form_found":
            by_degrees[tuple(r["degrees"])] += 1

    summary = {
        "config": {
            "input": str(IN_JSON.relative_to(ROOT)),
            "N_EXTEND": N_EXTEND,
            "budget": BUDGET,
            "n_val": N_VAL,
            "per_level_seconds": PER_LEVEL_SECONDS,
        },
        "stats": {
            "n_unique_sequences": len(unique),
            "n_closed_forms": found,
            "status_breakdown": dict(by_status),
            "degree_histogram": {f"G={g},z={z}": c
                                  for (g, z), c in sorted(by_degrees.items())},
            "elapsed_seconds": round(elapsed, 1),
            "n_cores_used": n_cpu,
        },
        "results": [{k: v for k, v in r.items() if k != "representative"}
                    for r in results],
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2, default=str))
    print(f"\nDone in {elapsed:.1f}s.")
    print(f"  closed forms found: {found} / {len(unique)}")
    print(f"  status breakdown:   {dict(by_status)}")
    print(f"  written to: {OUT_JSON}")


if __name__ == "__main__":
    main()
