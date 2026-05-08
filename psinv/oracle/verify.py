"""
Symbolic verification of Riordan pseudo-involutions.

Theorem 3.2 (Davenport, Dixon, Doumbia 2026).
A Riordan array D = (g, f) is a pseudo-involution if and only if both:

    1.  Phi(Phi(z)) == z         where Phi(z) = f(-z),
    2.  g(z) * g(-f(z)) == 1.

Both checks are performed up to order N as truncated power series
identities. SymPy is used to carry out the algebra exactly. For very
high orders or many candidates, this should be replaced by numerical
pre-screening followed by an exact SymPy or SageMath confirmation;
see psinv/oracle/jax_prefilter.py (planned, Phase 1).
"""
from __future__ import annotations

import sympy as sp

z = sp.Symbol("z")


def _truncate(expr, N: int):
    """Taylor-expand ``expr`` at z = 0 and drop terms of degree > N."""
    return sp.series(expr, z, 0, N + 1).removeO()


def _is_zero_to_order(expr, N: int) -> bool:
    """True iff every coefficient of z^0, ..., z^N in ``expr`` is zero."""
    truncated = sp.expand(_truncate(expr, N))
    if truncated == 0:
        return True
    for k in range(N + 1):
        if sp.simplify(truncated.coeff(z, k)) != 0:
            return False
    return True


def is_compositional_involution(phi, N: int = 20) -> bool:
    """Return True iff phi(phi(z)) == z up to order N."""
    composed = phi.subs(z, phi)
    return _is_zero_to_order(composed - z, N)


def satisfies_g_equation(g, f, N: int = 20) -> bool:
    """Return True iff g(z) * g(-f(z)) == 1 up to order N."""
    g_at_neg_f = g.subs(z, -f)
    return _is_zero_to_order(g * g_at_neg_f - 1, N)


def is_pseudo_involution(g, f, N: int = 20, return_details: bool = False):
    """
    Verify that the Riordan array (g, f) is a pseudo-involution.

    Parameters
    ----------
    g, f : sympy expressions in the symbol ``z``
        The two generating functions defining the Riordan array.
    N : int
        Truncation order. The check is exact for coefficients of
        z^0 through z^N.
    return_details : bool
        If True, return a dict with the individual sub-checks.

    Returns
    -------
    bool or dict
    """
    phi = f.subs(z, -z)
    phi_ok = is_compositional_involution(phi, N)
    g_ok = satisfies_g_equation(g, f, N)
    if return_details:
        return {
            "phi_is_involution": phi_ok,
            "g_equation_holds": g_ok,
            "is_pseudo_involution": bool(phi_ok and g_ok),
        }
    return bool(phi_ok and g_ok)
