"""
Verify a symbolic one-parameter family (g(a, z), f(a, z)).

Two independent checks:

1. Witness reproduction.
   For every member (a_i, d_i) of the originating cluster, substitute
   a -> a_i into the symbolic leftmost column of g(a, z) and confirm
   it matches d_i["leftmost_g"] coefficient-by-coefficient. This is a
   sanity check that the symbolic family genuinely passes through
   each discovery.

2. Symbolic pseudo-involution identity.
   Call `is_pseudo_involution(g(a, z), f(a, z), N=...)` with `a` left
   as a free sympy indeterminate. Both defining identities
       Phi(Phi(z)) - z == 0
       g(z) * g(-f(z)) - 1 == 0
   are checked at every order of z up to N; each coefficient must
   simplify to identically zero as a polynomial in a. A pass here
   certifies the family mod z^N over any commutative ring of
   characteristic zero.
"""
from __future__ import annotations

from typing import Iterable

import sympy as sp

from psinv.oracle.verify import is_pseudo_involution

z = sp.Symbol("z")


def _leftmost_column_at(g_expr: sp.Expr, a_sym: sp.Symbol,
                        a_val, n_terms: int) -> list[int]:
    """Substitute a -> a_val into g(a, z) and return [g_0, ..., g_{n-1}]."""
    g_specialised = sp.expand(g_expr.subs(a_sym, sp.sympify(a_val)))
    out: list[int] = []
    for k in range(n_terms):
        c = sp.simplify(g_specialised.coeff(z, k))
        if c.has(sp.Symbol):
            out.append(c)  # symbolic — return as-is for diagnostics
        else:
            try:
                out.append(int(c))
            except (TypeError, ValueError):
                out.append(c)
    return out


def check_witness_reproduction(family: dict, members: Iterable[tuple]) -> dict:
    """
    For each (a_val, discovery) in `members`, substitute a -> a_val into
    g(a, z) and compare to the discovery's leftmost_g.

    Returns dict:
        - all_match:  True iff every member's leftmost column matches
        - matches:    list of bool, one per member
        - mismatches: list of (a_val, expected, actual) for failing members
    """
    g_expr = family["g"]
    a_sym = family["a"]
    matches: list[bool] = []
    mismatches: list[tuple] = []
    for a_val, d in members:
        expected = list(d["leftmost_g"])
        actual = _leftmost_column_at(g_expr, a_sym, a_val, len(expected))
        ok = all(
            (isinstance(x, int) and x == y) or sp.simplify(x - y) == 0
            for x, y in zip(actual, expected)
        )
        matches.append(ok)
        if not ok:
            mismatches.append((a_val, expected, actual))
    return {
        "all_match": all(matches) if matches else False,
        "matches": matches,
        "mismatches": mismatches,
    }


def check_symbolic_identity(family: dict, N: int = 10) -> dict:
    """
    Verify Phi(Phi(z)) == z and g(z) * g(-f(z)) == 1 with `a` symbolic,
    up to truncation order N.
    """
    g = family["g"]
    f = family["f"]
    details = is_pseudo_involution(g, f, N=N, return_details=True)
    return {
        "phi_is_involution": bool(details["phi_is_involution"]),
        "g_equation_holds": bool(details["g_equation_holds"]),
        "is_pseudo_involution": bool(details["is_pseudo_involution"]),
        "order": N,
    }


def verify_family(
    family: dict,
    members: Iterable[tuple],
    symbolic_order: int = 10,
) -> dict:
    """
    Run both verification checks. Returns a dict with `witness_check`,
    `symbolic_check`, and `verified` (True iff both pass).
    """
    if not family.get("construction_ok"):
        return {
            "verified": False,
            "construction_ok": False,
            "error": family.get("error"),
        }
    w = check_witness_reproduction(family, members)
    s = check_symbolic_identity(family, N=symbolic_order)
    return {
        "verified": bool(w["all_match"] and s["is_pseudo_involution"]),
        "construction_ok": True,
        "witness_check": w,
        "symbolic_check": s,
    }
