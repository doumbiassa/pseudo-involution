"""Tests for the g-recovery from f via g(z) * g(-f(z)) = 1."""
import sympy as sp

from psinv.oracle.verify import is_pseudo_involution
from psinv.representation.g_recovery import g_from_f

z = sp.Symbol("z")


# --- consistency tests: whatever the choice of odd_h, the recovered g
# must produce a pseudo-involution with the given f. -----------------------


def test_trivial_f_recovers_g_equals_one():
    """For f = z, the only solution with default odd_h is g = 1."""
    g = g_from_f(z, N=6, odd_h_values=(0,))
    assert sp.expand(g - 1) == 0


def test_pascal_recovered_with_harmonic_odd_h():
    """
    For Pascal f = z/(1-z), choosing odd_h = (1, 1/3, 1/5, ...) makes
    log g = sum z^n/n = -log(1-z), hence g = 1/(1-z).
    """
    f = z / (1 - z)
    N = 8
    odd_h = tuple(sp.Rational(1, 2 * k + 1) for k in range(N // 2 + 1))
    g = g_from_f(f, N=N, odd_h_values=odd_h)
    expected = sp.expand(sp.series(1 / (1 - z), z, 0, N + 1).removeO())
    assert sp.simplify(sp.expand(g - expected)) == 0


def test_pascal_default_odd_h_still_yields_pseudo_involution():
    """With default odd_h = (1, 0, 0, ...) we recover a different but still valid g."""
    f = z / (1 - z)
    g = g_from_f(f, N=8)
    assert is_pseudo_involution(g, f, N=8)


def test_central_binomial_default_odd_h_still_yields_pseudo_involution():
    f = z / (1 - 4 * z)
    g = g_from_f(f, N=6)
    assert is_pseudo_involution(g, f, N=6)


def test_big_schroder_default_odd_h_still_yields_pseudo_involution():
    r = (1 - z - sp.sqrt(1 - 6 * z + z**2)) / (2 * z)
    f = z * r**2
    g = g_from_f(f, N=6)
    assert is_pseudo_involution(g, f, N=6)


def test_catalan_companion_default_odd_h_still_yields_pseudo_involution():
    C = (1 - sp.sqrt(1 - 4 * z)) / (2 * z)
    f = z * C**3
    g = g_from_f(f, N=6)
    assert is_pseudo_involution(g, f, N=6)


def test_invalid_f_raises():
    """If f is not pseudo-involutory, an odd-n consistency constraint
    should fail and we raise RuntimeError instead of silently returning.

    f = z + z^2 is a real counterexample: its compositional inverse is
    z - z^2 + 2z^3 - 5z^4 + ... (Catalan-like), but -f(-z) = z - z^2,
    so f-bar != -f(-z) and f is not pseudo-involutory.
    """
    f = z + z**2
    try:
        g_from_f(f, N=6)
    except RuntimeError:
        return
    raise AssertionError("expected RuntimeError for non-pseudo-involutory f")
