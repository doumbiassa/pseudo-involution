"""
exp_032 -- Observing the derivative (commutator) subgroup of the
           Riordan pseudo-involution family.

Research questions
------------------
1. Is the pseudo-involution subgroup P abelian?
   Equivalently: is every commutator [a, b] = a^{-1}b^{-1}ab the identity?

2. What is the structure of the derived subgroup P' = [P, P]?
   - Is it trivial (P abelian)?
   - Does it stay inside P (pseudo-involutions)?
   - Does it stay inside the Appell subgroup?

3. Does the formal-derivative map D(g, f) = (g * f'/f'(0), f) preserve
   the pseudo-involution property?

4. For the known infinite family g_S = P_S + sqrt(1 + P_S^2) with f = z:
   - All members lie in the Appell subgroup.
   - Appell is abelian under Riordan multiplication (both f-components
     are z, so f2(f1(z)) = f2(z) = z and products commute in g).
   - Therefore the commutator of ANY two Appell elements is the identity.
   - This means: the Appell subfamily is abelian; P' is generated only
     by commutators that involve at least one non-Appell element.

Methodology
-----------
- Load the 120 verified discoveries from data/discoveries/discoveries.json
- Reconstruct (g, f) as exact Fraction coefficient lists
- Split into Appell (f=z) and non-Appell elements
- For non-Appell elements: compute all pairwise commutators, check:
    (a) is the commutator the identity?
    (b) is it a pseudo-involution?
    (c) is it in the Appell subgroup?
- Run the BFS derived-subgroup sampler for 2 rounds
- For ALL elements: apply the formal derivative map D and check
  whether D(g, f) is a pseudo-involution
- Report results to stdout and write JSON summary

Outputs
-------
experiments/exp_032_derivative_subgroup/results.json
"""
from __future__ import annotations

import json
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DISC_JSON = ROOT / "data" / "discoveries" / "discoveries.json"
OUT_JSON = Path(__file__).resolve().parent / "results.json"

# Truncation order for all series arithmetic.
N = 12

# ---------------------------------------------------------------------------
# Import derivative subgroup module
# ---------------------------------------------------------------------------
import sys
sys.path.insert(0, str(ROOT))

from psinv.subgroups.derivative import (
    riordan_product,
    riordan_inverse,
    riordan_commutator,
    derivative_array,
    is_pseudo_involution_fast,
    is_in_appell,
    derived_subgroup_sample,
    _coeffs_to_key,
    _zero,
)

# ---------------------------------------------------------------------------
# Load and reconstruct elements
# ---------------------------------------------------------------------------

def _str_to_frac(s) -> Fraction:
    return Fraction(int(s))


def load_elements(path: Path, N: int) -> list[dict]:
    """Load discoveries and reconstruct (g, f) as Fraction lists."""
    raw = json.loads(path.read_text())
    records = raw.get("matched", []) + raw.get("novel", [])
    elements = []
    for r in records:
        g_raw = r.get("g_coeffs", [])
        f_raw = r.get("f_coeffs", [])
        if not g_raw or not f_raw:
            continue
        g = [_str_to_frac(c) for c in g_raw]
        f = [_str_to_frac(c) for c in f_raw]
        # Pad / truncate to degree N
        g = (g + [Fraction(0)] * (N + 1))[:N + 1]
        f = (f + [Fraction(0)] * (N + 1))[:N + 1]
        elements.append({
            "g": g,
            "f": f,
            "params": r.get("params", {}),
            "oeis": (r.get("oeis") or {}).get("id", ""),
        })
    return elements


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_identity(g: list[Fraction], f: list[Fraction], N: int) -> bool:
    id_g = _zero(N)
    id_g[0] = Fraction(1)
    id_f = _zero(N)
    id_f[1] = Fraction(1)
    return (g[:N+1] == id_g[:N+1]) and (f[:N+1] == id_f[:N+1])


def _frac_list_to_str(c: list[Fraction], N: int) -> list[str]:
    return [str(c[k]) if k < len(c) else "0" for k in range(N + 1)]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    t0 = time.time()
    print("=" * 60)
    print("exp_032: Derivative subgroup of Riordan pseudo-involutions")
    print(f"  N={N}, loading {DISC_JSON.name}")
    print("=" * 60)

    records = load_elements(DISC_JSON, N)
    print(f"\nLoaded {len(records)} verified pseudo-involutions.\n")

    # ------------------------------------------------------------------
    # 1. Split Appell vs non-Appell
    # ------------------------------------------------------------------
    appell = [r for r in records if is_in_appell(r["f"], N)]
    non_appell = [r for r in records if not is_in_appell(r["f"], N)]
    print(f"Appell subgroup (f = z):   {len(appell):4d} elements")
    print(f"Non-Appell                 {len(non_appell):4d} elements\n")

    # ------------------------------------------------------------------
    # 2. Verify Appell commutativity
    #    (g1, z) * (g2, z) = (g1*g2, z) = (g2*g1, z) = (g2, z) * (g1, z)
    #    => all commutators within Appell are identity.
    # ------------------------------------------------------------------
    print("--- Section 2: Appell commutators ---")
    appell_comm_sample = 0
    appell_nonid = 0
    sample_pairs = min(len(appell), 8)
    for i in range(sample_pairs):
        for j in range(i + 1, sample_pairs):
            g1, f1 = appell[i]["g"], appell[i]["f"]
            g2, f2 = appell[j]["g"], appell[j]["f"]
            try:
                cg, cf = riordan_commutator(g1, f1, g2, f2, N)
            except Exception as e:
                print(f"  [{i},{j}] error: {e}")
                continue
            appell_comm_sample += 1
            if not _is_identity(cg, cf, N):
                appell_nonid += 1
    print(f"  Commutators computed (sample): {appell_comm_sample}")
    print(f"  Non-identity commutators:      {appell_nonid}")
    print(f"  => Appell subfamily is {'ABELIAN' if appell_nonid == 0 else 'NOT abelian'}")
    print()

    # ------------------------------------------------------------------
    # 3. Non-Appell commutators
    # ------------------------------------------------------------------
    print("--- Section 3: Non-Appell pairwise commutators ---")
    nonapp_results = []
    n_na = min(len(non_appell), 20)   # cap at 20 for speed
    n_comm = 0
    n_id = 0
    n_pi = 0
    n_app = 0
    for i in range(n_na):
        for j in range(n_na):
            if i == j:
                continue
            g1, f1 = non_appell[i]["g"], non_appell[i]["f"]
            g2, f2 = non_appell[j]["g"], non_appell[j]["f"]
            try:
                cg, cf = riordan_commutator(g1, f1, g2, f2, N)
            except Exception:
                continue
            n_comm += 1
            is_id = _is_identity(cg, cf, N)
            is_pi = is_pseudo_involution_fast(cg, cf, N)
            in_app = is_in_appell(cf, N)
            if is_id:
                n_id += 1
            if is_pi:
                n_pi += 1
            if in_app:
                n_app += 1
            nonapp_results.append({
                "i": i, "j": j,
                "is_identity": is_id,
                "is_pseudo_involution": is_pi,
                "in_appell": in_app,
                "cg_preview": [str(cg[k]) for k in range(min(6, N + 1))],
                "cf_preview": [str(cf[k]) for k in range(min(6, N + 1))],
            })
    print(f"  Commutators evaluated:         {n_comm}")
    print(f"  Identity commutators:          {n_id}  ({100*n_id/max(n_comm,1):.1f}%)")
    print(f"  Pseudo-involution commutators: {n_pi}  ({100*n_pi/max(n_comm,1):.1f}%)")
    print(f"  Appell commutators:            {n_app}  ({100*n_app/max(n_comm,1):.1f}%)")
    print()

    # ------------------------------------------------------------------
    # 4. BFS derived subgroup on non-Appell seed
    # ------------------------------------------------------------------
    print("--- Section 4: BFS derived subgroup (non-Appell seed) ---")
    seed_pairs = [(r["g"], r["f"]) for r in non_appell[:12]]
    bfs_result = derived_subgroup_sample(seed_pairs, N, depth=2, max_size=200)
    print(f"  Seed size:               {len(seed_pairs)}")
    for rnd in bfs_result["rounds"]:
        print(f"  Round {rnd['round']}: +{rnd['new_commutators']} new, "
              f"pool = {rnd['pool_size']}")
    print(f"  Total commutators tried: {bfs_result['commutator_count']}")
    print(f"  Derived subgroup trivial: {bfs_result['identity']}")
    pool_pi = sum(bfs_result["is_pseudo_inv"])
    pool_app = sum(bfs_result["in_appell"])
    pool_sz = len(bfs_result["elements"])
    print(f"  Pool size after BFS:     {pool_sz}")
    print(f"  Pseudo-involutions in pool: {pool_pi} / {pool_sz}")
    print(f"  Appell elements in pool:    {pool_app} / {pool_sz}")
    print()

    # ------------------------------------------------------------------
    # 5. Formal derivative map D(g, f) = (g * f'/f'(0), f)
    # ------------------------------------------------------------------
    print("--- Section 5: Formal derivative map D(g, f) ---")
    d_results = []
    n_appell_pi_preserved = 0
    n_nonappell_pi_preserved = 0
    n_appell_total = 0
    n_nonappell_total = 0
    for r in records:
        g, f = r["g"], r["f"]
        in_app = is_in_appell(f, N)
        try:
            dg, df = derivative_array(g, f, N)
            d_is_pi = is_pseudo_involution_fast(dg, df, N)
        except Exception:
            d_is_pi = None
        entry = {
            "params": r["params"],
            "in_appell": in_app,
            "D_is_pseudo_involution": d_is_pi,
            "dg_preview": [str(dg[k]) for k in range(min(6, N + 1))] if d_is_pi is not None else [],
        }
        d_results.append(entry)
        if in_app:
            n_appell_total += 1
            if d_is_pi:
                n_appell_pi_preserved += 1
        else:
            n_nonappell_total += 1
            if d_is_pi:
                n_nonappell_pi_preserved += 1

    print(f"  Appell elements:     D preserves pseudo-inv in "
          f"{n_appell_pi_preserved}/{n_appell_total}")
    print(f"  Non-Appell elements: D preserves pseudo-inv in "
          f"{n_nonappell_pi_preserved}/{n_nonappell_total}")
    print()

    # ------------------------------------------------------------------
    # 6. Riordan inverse check: (g,f) * (g,f)^{-1} = identity?
    # ------------------------------------------------------------------
    print("--- Section 6: Riordan inverse consistency check ---")
    inv_errors = 0
    inv_sample = min(len(records), 15)
    for r in records[:inv_sample]:
        g, f = r["g"], r["f"]
        try:
            ig, if_ = riordan_inverse(g, f, N)
            pg, pf = riordan_product(g, f, ig, if_, N)
        except Exception as e:
            inv_errors += 1
            continue
        if not _is_identity(pg, pf, N):
            inv_errors += 1
    print(f"  Sample size: {inv_sample}")
    print(f"  Inverse errors: {inv_errors}")
    print(f"  => Riordan inverse implementation {'OK' if inv_errors == 0 else 'HAS ERRORS'}")
    print()

    elapsed = time.time() - t0

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Total verified elements:          {len(records)}")
    print(f"  Appell (f = z):                   {len(appell)}")
    print(f"  Non-Appell:                       {len(non_appell)}")
    print(f"  Appell subfamily abelian:         {'YES' if appell_nonid == 0 else 'NO'}")
    print(f"  Non-Appell commutators (sample):")
    print(f"    identity:          {n_id}/{n_comm}  ({100*n_id/max(n_comm,1):.1f}%)")
    print(f"    pseudo-involution: {n_pi}/{n_comm}  ({100*n_pi/max(n_comm,1):.1f}%)")
    print(f"    Appell:            {n_app}/{n_comm}  ({100*n_app/max(n_comm,1):.1f}%)")
    print(f"  Derived subgroup trivial (BFS):   {bfs_result['identity']}")
    print(f"  D preserves PI (Appell):          {n_appell_pi_preserved}/{n_appell_total}")
    print(f"  D preserves PI (non-Appell):      {n_nonappell_pi_preserved}/{n_nonappell_total}")
    print(f"  Wall-clock: {elapsed:.1f}s")
    print()

    # ------------------------------------------------------------------
    # Write JSON output
    # ------------------------------------------------------------------
    output = {
        "config": {"N": N, "input": str(DISC_JSON.relative_to(ROOT))},
        "stats": {
            "total_elements": len(records),
            "appell_count": len(appell),
            "non_appell_count": len(non_appell),
            "appell_subfamily_abelian": appell_nonid == 0,
            "non_appell_commutators_evaluated": n_comm,
            "non_appell_identity_commutators": n_id,
            "non_appell_pi_commutators": n_pi,
            "non_appell_appell_commutators": n_app,
            "derived_subgroup_bfs": bfs_result["rounds"],
            "derived_subgroup_trivial": bfs_result["identity"],
            "D_preserves_pi_appell": f"{n_appell_pi_preserved}/{n_appell_total}",
            "D_preserves_pi_nonappell": f"{n_nonappell_pi_preserved}/{n_nonappell_total}",
            "elapsed_seconds": round(elapsed, 2),
        },
        "non_appell_commutators": nonapp_results,
        "derivative_map_results": d_results,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(output, indent=2, default=str))
    print(f"Results written to {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
