"""Tests for psinv.theorems.closed_form_fitter."""
import sympy as sp

from psinv.theorems.closed_form_fitter import (
    fit_algebraic_in_z,
    fit_rational_in_z,
)

z = sp.Symbol("z")
a = sp.Symbol("a")


def _series(expr, N):
    return sp.series(expr, z, 0, N + 1).removeO()


def test_rational_pascal_like():
    g = _series(1 / (1 - a * z), 14)
    out = fit_rational_in_z(g, a, n_fit=10, n_val=4, max_q=3)
    assert out is not None
    # P/Q must equal 1/(1 - a z) up to sign.
    diff = sp.simplify(out["P"] / out["Q"] - 1 / (1 - a * z))
    assert diff == 0


def test_rational_fibonacci_like():
    g = _series(1 / (1 - z - a * z**2), 14)
    out = fit_rational_in_z(g, a, n_fit=10, n_val=4, max_q=3)
    assert out is not None
    diff = sp.simplify(out["P"] / out["Q"] - 1 / (1 - z - a * z**2))
    assert diff == 0


def test_rational_rejects_transcendental():
    # exp(a z) is not rational. Padé will fit any prefix; the
    # extrapolation tail will catch it.
    g = _series(sp.exp(a * z), 14)
    out = fit_rational_in_z(g, a, n_fit=8, n_val=4, max_q=3)
    assert out is None


def test_algebraic_catalan():
    G = _series((1 - sp.sqrt(1 - 4 * a * z)) / (2 * a * z), 14)
    out = fit_algebraic_in_z(G, a, n_fit=10, n_val=4,
                             G_deg=2, z_deg=2, a_deg=2)
    assert out is not None
    rel = out["relation"]
    G_sym = out["G_symbol"]
    # Plug the series back in and check the relation is identically 0
    # up to higher order than we fit.
    substituted = sp.expand(rel.subs(G_sym, G))
    for k in range(15):
        assert sp.simplify(substituted.coeff(z, k)) == 0


def test_algebraic_rejects_genuinely_transcendental():
    # exp(a z) has no finite algebraic equation in (G, z, a).
    G = _series(sp.exp(a * z), 14)
    out = fit_algebraic_in_z(G, a, n_fit=10, n_val=4,
                             G_deg=2, z_deg=2, a_deg=2)
    assert out is None
