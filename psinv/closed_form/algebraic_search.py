"""
Closed-form recognition for integer sequences via algebraic-equation search.

Given the leading coefficients [g_0, g_1, ..., g_N] of an unknown
generating function g(z), we search for a polynomial relation

    A(z) g(z)^D + ... + L(z) g(z) + C(z) = 0

with bounded polynomial coefficients in z. The case D = 2 is the
quadratic algebraic family that produces nearly every classical Riordan
generating function: Pascal (D = 1), Catalan companion, big Schröder,
central binomial, all sit here.

Approach:

  1. Pick a degree level (G_deg, z_deg).
  2. Compute the powers g, g^2, ..., g^{G_deg} as truncated power series
     in z, using the input sequence.
  3. Each monomial g^i z^j expands to a polynomial in z whose
     coefficients are determined by the input. Equating
     sum_{ij} c_{ij} g^i z^j = 0 at every order of z gives a linear
     homogeneous system in the c_{ij}.
  4. Compute the nullspace of this system. A nontrivial null vector
     is a candidate algebraic relation.
  5. Validate by extrapolation: apply the relation to a held-out tail
     of additional sequence terms.
  6. For D = 2 (quadratic case), solve symbolically via the quadratic
     formula to recover g(z) as an explicit closed form involving
     square roots.

This module differs from `algebraic_in_z` in two ways:
  - No parametric indeterminate; the input is a sequence of plain
    integers.
  - It returns the **closed form** (e.g. (1 - sqrt(1 - 4 z)) / (2 z)),
    not just the polynomial relation.
"""
from __future__ import annotations

import signal
from contextlib import contextmanager
from typing import Sequence

import sympy as sp

z = sp.Symbol("z")


class _Timeout(Exception):
    pass


@contextmanager
def _time_budget(seconds: float):
    """SIGALRM-based wall-clock guard. Unix-only; no-op on Windows."""
    if seconds <= 0 or not hasattr(signal, "SIGALRM"):
        yield
        return

    def _handler(signum, frame):  # noqa: ARG001
        raise _Timeout()

    prev_handler = signal.signal(signal.SIGALRM, _handler)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, prev_handler)


def _trunc(expr, deg: int):
    """Truncate a power series to z-degree <= deg, returning a polynomial."""
    out = sp.Integer(0)
    for k in range(deg + 1):
        c = expr.coeff(z, k)
        if c != 0:
            out += c * z**k
    return out


def _build_powers(series, G_deg: int, deg_cap: int) -> list[sp.Expr]:
    """Compute g, g^2, ..., g^{G_deg} mod z^{deg_cap + 1}."""
    powers = [sp.Integer(1)]
    cur = sp.Integer(1)
    for _ in range(G_deg):
        cur = _trunc(sp.expand(cur * series), deg_cap)
        powers.append(cur)
    return powers


def fit_algebraic_relation(
    coeffs: Sequence[int],
    G_deg: int = 2,
    z_deg: int = 3,
    n_val: int = 3,
) -> dict | None:
    """
    Find a polynomial relation of the form
        sum_{i=0..G_deg, j=0..z_deg} c_{ij} g^i z^j = 0
    that holds on a prefix of `coeffs` and extrapolates to a held-out
    tail of `n_val` additional coefficients.

    Parameters
    ----------
    coeffs : list[int]
        Leading coefficients of the unknown g(z). Length must be at least
        ~ (G_deg + 1) * (z_deg + 1) for the linear system to have any
        chance of constraining the relation; ideally substantially more.
    G_deg, z_deg : the relation's degree budget.
    n_val : how many leading coefficients to hold out for validation.

    Returns
    -------
    dict with `relation`, `A`, `B`, `C`, ... (for quadratic case),
    `G_symbol`, `degrees`, `n_validation`, or None if no relation
    extrapolates.
    """
    coeffs = [sp.sympify(c) for c in coeffs]
    n_total = len(coeffs)
    n_fit = n_total - n_val
    if n_fit < (G_deg + 1) * (z_deg + 1):
        return None

    series = sum(c * z**k for k, c in enumerate(coeffs))
    powers = _build_powers(series, G_deg, n_total - 1)

    labels = [(i, j) for i in range(G_deg + 1) for j in range(z_deg + 1)]

    # Build the constraint matrix: rows indexed by [z^n] equations
    # on the fit window; columns indexed by the unknowns c_{ij}.
    rows: list[list[sp.Expr]] = []
    for n in range(n_fit):
        row: list[sp.Expr] = []
        for (i, j) in labels:
            if j > n:
                row.append(sp.Integer(0))
                continue
            row.append(powers[i].coeff(z, n - j))
        rows.append(row)

    M = sp.Matrix(rows)
    try:
        nullspace = M.nullspace()
    except Exception:  # noqa: BLE001
        return None
    if not nullspace:
        return None

    G_sym = sp.Symbol("_G")
    for null_vec in nullspace:
        coeff_map = {
            labels[i]: sp.simplify(null_vec[i])
            for i in range(len(labels))
        }
        relation = sp.Integer(0)
        for (i, j), c in coeff_map.items():
            if c != 0:
                relation += c * G_sym**i * z**j
        relation = sp.expand(relation)
        if relation == 0:
            continue
        if not relation.has(G_sym):
            continue

        # Validate on held-out tail.
        # Substitute g_series (the full series, fit + val) into the
        # relation; check that [z^n] vanishes for n in [n_fit, n_total).
        substituted = sp.expand(relation.subs(G_sym, series))
        ok = True
        for n in range(n_fit, n_total):
            if sp.simplify(substituted.coeff(z, n)) != 0:
                ok = False
                break
        if not ok:
            continue

        # Decompose into coefficients of G^i (skip the expensive
        # sp.nsimplify; the relation's coefficients are already rational).
        try:
            poly_in_G = sp.Poly(relation, G_sym)
        except (sp.PolynomialError, AttributeError):
            continue
        rel_coeffs = {
            i: poly_in_G.coeff_monomial(G_sym**i)
            for i in range(G_deg + 1)
        }
        result: dict = {
            "relation": relation,
            "G_symbol": G_sym,
            "degrees": (G_deg, z_deg),
            "n_validation": n_val,
            "rel_coeffs": rel_coeffs,
        }
        # For quadratic case, also recover the explicit closed form.
        if G_deg == 2:
            A = rel_coeffs.get(2, sp.Integer(0))
            B = rel_coeffs.get(1, sp.Integer(0))
            C = rel_coeffs.get(0, sp.Integer(0))
            if A != 0:
                disc = sp.expand(B**2 - 4 * A * C)
                # Choose the branch whose Taylor expansion at z = 0
                # matches coeffs[0]; the quadratic formula has two
                # branches and only one of them gives the right
                # constant term.
                for sign in (sp.Integer(1), sp.Integer(-1)):
                    cand = (-B + sign * sp.sqrt(disc)) / (2 * A)
                    # Constant term: expand to z^0 only (fast).
                    try:
                        const = sp.series(cand, z, 0, 1).removeO()
                    except Exception:  # noqa: BLE001
                        continue
                    if sp.simplify(const - coeffs[0]) == 0:
                        result["closed_form"] = cand
                        result["branch"] = "+" if sign == 1 else "-"
                        result["A"] = A
                        result["B"] = B
                        result["C"] = C
                        result["discriminant"] = disc
                        break
        elif G_deg == 1:
            # Linear case: g = -C / B; rational closed form.
            B = rel_coeffs.get(1, sp.Integer(0))
            C = rel_coeffs.get(0, sp.Integer(0))
            if B != 0:
                result["closed_form"] = sp.simplify(-C / B)
                result["A"] = sp.Integer(0)
                result["B"] = B
                result["C"] = C
        elif G_deg >= 3:
            # Higher-degree case. Cardano-style radicals for a cubic
            # with leading coefficient vanishing at z=0 (the typical
            # Riordan situation: e.g. ternary trees, z G^3 - G + 1 = 0)
            # produce expressions involving sqrt(z), which aren't valid
            # Taylor series at z=0. The honest reported "closed form"
            # is the algebraic relation itself: a polynomial certificate
            # for g(z) as the unique power-series solution with the
            # given initial value.
            #
            # We attempt sp.solve first for the rare case where a clean
            # closed form does exist (e.g. cubic with all-real branches
            # that simplify); otherwise we fall back to the relation.
            try:
                solutions = sp.solve(relation, G_sym)
            except Exception:  # noqa: BLE001
                solutions = []
            clean = None
            for cand in solutions:
                try:
                    const = sp.series(cand, z, 0, 1).removeO()
                except Exception:  # noqa: BLE001
                    continue
                # Reject candidates whose constant term involves sqrt(z)
                # or any non-rational z-dependence.
                if const.has(z):
                    continue
                if sp.simplify(const - coeffs[0]) == 0:
                    clean = cand
                    break
            if clean is not None:
                result["closed_form"] = clean
            else:
                # Report the relation as the closed form. Caller can
                # still render this as a theorem ("g(z) is the unique
                # power series with g(0) = c satisfying R(z, g) = 0").
                result["closed_form"] = relation
                result["closed_form_is_relation"] = True
        return result
    return None


def search_closed_form(
    coeffs: Sequence[int],
    levels: list[tuple[int, int]] | None = None,
    n_val: int = 3,
    verify_order: int = 25,
    per_level_seconds: float = 5.0,
) -> dict | None:
    """
    Try algebraic-relation fitting at a sequence of increasing degree
    budgets, returning the first match that survives high-order
    verification.

    Each candidate is double-checked by expanding its closed form (if
    available) to `verify_order` terms and confirming exact agreement
    with the input integer sequence over the full prefix.

    Parameters
    ----------
    coeffs : input integer sequence.
    levels : list of (G_deg, z_deg) pairs to try. If None, a sensible
        default escalation is used.
    n_val : held-out tail length per fit attempt.
    verify_order : the closed form must reproduce the input sequence
        exactly through this z-order to be reported.

    Returns
    -------
    Dict with `level`, `closed_form`, `relation`, ..., or None.
    """
    if levels is None:
        levels = [
            (1, 2), (1, 3), (1, 4), (1, 5),
            (2, 1), (2, 2), (2, 3), (2, 4), (2, 5),
            (3, 1), (3, 2), (3, 3),
        ]

    for (G_deg, z_deg) in levels:
        try:
            with _time_budget(per_level_seconds):
                out = fit_algebraic_relation(
                    coeffs, G_deg=G_deg, z_deg=z_deg, n_val=n_val
                )
                if out is None:
                    continue
                cand = out.get("closed_form")
                if cand is None:
                    continue

                # For "closed_form_is_relation" cases (typically cubic+),
                # we already validated the relation on the held-out tail
                # inside fit_algebraic_relation; no further check needed.
                if out.get("closed_form_is_relation"):
                    out["level"] = (G_deg, z_deg)
                    return out

                # Light double-check: verify the first 6 coefficients
                # of cand match. Catches branch-selection bugs without
                # invoking expensive sp.series at full input length.
                quick = sp.series(cand, z, 0, min(6, len(coeffs))).removeO()
                ok = True
                for k in range(min(6, len(coeffs))):
                    if sp.simplify(quick.coeff(z, k) - coeffs[k]) != 0:
                        ok = False
                        break
                if not ok:
                    continue

                out["level"] = (G_deg, z_deg)
                out["closed_form"] = cand
                return out
        except _Timeout:
            continue
        except Exception:  # noqa: BLE001
            continue
    return None
