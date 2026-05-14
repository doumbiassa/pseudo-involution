"""
exp_031 -- Riordan-group multiplicative closure of the discovered set.

For a set of Riordan arrays S = {(g_i, f_i)}, the **closure under
Riordan multiplication** is the smallest set containing S that is
stable under

    (g_1, f_1) * (g_2, f_2) = ( g_1(z) * g_2(f_1(z)),  f_2(f_1(z)) ).

We iterate:
    1. start with the seed set + the identity (1, z)
    2. compute every pair-product within the current closure
    3. add any product (truncated mod z^{N+1}) that is not yet present
    4. repeat until no new elements appear, or until size cap hit.

For each element of the closure we ALSO check whether it remains a
pseudo-involution. The headline question this experiment answers is:

    Of the closure, what fraction stays in the pseudo-involution
    locus? Equivalently: is the pseudo-involution subset of the
    discovered set closed under Riordan multiplication?

Seed size matters: closure size can grow as O(|seed|^k) over k rounds,
so we let the user cap the seed (default: 64 lex-smallest survivors).

Outputs
-------
data/discoveries/exp_031_riordan_closure.json
"""
from __future__ import annotations

import json
import os
import time
from itertools import product as iproduct
from multiprocessing import Pool
from pathlib import Path

import sympy as sp

from psinv import make_pseudo_involution
from psinv.oracle.verify import is_pseudo_involution
from psinv.search.grid import coefficient_tuple

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).resolve().parent
IN_JSON = ROOT / "data" / "discoveries" / "exp_029_wide_search.json"
OUT_JSON = ROOT / "data" / "discoveries" / "exp_031_riordan_closure.json"

# Truncation order for Riordan products. Elements are equal iff their
# (g, f) coefficient tuples agree up to z^N.
N = 10

# Seed set size cap. Closure can balloon quickly; smaller seed = safer.
SEED_SIZE = 64

# Hard size cap for the closure. If we hit this, we stop expanding and
# report the partial closure.
MAX_CLOSURE = 2000

# Max rounds of multiplicative expansion.
MAX_ROUNDS = 5

z = sp.Symbol("z")


def _pair_to_rational(p) -> sp.Rational:
    if isinstance(p, list) and len(p) == 2:
        return sp.Rational(int(p[0]), int(p[1]))
    return sp.sympify(p)


def _coeffs_to_expr(coeffs) -> sp.Expr:
    """Rebuild a sympy polynomial in z from a coefficient list."""
    expr = sp.Integer(0)
    for k, c in enumerate(coeffs):
        c = _pair_to_rational(c) if not isinstance(c, sp.Expr) else c
        if c != 0:
            expr += c * z**k
    return expr


def _truncate(expr: sp.Expr, n: int) -> sp.Expr:
    """Truncate polynomial expression in z to degree <= n."""
    expanded = sp.expand(expr)
    out = sp.Integer(0)
    for k in range(n + 1):
        c = expanded.coeff(z, k)
        if c != 0:
            out += c * z**k
    return out


def _expr_to_key(expr: sp.Expr, n: int) -> tuple:
    """Canonical key: tuple of (p, q) for each z^0..z^n coefficient."""
    expanded = sp.expand(expr)
    out = []
    for k in range(n + 1):
        c = sp.nsimplify(sp.simplify(expanded.coeff(z, k)), rational=True)
        if not c.is_Rational:
            return None
        out.append((int(c.p), int(c.q)))
    return tuple(out)


def riordan_product(g1, f1, g2, f2, n: int):
    """(g1, f1) * (g2, f2) = (g1 * g2(f1), f2(f1)), truncated to degree n."""
    g2_at_f1 = g2.subs(z, f1)
    f2_at_f1 = f2.subs(z, f1)
    new_g = _truncate(g1 * g2_at_f1, n)
    new_f = _truncate(f2_at_f1, n)
    return new_g, new_f


def _element_key(g, f, n):
    """Combined hashable key for a Riordan element (g, f)."""
    kg = _expr_to_key(g, n)
    kf = _expr_to_key(f, n)
    if kg is None or kf is None:
        return None
    return (kg, kf)


def _reconstruct(survivor):
    """Rebuild (g, f) from an exp_029 survivor record."""
    even_params = {int(k): int(v) for k, v in survivor["even_params"].items()}
    odd_c_values = tuple(int(v) for v in survivor["odd_c_values"])
    g, f = make_pseudo_involution(
        even_params, N=N, odd_c_values=odd_c_values,
    )
    return _truncate(g, N), _truncate(f, N)


# --- pair-product job (top-level so multiprocessing can pickle it) ---

_GLOBAL_ELEMENTS: list[tuple[sp.Expr, sp.Expr]] = []


def _init_pool(elements):
    """Each worker receives the full element list via initializer to
    avoid pickling them with every task."""
    global _GLOBAL_ELEMENTS
    _GLOBAL_ELEMENTS = elements


def _product_job(pair_idx):
    """Compute the Riordan product of element pair (i, j); return its key
    and (serialised) expressions, plus pseudo-involution status."""
    i, j = pair_idx
    g1, f1 = _GLOBAL_ELEMENTS[i]
    g2, f2 = _GLOBAL_ELEMENTS[j]
    try:
        g, f = riordan_product(g1, f1, g2, f2, N)
    except Exception:
        return None
    key = _element_key(g, f, N)
    if key is None:
        return None
    try:
        is_pi = is_pseudo_involution(g, f, N=N)
    except Exception:
        is_pi = False
    return {
        "key": key,
        "g_coeffs": [list(p) for p in key[0]],
        "f_coeffs": [list(p) for p in key[1]],
        "is_pseudo_involution": bool(is_pi),
        "parents": (i, j),
    }


def _serialise_element(g, f, is_pi, origin) -> dict:
    gk = _expr_to_key(g, N)
    fk = _expr_to_key(f, N)
    return {
        "g_coeffs": [list(p) for p in gk],
        "f_coeffs": [list(p) for p in fk],
        "is_pseudo_involution": bool(is_pi),
        "origin": origin,
    }


def _pick_seed(survivors):
    """Pick SEED_SIZE lex-smallest survivors (by leftmost_g) for the seed."""
    def sort_key(s):
        return tuple((p[0], p[1]) for p in s["leftmost_g"])
    sorted_surv = sorted(survivors, key=sort_key)
    return sorted_surv[:SEED_SIZE]


def main():
    if not IN_JSON.exists():
        raise SystemExit(f"Missing input: {IN_JSON} -- run exp_029 first.")
    n_cpu = int(os.environ.get("SLURM_CPUS_ON_NODE", os.cpu_count() or 1))

    with open(IN_JSON) as fh:
        wide = json.load(fh)
    seed_survivors = _pick_seed(wide["survivors"])
    print(f"Seed: {len(seed_survivors)} lex-smallest survivors "
          f"(out of {len(wide['survivors'])})", flush=True)

    # Reconstruct seed elements + identity.
    elements: list[tuple[sp.Expr, sp.Expr]] = []
    metadata: list[dict] = []
    keys: dict[tuple, int] = {}

    identity = (sp.Integer(1), z)
    id_key = _element_key(*identity, N)
    elements.append(identity)
    metadata.append(_serialise_element(*identity, True, "identity"))
    keys[id_key] = 0

    for s in seed_survivors:
        try:
            g, f = _reconstruct(s)
        except Exception:
            continue
        key = _element_key(g, f, N)
        if key is None or key in keys:
            continue
        try:
            is_pi = is_pseudo_involution(g, f, N=N)
        except Exception:
            is_pi = False
        keys[key] = len(elements)
        elements.append((g, f))
        metadata.append(_serialise_element(
            g, f, is_pi,
            origin={
                "seed": True,
                "even_params": s["even_params"],
                "odd_c_values": s["odd_c_values"],
            },
        ))

    print(f"Seeded closure with {len(elements)} elements "
          f"(including identity). pseudo-involutions in seed: "
          f"{sum(1 for m in metadata if m['is_pseudo_involution'])}",
          flush=True)
    print(f"N={N}, MAX_CLOSURE={MAX_CLOSURE}, MAX_ROUNDS={MAX_ROUNDS}, "
          f"cores={n_cpu}", flush=True)

    rounds_log = []
    t_overall = time.time()

    for round_idx in range(1, MAX_ROUNDS + 1):
        size_before = len(elements)
        pairs = [(i, j) for i, j in iproduct(range(size_before), repeat=2)]
        n_pairs = len(pairs)
        print(f"\n--- Round {round_idx}: {n_pairs} pair-products to evaluate ---",
              flush=True)

        t_round = time.time()
        added_this_round = 0
        # Use initializer so each worker holds the global element list once.
        with Pool(processes=n_cpu, initializer=_init_pool,
                  initargs=(elements,)) as pool:
            for k, result in enumerate(
                pool.imap_unordered(_product_job, pairs, chunksize=64), 1
            ):
                if result is None:
                    continue
                key = result["key"]
                if key in keys:
                    continue
                # New element discovered. Add to closure.
                keys[key] = len(elements)
                # Rebuild expressions for downstream Riordan products.
                g_expr = _coeffs_to_expr(result["g_coeffs"])
                f_expr = _coeffs_to_expr(result["f_coeffs"])
                elements.append((g_expr, f_expr))
                metadata.append({
                    "g_coeffs": result["g_coeffs"],
                    "f_coeffs": result["f_coeffs"],
                    "is_pseudo_involution": result["is_pseudo_involution"],
                    "origin": {"product_of": list(result["parents"]),
                               "round": round_idx},
                })
                added_this_round += 1
                if len(elements) >= MAX_CLOSURE:
                    print(f"  hit MAX_CLOSURE={MAX_CLOSURE}; stopping early.",
                          flush=True)
                    break

        elapsed = time.time() - t_round
        n_pi = sum(1 for m in metadata if m["is_pseudo_involution"])
        rounds_log.append({
            "round": round_idx,
            "size_before": size_before,
            "size_after": len(elements),
            "added": added_this_round,
            "pseudo_involution_count": n_pi,
            "elapsed_seconds": round(elapsed, 1),
        })
        print(f"  added: {added_this_round}  total: {len(elements)}  "
              f"pseudo-involutions: {n_pi}  ({elapsed:.1f}s)", flush=True)

        if added_this_round == 0:
            print("  closure is stable -- done.", flush=True)
            break
        if len(elements) >= MAX_CLOSURE:
            break

    elapsed_total = time.time() - t_overall

    # Final pseudo-involution subgroup check: does the PI subset *itself*
    # close under multiplication?
    pi_indices = [i for i, m in enumerate(metadata) if m["is_pseudo_involution"]]
    pi_keys = {tuple(metadata[i]["g_coeffs"][0]) for i in pi_indices}  # placeholder; recomputed below
    pi_key_set = set()
    for i in pi_indices:
        gk = tuple(tuple(p) for p in metadata[i]["g_coeffs"])
        fk = tuple(tuple(p) for p in metadata[i]["f_coeffs"])
        pi_key_set.add((gk, fk))
    pi_closed = True
    leaks = 0
    if len(pi_indices) <= 200:
        for i in pi_indices:
            for j in pi_indices:
                g1, f1 = elements[i]
                g2, f2 = elements[j]
                try:
                    g, f = riordan_product(g1, f1, g2, f2, N)
                except Exception:
                    continue
                gk = tuple(tuple(p) for p in (_expr_to_key(g, N) or ()))
                fk = tuple(tuple(p) for p in (_expr_to_key(f, N) or ()))
                if (gk, fk) not in pi_key_set:
                    pi_closed = False
                    leaks += 1
    else:
        pi_closed = None  # skipped for speed

    summary = {
        "config": {
            "input": str(IN_JSON.relative_to(ROOT)),
            "N": N,
            "seed_size": SEED_SIZE,
            "max_closure": MAX_CLOSURE,
            "max_rounds": MAX_ROUNDS,
        },
        "stats": {
            "seed_input_count": len(seed_survivors),
            "closure_size": len(elements),
            "pseudo_involution_count": sum(1 for m in metadata
                                             if m["is_pseudo_involution"]),
            "rounds": rounds_log,
            "elapsed_seconds": round(elapsed_total, 1),
            "n_cores_used": n_cpu,
            "pseudo_involution_subset_closed": pi_closed,
            "pseudo_involution_subset_leaks": leaks,
        },
        "elements": metadata,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=2, default=str))

    print(f"\nDone in {elapsed_total:.1f}s.")
    print(f"  closure size:                   {len(elements)}")
    print(f"  pseudo-involutions in closure:  "
          f"{sum(1 for m in metadata if m['is_pseudo_involution'])}")
    print(f"  PI subset closed under product? {pi_closed}  "
          f"(leaks={leaks})")
    print(f"  written to: {OUT_JSON}")


if __name__ == "__main__":
    main()
