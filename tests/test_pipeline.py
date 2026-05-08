"""End-to-end pipeline tests: even_params -> Phi -> f -> g -> oracle."""
import sympy as sp

from psinv import make_pseudo_involution
from psinv.oracle.verify import is_pseudo_involution

z = sp.Symbol("z")


def test_pipeline_zero_params_yields_identity():
    """No free parameters -> Phi = -z, f = z, g = 1."""
    g, f = make_pseudo_involution({}, N=6, odd_h_values=(0,))
    assert sp.expand(g - 1) == 0
    assert sp.expand(f - z) == 0


def test_pipeline_b2_only_yields_valid_pseudo_involution():
    """b_2 = 1 alone, default odd_h, gives a valid (but not Pascal) pseudo-involution."""
    g, f = make_pseudo_involution({2: 1}, N=8)
    assert is_pseudo_involution(g, f, N=8)


def test_pipeline_b2_b4_yields_valid_pseudo_involution():
    """The paper's Example 5.6 input."""
    g, f = make_pseudo_involution({2: 1, 4: 1}, N=8)
    assert is_pseudo_involution(g, f, N=8)


def test_pipeline_negative_params_yields_valid_pseudo_involution():
    g, f = make_pseudo_involution({2: -1, 4: 2}, N=6)
    assert is_pseudo_involution(g, f, N=6)


def test_pipeline_larger_input_yields_valid_pseudo_involution():
    g, f = make_pseudo_involution({2: 1, 4: 0, 6: -1}, N=10)
    assert is_pseudo_involution(g, f, N=10)
