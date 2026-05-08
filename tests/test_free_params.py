"""Tests for the free-parameter recursion (Theorem 4.1).

Note on paper Equation (10):
The Davenport-Dixon-Doumbia (2026) paper, Equation (10) and Example 5.6,
state b_5 = -3 b_2 b_4 - b_2^4. Independent verification (this module
plus a direct hand derivation via the Faà di Bruno expansion of
P(-z + P(z)) - P(z) at degree 5) shows the correct value is

    b_5 = 2 b_2^4 - 3 b_2 b_4.

With b_2 = b_4 = 1, the paper's value b_5 = -4 leaves
[z^5] Phi(Phi(z)) = 6, while the correct b_5 = -1 yields Phi(Phi(z)) = z.
The tests below use the corrected formula.
"""
import sympy as sp

from psinv.oracle.verify import is_compositional_involution
from psinv.representation.free_params import phi_from_even_params

z = sp.Symbol("z")


def test_zero_params_is_trivial_involution():
    """All-zero free parameters give Phi(z) = -z."""
    phi = phi_from_even_params({}, N=10)
    assert sp.simplify(phi - (-z)) == 0


def test_b3_equals_minus_b2_squared():
    """The simplest determined coefficient: b_3 = -b_2^2 (matches paper)."""
    a = sp.Symbol("a")
    phi = phi_from_even_params({2: a}, N=4)
    b3 = sp.expand(phi).coeff(z, 3)
    assert sp.simplify(b3 - (-(a**2))) == 0


def test_linear_fractional_recovered():
    """
    Linear-fractional Phi = -z/(1 + a z) has all b_k = (-a)^(k-1) · sign,
    i.e. even b_2k = a^(2k-1) and odd b_2k+1 = -a^(2k).
    Setting the even parameters, the recursion must recover the odd ones.
    """
    a = sp.Symbol("a")
    even = {2: a, 4: a**3, 6: a**5, 8: a**7}
    phi = phi_from_even_params(even, N=8)
    expected = sp.series(-z / (1 + a * z), z, 0, 9).removeO()
    assert sp.simplify(sp.expand(phi - expected)) == 0


def test_recursion_yields_valid_involution():
    """For a generic choice of even parameters, the recursion must produce an involution."""
    phi = phi_from_even_params({2: 1, 4: 1}, N=10)
    assert is_compositional_involution(phi, N=10)


def test_b5_correct_formula():
    """
    Correct degree-5 formula: b_5 = 2 b_2^4 - 3 b_2 b_4.
    (Paper's stated formula -3 b_2 b_4 - b_2^4 is incorrect; see module docstring.)
    """
    a, b = sp.symbols("a b")
    phi = phi_from_even_params({2: a, 4: b}, N=6)
    b5 = sp.expand(phi).coeff(z, 5)
    expected = 2 * a**4 - 3 * a * b
    assert sp.simplify(b5 - expected) == 0
