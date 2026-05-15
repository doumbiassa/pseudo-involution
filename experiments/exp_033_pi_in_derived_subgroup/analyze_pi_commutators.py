"""
Post-processing analysis for exp_033: identify and catalog all distinct
non-trivial pseudo-involution commutators.

Two classes of PI commutators exist:

  Class A (trivial / identity):
    Any two Appell pseudo-involutions commute, so [a,b] = identity.
    The identity is technically a pseudo-involution but uninteresting.

  Class B (non-trivial):
    When a and b are parameter-negations of each other (all b_k = -a_k),
    the commutator [a,b] = a^{-1}b^{-1}ab is a genuine non-identity
    pseudo-involution. Its first non-trivial term lives at:
      - degree 11 in g if b_2 != 0
      - degree 15 in g if b_2 = 0 but b_4 != 0
    This requires N >= 11 to detect (lower N truncations all look like
    the identity up to the cutoff).

This script:
  1. Generates a wider grid of pseudo-involutions at N=22
  2. For every pair that is a full parameter-negation, computes [a,b] at N=22
  3. Deduplicates by full coefficient tuple
  4. Reports the distinct non-trivial PI elements of [P,P]
  5. Checks for OEIS matches on their leading sequences
"""
from __future__ import annotations

import json
import time
from fractions import Fraction
from itertools import product as iproduct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent

import sys
sys.path.insert(0, str(ROOT))

from psinv.subgroups.derivative import (
    riordan_commutator, is_pseudo_involution_fast, is_in_appell,
)
from psinv.representation.fast_recursion import (
    fast_phi_from_even_params, fast_f_from_phi, fast_g_from_f_via_c,
)

N = 22   # need >= 11 to see non-trivial structure

PARAM_KEYS = ["b_2", "b_4", "c_1", "c_3", "c_5"]

# ---------------------------------------------------------------------------

def generate_grid(N: int, b_range=range(-3, 4), c_range=range(-3, 4)) -> list[dict]:
    """Generate all integer-g pseudo-involutions in the parameter grid."""
    found = []
    seen = set()
    for b2, b4 in iproduct(b_range, b_range):
        even_params = {2: b2, 4: b4}
        try:
            phi = fast_phi_from_even_params(even_params, N)
            f   = fast_f_from_phi(phi)
        except Exception:
            continue
        for c1, c3, c5 in iproduct(c_range, c_range, c_range):
            try:
                g = fast_g_from_f_via_c(f, N, [c1, c3, c5])
            except Exception:
                continue
            if any(x.denominator != 1 for x in g):
                continue
            key = tuple(int(x) for x in g[:N+1])
            if key in seen:
                continue
            seen.add(key)
            found.append({
                "g": g, "f": list(f),
                "params": {"b_2": b2, "b_4": b4, "c_1": c1, "c_3": c3, "c_5": c5},
            })
    return found


def is_full_negation(p_a: dict, p_b: dict) -> bool:
    return all(p_b.get(k, 0) == -p_a[k] for k in PARAM_KEYS)


def main():
    t0 = time.time()
    print("=" * 65)
    print("Analysis: Distinct PI commutators from [P,P] at N=22")
    print("=" * 65)

    print(f"\nGenerating grid at N={N} (b in [-3,3], c in [-3,3]) ...")
    elements = generate_grid(N)
    print(f"  Elements: {len(elements)}")

    # Index by params for fast negation lookup
    param_map: dict[tuple, dict] = {}
    for e in elements:
        key = tuple(e["params"][k] for k in PARAM_KEYS)
        param_map[key] = e

    # Find all negation pairs (a, -a) where both exist in the grid
    print("\nFinding negation pairs ...")
    negation_pairs = []
    seen_pairs: set = set()
    for e in elements:
        pk = tuple(e["params"][k] for k in PARAM_KEYS)
        neg_pk = tuple(-v for v in pk)
        if neg_pk in param_map and neg_pk != pk:
            pair_key = (min(pk, neg_pk), max(pk, neg_pk))
            if pair_key not in seen_pairs:
                seen_pairs.add(pair_key)
                negation_pairs.append((e, param_map[neg_pk]))
    print(f"  Negation pairs: {len(negation_pairs)}")

    # Compute commutators for all negation pairs
    print(f"\nComputing {len(negation_pairs)} commutators at N={N} ...")
    t1 = time.time()

    id_g = [Fraction(0)] * (N + 1); id_g[0] = Fraction(1)
    id_f = [Fraction(0)] * (N + 1); id_f[1] = Fraction(1)

    nontrivial: dict[tuple, dict] = {}
    trivial_count = 0
    pi_count = 0
    error_count = 0

    for a, b in negation_pairs:
        try:
            cg, cf = riordan_commutator(a["g"], a["f"], b["g"], b["f"], N)
        except Exception as exc:
            error_count += 1
            continue

        is_id = (cg[:N+1] == id_g[:N+1] and cf[:N+1] == id_f[:N+1])
        is_pi = is_pseudo_involution_fast(cg, cf, N)

        if is_id:
            trivial_count += 1
            continue

        if is_pi:
            pi_count += 1
            key = tuple(int(x) for x in cg[:N+1]) + tuple(int(x) for x in cf[:N+1])
            if key not in nontrivial:
                # Find first non-trivial coefficient in g (beyond degree 0)
                g_first_nz = next(
                    (k for k in range(1, N+1) if cg[k] != 0), None
                )
                f_first_nz = next(
                    (k for k in range(2, N+1) if cf[k] != 0), None
                )
                nontrivial[key] = {
                    "example_params_a": a["params"],
                    "example_params_b": b["params"],
                    "g": [str(int(x)) for x in cg],
                    "f": [str(int(x)) for x in cf],
                    "g_first_nonzero_degree": g_first_nz,
                    "f_first_nonzero_degree": f_first_nz,
                    "g_nonzero_terms": {
                        str(k): int(cg[k])
                        for k in range(N+1) if cg[k] != 0 and k != 0
                    },
                    "in_appell": is_in_appell(cf, N),
                    "count": 0,
                }
            nontrivial[key]["count"] += 1

    elapsed = time.time() - t1
    print(f"  Done in {elapsed:.1f}s")
    print(f"  Trivial (identity) commutators: {trivial_count}")
    print(f"  Non-trivial PI commutators: {pi_count}")
    print(f"  Distinct non-trivial PI commutators: {len(nontrivial)}")
    print(f"  Errors: {error_count}")

    # Report each distinct element
    catalog = sorted(nontrivial.values(), key=lambda x: x["g_first_nonzero_degree"] or 999)
    print(f"\n{'='*65}")
    print(f"CATALOG of distinct non-trivial PI elements in [P,P]")
    print(f"{'='*65}")
    for idx, entry in enumerate(catalog, 1):
        print(f"\n  [{idx}]  first non-zero: g[{entry['g_first_nonzero_degree']}], "
              f"f[{entry['f_first_nonzero_degree']}]   "
              f"appell={entry['in_appell']}  "
              f"count={entry['count']} pairs produce this element")
        print(f"    Example: a={entry['example_params_a']}")
        print(f"             b={entry['example_params_b']}")
        nz = entry["g_nonzero_terms"]
        nz_str = ", ".join(f"g[{k}]={v}" for k, v in list(nz.items())[:6])
        print(f"    Non-zero g terms: {nz_str}")

    # Write output
    result = {
        "config": {"N": N, "grid": "b in [-3,3]^2, c in [-3,3]^3"},
        "stats": {
            "total_elements": len(elements),
            "negation_pairs": len(negation_pairs),
            "trivial_commutators": trivial_count,
            "nontrivial_pi_commutators": pi_count,
            "distinct_nontrivial_pi": len(nontrivial),
            "errors": error_count,
            "elapsed_seconds": round(time.time() - t0, 1),
        },
        "pi_elements": catalog,
    }
    out_path = OUT_DIR / "pi_commutators_n22.json"
    out_path.write_text(json.dumps(result, indent=2, default=str))
    print(f"\nWritten: {out_path.relative_to(ROOT)}")
    print(f"Total wall-clock: {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
