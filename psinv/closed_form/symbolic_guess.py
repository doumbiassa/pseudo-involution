"""
Sympy-based attempt at recognising the closed form of a power series
from its leading coefficients.

This is a best-effort module. For the truly classical pseudo-involutions
in our search (Pascal, Catalan companion, etc.), the closed forms are
known and well-documented; the OEIS-extractor module handles those.

For novel discoveries that do not match an OEIS entry, we attempt:
  - rational-function fitting (Padé approximants)
  - hypergeometric/D-finite recognition via sympy.concrete.guess
  - direct pattern match against a small library of known families
"""
from __future__ import annotations

from typing import Sequence

import sympy as sp

z = sp.Symbol("z")


def guess_gf(
    coeffs: Sequence[int],
    max_denominator_degree: int = 3,
    validation_coeffs: Sequence[int] | None = None,
) -> dict:
    """
    Best-effort guess at the generating function for an integer sequence.

    The approach: fit a low-degree rational function P(z)/Q(z) to a
    prefix of the input coefficients and **validate** by checking the
    fit reproduces the remaining coefficients. A Padé approximant of
    degree (p, q) summing to n - 1 will always interpolate n input
    coefficients exactly, so the fit alone proves nothing. We hold
    back the tail of the input as a validation set.

    Parameters
    ----------
    coeffs : the leading coefficients of the unknown GF
    max_denominator_degree : try denominators of degree 1, 2, ..., this value
    validation_coeffs : if given, the next several coefficients used to
        validate the rational fit. If not given, we split `coeffs` into
        fit/validate halves.

    Returns a dict with:
        - rational:    sympy expression if a low-degree rational fit
                       extrapolates correctly, else None
        - confidence:  number of validation coefficients matched
        - degree:      (deg_p, deg_q) of the rational fit if any
        - notes:       free-form
    """
    coeffs = [int(c) for c in coeffs]
    n = len(coeffs)
    if n < 6:
        return {"rational": None, "confidence": 0, "degree": None,
                "notes": "too few coefficients"}

    # Validation split. Use last ~third as held out.
    if validation_coeffs is None:
        n_fit = max(n - 4, n // 2 + 1)
        fit_coeffs = coeffs[:n_fit]
        val_coeffs = coeffs[n_fit:]
    else:
        fit_coeffs = coeffs
        val_coeffs = [int(c) for c in validation_coeffs]
    n_fit = len(fit_coeffs)
    n_val = len(val_coeffs)
    if n_val < 2:
        return {"rational": None, "confidence": 0, "degree": None,
                "notes": "not enough validation coeffs"}

    fit_series = sum(c * z**i for i, c in enumerate(fit_coeffs))
    notes: list[str] = []
    best_fit = None
    best_conf = 0
    best_deg: tuple[int, int] | None = None

    for deg_q in range(1, max_denominator_degree + 1):
        deg_p = n_fit - 1 - deg_q
        if deg_p < 0:
            continue
        try:
            p_syms = sp.symbols(f"_p0:{deg_p+1}")
            q_syms = sp.symbols(f"_q1:{deg_q+1}")
            P = sum(p_syms[i] * z**i for i in range(deg_p + 1))
            Q = 1 + sum(q_syms[i] * z**(i + 1) for i in range(deg_q))
            diff = sp.expand(P - fit_series * Q)
            eqs = [diff.coeff(z, k) for k in range(n_fit)]
            sol = sp.solve(eqs, list(p_syms) + list(q_syms), dict=True)
            if not sol or not isinstance(sol, list):
                continue
            d = sol[0]
            P_sol = P.subs(d)
            Q_sol = Q.subs(d)
            if Q_sol == 1:
                continue
            cand = sp.simplify(P_sol / Q_sol)

            # ---- validate by expanding the candidate to higher order ----
            try:
                expanded = sp.series(cand, z, 0, n_fit + n_val).removeO()
                expanded = sp.expand(expanded)
                conf = 0
                for k in range(n_val):
                    coeff_k = expanded.coeff(z, n_fit + k)
                    if sp.simplify(coeff_k - val_coeffs[k]) == 0:
                        conf += 1
                    else:
                        break
            except Exception:  # noqa: BLE001
                continue

            if conf > best_conf:
                best_conf = conf
                best_fit = cand
                best_deg = (deg_p, deg_q)
        except Exception:  # noqa: BLE001
            continue

    if best_fit is None:
        notes.append("no rational fit at given degree")
    else:
        notes.append(
            f"rational degree {best_deg}, "
            f"matches {best_conf}/{n_val} validation coeffs"
        )

    # Require ALL validation coefficients to match to accept the fit.
    accepted = best_fit if best_conf == n_val else None
    return {
        "rational": accepted,
        "confidence": best_conf,
        "n_validation": n_val,
        "degree": best_deg,
        "notes": "; ".join(notes),
    }
