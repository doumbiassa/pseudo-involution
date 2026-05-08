"""
Free-parameter construction of compositional involutions.

Theorem 4.1 (Davenport, Dixon, Doumbia 2026).
For Phi(z) = -z + sum_{k >= 2} b_k z^k satisfying Phi(Phi(z)) = z,
the even-indexed coefficients b_2, b_4, b_6, ... are free parameters
and the odd-indexed coefficients b_3, b_5, b_7, ... are uniquely
determined by a triangular recursion derived from the equations
[z^n] Phi(Phi(z)) = 0.

This module exposes the recursion as a constructive map
    {even-indexed coefficients}  ->  Phi(z)  truncated at degree N
which the ML proposer (Phase 2) will use to parameterize the search
space — the model only needs to predict even-indexed coefficients.
"""
from __future__ import annotations

import sympy as sp

z = sp.Symbol("z")


def phi_from_even_params(even_params: dict, N: int):
    """
    Build the truncated involution Phi(z) of degree N from even-indexed
    free parameters, deriving the odd-indexed coefficients by recursion.

    Parameters
    ----------
    even_params : dict
        Maps even integer k >= 2 to its coefficient (numeric or symbolic).
        Missing keys default to 0.
    N : int
        Truncation degree.

    Returns
    -------
    sympy expression
        Phi(z) = -z + sum_{k=2}^{N} b_k z^k.
    """
    coeffs: dict = {1: sp.Integer(-1)}
    for k, v in even_params.items():
        if k % 2 != 0 or k < 2:
            raise ValueError(f"Index {k} must be an even integer >= 2.")
        if k <= N:
            coeffs[k] = sp.sympify(v)

    for n in range(3, N + 1, 2):
        bn = sp.Symbol(f"_b_{n}")
        partial = sum(c * z**k for k, c in {**coeffs, n: bn}.items())
        composed = sp.series(partial.subs(z, partial), z, 0, n + 1).removeO()
        eq = sp.expand(composed - z).coeff(z, n)
        sol = sp.solve(eq, bn)
        if not sol:
            raise RuntimeError(f"Recursion failed at n = {n}.")
        coeffs[n] = sp.simplify(sol[0])

    return sum(c * z**k for k, c in sorted(coeffs.items()))


def f_from_phi(phi):
    """f(z) = Phi(-z), the second component of the Riordan pseudo-involution."""
    return phi.subs(z, -z)
