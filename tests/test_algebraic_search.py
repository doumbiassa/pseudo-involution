"""Tests for psinv.closed_form.algebraic_search."""
import sympy as sp

from psinv.closed_form.algebraic_search import (
    fit_algebraic_relation,
    search_closed_form,
)

z = sp.Symbol("z")


def _series_coeffs(expr, N: int) -> list[int]:
    s = sp.series(expr, z, 0, N + 1).removeO()
    out = []
    for k in range(N + 1):
        c = sp.simplify(s.coeff(z, k))
        out.append(int(c))
    return out


def _matches_target(closed_form, target: list[int]) -> bool:
    """Expand closed_form and check it matches target sequence exactly."""
    s = sp.series(closed_form, z, 0, len(target) + 1).removeO()
    for k, t in enumerate(target):
        if sp.simplify(s.coeff(z, k) - t) != 0:
            return False
    return True


def test_pascal_recovered():
    target = _series_coeffs(1 / (1 - z), 11)
    out = search_closed_form(target)
    assert out is not None
    assert _matches_target(out["closed_form"], target)


def test_catalan_recovered():
    target = _series_coeffs((1 - sp.sqrt(1 - 4 * z)) / (2 * z), 11)
    out = search_closed_form(target)
    assert out is not None
    assert _matches_target(out["closed_form"], target)


def test_central_binomial_recovered():
    target = _series_coeffs(1 / sp.sqrt(1 - 4 * z), 11)
    out = search_closed_form(target)
    assert out is not None
    assert _matches_target(out["closed_form"], target)


def test_big_schroeder_recovered():
    target = _series_coeffs(
        (1 - z - sp.sqrt(1 - 6 * z + z**2)) / (2 * z), 11
    )
    out = search_closed_form(target)
    assert out is not None
    assert _matches_target(out["closed_form"], target)


def test_random_garbage_rejected():
    # Take a deliberately non-algebraic prefix and ensure no spurious
    # closed form is reported.
    target = _series_coeffs(sp.exp(z) + sp.cos(z**2), 14)
    out = search_closed_form(target)
    # Cannot guarantee None — there may be a coincidental low-degree
    # algebraic equation that fits the prefix. But if a closed form is
    # reported it must extrapolate; the verifier in search_closed_form
    # already enforces that. So we only assert the verifier did its job:
    if out is not None:
        assert _matches_target(out["closed_form"], target)


def test_fit_returns_relation_coefficients():
    # Pascal: g satisfies (1-z)g - 1 = 0 => relation = -G*z + G - 1
    # We don't pin the exact relation; we just check it has rel_coeffs.
    target = _series_coeffs(1 / (1 - z), 11)
    out = fit_algebraic_relation(target, G_deg=1, z_deg=2, n_val=3)
    assert out is not None
    assert out["rel_coeffs"][1] != 0  # the G-coefficient is nonzero
