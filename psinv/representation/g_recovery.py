"""
Recover g from f via the functional equation g(z) * g(-f(z)) = 1.

Mathematical setup
------------------
Taking the logarithm of g(z)*g(-f(z)) = 1 with g(0) = 1 gives

        h(z) + h(-f(z)) = 0,                with h := log g.

Writing h(z) = sum_{n>=1} h_n z^n and A_{n,k} := [z^n] (-f(z))^k, the
[z^n] coefficient of h(z) + h(-f(z)) yields, for each n >= 1,

        -h_n * (1 + (-1)^n)  =  sum_{k=1}^{n-1} h_k * A_{n,k}.        (*)

Because f'(0) = 1, A_{n,n} = (-1)^n, which is what produces the
factor (1 + (-1)^n) on the left:

    n even:  the factor is 2  =>  h_n is determined uniquely by h_1, ..., h_{n-1}.
    n odd:   the factor is 0  =>  h_n is FREE, and (*) becomes a
                                  consistency constraint on h_1, ..., h_{n-1}.

For pseudo-involutory f (Theorem 4.1 of the paper) the consistency
constraints at odd n are automatically satisfied, so h_1, h_3, h_5, ...
are genuine degrees of freedom.

Mathematical consequence: for a fixed f, there is a multi-parameter
family of pseudo-involutions (g, f), one for each choice of odd h_n.
This is consistent with Prop 5.2 of the paper, which shows
(g, f) = ((1 - az)^r, z/(1 - az)) is a pseudo-involution for every r.

This module exposes the recursion as a constructive map:

    (f, odd_h_values) -> g(z) truncated at degree N.

The default odd_h_values = (1, 0, 0, ...) picks one canonical member
of the family. Callers searching the space should sweep the odd_h
values too.
"""
from __future__ import annotations

from typing import Sequence

import sympy as sp

z = sp.Symbol("z")


def g_from_f(
    f,
    N: int,
    odd_h_values: Sequence | None = None,
    verify_consistency: bool = True,
):
    """
    Recover g(z) from f(z) such that g(z) * g(-f(z)) = 1 and g(0) = 1.

    Parameters
    ----------
    f : sympy expression in z
        Pseudo-involutory companion. Required: f(0) = 0 and f'(0) = 1.
    N : int
        Truncation order. The returned polynomial has degree at most N.
    odd_h_values : sequence, optional
        Values of h_1, h_3, h_5, ... that select a member of the
        multi-parameter pseudo-involution family with the given f.
        Defaults to (1, 0, 0, ...). Missing entries default to 0.
    verify_consistency : bool
        If True, raise RuntimeError when an odd-n consistency
        constraint is violated, which signals that f is not a valid
        pseudo-involutory companion.

    Returns
    -------
    sympy polynomial in z
        g(z) = exp(h(z)) truncated at degree N.
    """
    if N < 1:
        return sp.Integer(1)

    if odd_h_values is None:
        odd_h_values = (sp.Integer(1),)

    # Precompute A_{n,k} = [z^n] (-f(z))^k  for 1 <= k <= n <= N.
    # We do this by maintaining a running truncation of (-f)^k.
    minus_f_truncated = sp.expand(sp.series(-f, z, 0, N + 1).removeO())
    powers = [sp.Integer(1), minus_f_truncated]  # powers[k] = (-f)^k mod z^{N+1}
    for _ in range(2, N + 1):
        nxt = sp.expand(powers[-1] * minus_f_truncated)
        # truncate
        nxt_trunc = sp.Integer(0)
        for j in range(N + 1):
            c = nxt.coeff(z, j)
            if c != 0:
                nxt_trunc += c * z**j
        powers.append(nxt_trunc)

    def A(n: int, k: int):
        return powers[k].coeff(z, n)

    # Solve for h_n.
    h: dict[int, sp.Expr] = {}
    odd_idx = 0
    for n in range(1, N + 1):
        rhs_sum = sum(
            h[k] * A(n, k) for k in range(1, n) if k in h and h[k] != 0
        )
        if n % 2 == 1:
            # Free parameter; consume from odd_h_values.
            if odd_idx < len(odd_h_values):
                h[n] = sp.sympify(odd_h_values[odd_idx])
            else:
                h[n] = sp.Integer(0)
            odd_idx += 1
            if verify_consistency:
                residual = sp.simplify(rhs_sum)
                if residual != 0:
                    raise RuntimeError(
                        f"g_from_f: odd-n consistency constraint at n={n} "
                        f"failed (residual = {residual}); f may not be a "
                        f"valid pseudo-involutory companion."
                    )
        else:
            # Even n: h_n is determined.
            h[n] = sp.simplify(-rhs_sum / 2)

    h_series = sum(h[n] * z**n for n in range(1, N + 1))
    g = sp.series(sp.exp(h_series), z, 0, N + 1).removeO()
    return sp.expand(g)


def g_from_f_via_c(
    f,
    N: int,
    odd_c_values: Sequence | None = None,
    verify_consistency: bool = True,
):
    """
    Recover g(z) from f(z) by sampling the odd c_n coefficients of g
    directly (instead of the log-g coefficients h_n).

    Mathematical setup
    ------------------
    Write g(z) = 1 + sum_{n>=1} c_n z^n. The functional equation
    g(z) * g(-f(z)) = 1 forces, at each [z^n]:

        n even:  2 c_n + (polynomial in c_1, ..., c_{n-1})  =  0
        n odd:   0 c_n + (polynomial in c_1, ..., c_{n-1})  =  0    (constraint)

    Sampling odd c_n directly is more useful than sampling odd h_n
    when looking for *integer-coefficient* pseudo-involutions: classical
    families (Pascal: c_n = 1; Catalan companion: c_n = Catalan numbers)
    sit on integer-c grid points but irrational h_n grid points.

    Parameters
    ----------
    f : sympy expression in z
        Pseudo-involutory companion. Required: f(0) = 0 and f'(0) = 1.
    N : int
        Truncation order.
    odd_c_values : sequence, optional
        Values of c_1, c_3, c_5, ....  Defaults to (1, 0, 0, ...).
        Missing entries default to 0.
    verify_consistency : bool
        Raise RuntimeError if any odd-n consistency check fails.

    Returns
    -------
    sympy polynomial in z
    """
    if N < 1:
        return sp.Integer(1)

    if odd_c_values is None:
        odd_c_values = (sp.Integer(1),)

    c_syms = sp.symbols(f"_cc1:{N + 1}")

    odd_subs: dict = {}
    for i, val in enumerate(odd_c_values):
        idx = 2 * i + 1
        if 1 <= idx <= N:
            odd_subs[c_syms[idx - 1]] = sp.sympify(val)
    for idx in range(1, N + 1, 2):
        odd_subs.setdefault(c_syms[idx - 1], sp.Integer(0))

    g_symbolic = sp.Integer(1) + sum(
        c_syms[i - 1] * z**i for i in range(1, N + 1)
    )
    prod = sp.series(g_symbolic * g_symbolic.subs(z, -f), z, 0, N + 1).removeO()
    diff = sp.expand(prod - 1)

    c_concrete = dict(odd_subs)
    for n in range(2, N + 1, 2):
        # diff[z^n] is linear in c_n (the unknown for this step), so
        # extract the linear coefficient directly. This avoids the
        # general-purpose sp.solve and sp.simplify which are 10-100x
        # slower than direct algebra when the coefficients are symbolic.
        cn = c_syms[n - 1]
        coeff_zn = sp.expand(diff.coeff(z, n).subs(c_concrete))
        beta = coeff_zn.coeff(cn, 1)
        alpha = coeff_zn.coeff(cn, 0)
        if beta == 0:
            raise RuntimeError(f"g_from_f_via_c: no solution at n = {n} "
                               f"(coefficient of c_n vanished)")
        c_concrete[cn] = sp.cancel(-alpha / beta)

    if verify_consistency:
        for n in range(1, N + 1, 2):
            residual = sp.expand(diff.coeff(z, n).subs(c_concrete))
            if sp.cancel(residual) != 0:
                raise RuntimeError(
                    f"g_from_f_via_c: odd-n consistency at n = {n} failed "
                    f"(residual = {residual}); f may not be pseudo-involutory."
                )

    return sp.expand(
        sp.Integer(1) + sum(c_concrete[c_syms[i - 1]] * z**i
                            for i in range(1, N + 1))
    )
