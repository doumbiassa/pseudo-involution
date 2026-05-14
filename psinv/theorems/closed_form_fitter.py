"""
Closed-form recognition for one-parameter pseudo-involution families.

Phase 2 of the auto-theorem pipeline. Each Phase-1 family is a power
series G(a, z) = sum_n g_n(a) z^n with each g_n a polynomial in a.
Here we attempt to recognise G(a, z) (and the matching f-component
F(a, z)) as a *closed form* in (a, z) by guessing a low-degree
algebraic relation.

Two guessers, tried in order:

  rational_in_z   try G(a, z) = P(a, z) / Q(a, z) with Q(a, 0) = 1
                  and P, Q polynomials in z with coefficients in
                  Q[a]. Linear in the unknown coefficients.

  algebraic_in_z  try a polynomial relation R(a, z, G) = 0 of low
                  total z-degree and low G-degree, with coefficients
                  polynomial in a. Linear in the unknown coefficients.

Both are validated by **extrapolation**: fit on a prefix of the
truncated series, then check the candidate identity also holds on a
held-out tail. A fit that lacks an extrapolation tail is not reported.
"""
from __future__ import annotations

from itertools import product

import sympy as sp

z = sp.Symbol("z")


def _coeffs(series, n_lo: int, n_hi: int) -> list[sp.Expr]:
    """[z^n] series for n in [n_lo, n_hi]; result is one expr per index."""
    return [sp.expand(series.coeff(z, n)) for n in range(n_lo, n_hi + 1)]


def fit_rational_in_z(
    series,
    a_sym: sp.Symbol,
    n_fit: int,
    n_val: int,
    max_q: int = 4,
) -> dict | None:
    """
    Guess G(a, z) = P(a, z) / Q(a, z) with polynomial coefficients in a.

    Parameters
    ----------
    series : sympy expression in z and a_sym, the power series to fit.
    a_sym  : the indeterminate (Phase-1 introduces a single one).
    n_fit  : number of leading coefficients used to set up the linear
             system (deg P + deg Q must equal n_fit - 1 for the system
             to be square; we sweep deg Q from 1 to max_q).
    n_val  : number of held-out tail coefficients; the candidate must
             reproduce *all* of them for the fit to be accepted.
    max_q  : maximum denominator degree to try.

    Returns
    -------
    dict with `P`, `Q`, `expr` (the simplified rational), `degrees`
    (deg_p, deg_q), `n_validation`; or None if no fit extrapolates.
    """
    if n_fit < 4 or n_val < 2:
        return None

    fit_part = sum(c * z**k for k, c in enumerate(_coeffs(series, 0, n_fit - 1)))
    val_coeffs = _coeffs(series, n_fit, n_fit + n_val - 1)

    for deg_q in range(1, max_q + 1):
        deg_p = n_fit - 1 - deg_q
        if deg_p < 0:
            continue
        p_syms = sp.symbols(f"_p0:{deg_p+1}")
        q_syms = sp.symbols(f"_q1:{deg_q+1}")
        P = sum(p_syms[i] * z**i for i in range(deg_p + 1))
        Q = 1 + sum(q_syms[i] * z**(i + 1) for i in range(deg_q))
        residual = sp.expand(P - fit_part * Q)
        eqs = [residual.coeff(z, k) for k in range(n_fit)]
        try:
            sol = sp.solve(eqs, list(p_syms) + list(q_syms), dict=True)
        except Exception:  # noqa: BLE001
            continue
        if not sol:
            continue
        d = sol[0]
        # Set any free remaining unknowns to zero (over-determined cases).
        for s in list(p_syms) + list(q_syms):
            d.setdefault(s, sp.Integer(0))
        P_sol = sp.expand(P.subs(d))
        Q_sol = sp.expand(Q.subs(d))
        if Q_sol == 0:
            continue

        # Validate via the equation P - G_series * Q = 0 mod z^{n_fit+n_val}.
        # We already enforced this on [0, n_fit); check the tail.
        full_series = sum(c * z**k for k, c in enumerate(
            _coeffs(series, 0, n_fit + n_val - 1)
        ))
        residual = sp.expand(P_sol - full_series * Q_sol)
        ok = True
        for k in range(n_fit, n_fit + n_val):
            if sp.simplify(residual.coeff(z, k)) != 0:
                ok = False
                break
        if ok:
            return {
                "P": P_sol,
                "Q": Q_sol,
                "expr": sp.cancel(P_sol / Q_sol),
                "degrees": (deg_p, deg_q),
                "n_validation": n_val,
            }
    return None


def fit_algebraic_in_z(
    series,
    a_sym: sp.Symbol,
    n_fit: int,
    n_val: int,
    G_deg: int = 2,
    z_deg: int = 3,
    a_deg: int = 2,
) -> dict | None:
    """
    Guess a polynomial relation R(G, z, a) = 0 of the form

        sum_{i, j, k} c_{ijk} G^i z^j a^k = 0,            0 <= i <= G_deg,
                                                          0 <= j <= z_deg,
                                                          0 <= k <= a_deg.

    Strategy:
      1. Compute the powers G, G^2, ..., G^{G_deg} mod z^{n_fit + n_val}
         using the truncated series for G.
      2. Each monomial G^i z^j a^k expands as a polynomial in (z, a).
         Pick out the coefficient of z^n for n = 0, ..., n_fit - 1; this
         is a polynomial in a. Equating it to zero for every power of a
         gives a linear system in the c_{ijk}.
      3. Find a basis for the nullspace. A nontrivial null vector is a
         candidate relation.
      4. Validate by checking the relation also annihilates [z^n] for
         n = n_fit, ..., n_fit + n_val - 1.

    The result, when present, is a polynomial relation that the
    closed-form G(a, z) must satisfy; the actual closed form is then
    recovered by solving this polynomial for G.
    """
    if n_fit < 5 or n_val < 2:
        return None

    fit_coeffs = _coeffs(series, 0, n_fit - 1)
    val_coeffs = _coeffs(series, n_fit, n_fit + n_val - 1)
    full_part = sum(
        c * z**k for k, c in enumerate(fit_coeffs + val_coeffs)
    )

    # Powers of G mod z^{n_fit + n_val}.
    def trunc(expr, deg):
        out = sp.Integer(0)
        for j in range(deg + 1):
            cj = expr.coeff(z, j)
            if cj != 0:
                out += cj * z**j
        return out

    G_powers = [sp.Integer(1)]
    cur = sp.Integer(1)
    deg_cap = n_fit + n_val - 1
    for _ in range(G_deg):
        cur = trunc(sp.expand(cur * full_part), deg_cap)
        G_powers.append(cur)

    # Enumerate monomial labels.
    labels = [
        (i, j, k)
        for i in range(G_deg + 1)
        for j in range(z_deg + 1)
        for k in range(a_deg + 1)
    ]

    # For each monomial G^i z^j a^k, expand and collect coefficient of
    # z^n for n = 0..n_fit-1 as a polynomial in a. Decompose into
    # coefficients of a^m for m = 0..a_max (a_max set generously).
    a_max = (a_deg + G_deg * (a_deg + 1)) + 2  # over-estimate

    rows: list[list[sp.Expr]] = []
    for n in range(n_fit):
        for m in range(a_max + 1):
            row: list[sp.Expr] = []
            for (i, j, k) in labels:
                coeff_zn = sp.Poly(G_powers[i] * z**j, z).nth(n) if (
                    G_powers[i] * z**j
                ).has(z) else (sp.Integer(1) if n == j else sp.Integer(0))
                # The contribution to z^n is coeff_zn * a^k; the
                # coefficient of a^m is coeff_zn if (m == k + ... hmm).
                # But coeff_zn itself is a polynomial in a. So the full
                # contribution to z^n a^m is (coeff of a^{m - k} in
                # coeff_zn) for the term c_{ijk} a^k * coeff_zn.
                target = m - k
                if target < 0:
                    row.append(sp.Integer(0))
                else:
                    poly = sp.Poly(coeff_zn, a_sym)
                    row.append(poly.nth(target))
            rows.append(row)

    M = sp.Matrix(rows)
    try:
        nullspace = M.nullspace()
    except Exception:  # noqa: BLE001
        return None
    if not nullspace:
        return None

    # Each null vector gives a candidate relation.
    # Build candidate relations and validate by extrapolation.
    for null_vec in nullspace:
        coeffs_dict = {
            labels[i]: sp.simplify(null_vec[i])
            for i in range(len(labels))
        }
        # Build R = sum c_{ijk} G^i z^j a^k as a polynomial in G, z, a.
        # We need G symbolic — use a fresh symbol.
        G_sym = sp.Symbol("_G")
        R = sp.Integer(0)
        for (i, j, k), c in coeffs_dict.items():
            if c == 0:
                continue
            R += c * G_sym**i * z**j * a_sym**k
        R = sp.expand(R)
        if R == 0:
            continue
        # Reject if R has no G dependence (just a polynomial in a, z).
        if not R.has(G_sym):
            continue
        # Validate by substituting the series for G and checking the
        # z-coefficients on the held-out tail.
        R_series = sp.expand(R.subs(G_sym, full_part))
        ok = True
        for n in range(n_fit, n_fit + n_val):
            c_n = sp.simplify(R_series.coeff(z, n))
            if c_n != 0:
                ok = False
                break
        if not ok:
            continue
        # Found one.
        return {
            "relation": R,  # polynomial in (_G, z, a)
            "G_symbol": G_sym,
            "G_deg": G_deg,
            "z_deg": z_deg,
            "a_deg": a_deg,
            "n_validation": n_val,
        }
    return None
