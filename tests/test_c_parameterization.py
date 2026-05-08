"""Tests for the c-parameterisation of the multi-parameter g family."""
import sympy as sp

from psinv import make_pseudo_involution
from psinv.oracle.verify import is_pseudo_involution
from psinv.representation.g_recovery import g_from_f_via_c

z = sp.Symbol("z")


def test_pascal_recovered_with_all_ones():
    """Pascal: c_n = 1 for all n; in particular c_1 = c_3 = c_5 = c_7 = 1."""
    f = z / (1 - z)
    g = g_from_f_via_c(f, N=8, odd_c_values=(1, 1, 1, 1))
    expected = sp.expand(sp.series(1 / (1 - z), z, 0, 9).removeO())
    assert sp.simplify(g - expected) == 0


def test_big_schroder_recovered_with_actual_odd_c():
    """Big Schröder leftmost: 1, 2, 6, 22, 90, 394, ... so odd c's are 2, 22, 394."""
    r = (1 - z - sp.sqrt(1 - 6 * z + z**2)) / (2 * z)
    f = z * r**2
    g = g_from_f_via_c(f, N=6, odd_c_values=(2, 22, 394))
    expected = sp.expand(sp.series(r, z, 0, 7).removeO())
    assert sp.simplify(g - expected) == 0


def test_pipeline_via_c_yields_pseudo_involution():
    g, f = make_pseudo_involution({2: 1, 4: 1}, N=8, odd_c_values=(1, 1, 1))
    assert is_pseudo_involution(g, f, N=8)


def test_default_c_values_yield_pseudo_involution():
    """Default odd_c_values = (1,) — all higher odd c's default to 0."""
    g, f = make_pseudo_involution({2: 1, 4: 0}, N=8)
    assert is_pseudo_involution(g, f, N=8)


def test_c_parameterization_default_pipeline():
    """make_pseudo_involution with no odd values defaults to c-parameterization."""
    g, f = make_pseudo_involution({2: 0, 4: 0}, N=6)
    # f = z (since all even params = 0), and default c_1 = 1 should give g such that
    # g(z) g(-z) = 1 with g(0) = 1, g'(0) = 1.
    assert is_pseudo_involution(g, f, N=6)


def test_specifying_both_h_and_c_raises():
    import pytest
    with pytest.raises(ValueError, match="only one"):
        make_pseudo_involution(
            {}, N=4, odd_h_values=(1,), odd_c_values=(1,),
        )


def test_invalid_f_raises_in_c_mode():
    f = z + z**2  # not pseudo-involutory
    try:
        g_from_f_via_c(f, N=6)
    except RuntimeError:
        return
    raise AssertionError("expected RuntimeError for non-pseudo-involutory f")
