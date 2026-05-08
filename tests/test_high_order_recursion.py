"""
High-order cross-checks of the free-parameter recursion.

These are slower than the unit tests in test_free_params.py and serve as a
strong stress test of the claim that the corrected b_5 formula extends to
all higher odd-indexed coefficients consistently.
"""
import sympy as sp

from psinv.oracle.verify import is_compositional_involution
from psinv.representation.free_params import phi_from_even_params

z = sp.Symbol("z")


def test_recursion_is_involution_to_order_12():
    """For several choices of even parameters, the recursion's Phi must
    satisfy Phi(Phi(z)) = z to order 12."""
    cases = [
        {},
        {2: 1},
        {2: 1, 4: 1},          # Example 5.6 from the paper
        {2: 2, 4: 1, 6: -1},
        {2: sp.Rational(1, 2), 4: sp.Rational(1, 3)},
    ]
    for params in cases:
        phi = phi_from_even_params(params, N=12)
        assert is_compositional_involution(phi, N=12), (
            f"recursion failed to produce an involution for params = {params}"
        )


def test_b7_corrected_formula():
    """
    Newly derived b_7 formula (not in the paper):
        b_7 = -13 b_2^6 + 18 b_2^3 b_4 - 4 b_2 b_6 - 2 b_4^2.
    Pin it here so any regression in the recursion is loud.
    """
    a, b, c = sp.symbols("a b c")
    phi = phi_from_even_params({2: a, 4: b, 6: c}, N=8)
    b7 = sp.expand(phi).coeff(z, 7)
    expected = -13 * a**6 + 18 * a**3 * b - 4 * a * c - 2 * b**2
    assert sp.simplify(b7 - expected) == 0


def test_paper_example_5_6_phi_value_is_minus_one():
    """
    Paper Example 5.6 with b_2 = b_4 = 1 claims Phi(z) = -z + z^2 - z^3 + z^4 - 4z^5 + ...
    The recursion gives b_5 = -1, not -4. Document this here so any future
    regression is loud.
    """
    phi = phi_from_even_params({2: 1, 4: 1}, N=5)
    b5 = sp.expand(phi).coeff(z, 5)
    assert b5 == -1, f"expected b_5 = -1, got {b5}"

    # And the paper's claimed value really does fail to be an involution.
    paper_phi = -z + z**2 - z**3 + z**4 - 4 * z**5
    composed = sp.series(paper_phi.subs(z, paper_phi), z, 0, 6).removeO()
    residual = sp.expand(composed - z).coeff(z, 5)
    assert residual != 0, (
        f"paper's b_5 = -4 unexpectedly satisfies involution condition (residual = {residual})"
    )
