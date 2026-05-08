"""Tests for the symbolic pseudo-involution oracle."""
import sympy as sp

from psinv.oracle.verify import is_pseudo_involution

z = sp.Symbol("z")


def _C():
    """Catalan generating function."""
    return (1 - sp.sqrt(1 - 4 * z)) / (2 * z)


def test_identity_passes():
    assert is_pseudo_involution(sp.S.One, z, N=10)


def test_pascal_passes():
    g = 1 / (1 - z)
    f = z / (1 - z)
    assert is_pseudo_involution(g, f, N=15)


def test_catalan_companion_passes():
    g = _C()
    f = z * _C() ** 3
    assert is_pseudo_involution(g, f, N=10)


def test_big_schroder_passes():
    r = (1 - z - sp.sqrt(1 - 6 * z + z**2)) / (2 * z)
    g = r
    f = z * r**2
    assert is_pseudo_involution(g, f, N=10)


def test_central_binomial_passes():
    B = 1 / sp.sqrt(1 - 4 * z)
    g = B
    f = z / (1 - 4 * z)
    assert is_pseudo_involution(g, f, N=10)


def test_wrong_companion_fails():
    g = 1 / (1 - z)
    f = z / (1 - 2 * z)  # not the Pascal companion
    assert not is_pseudo_involution(g, f, N=10)


def test_details_dict():
    g = 1 / (1 - z)
    f = z / (1 - z)
    details = is_pseudo_involution(g, f, N=10, return_details=True)
    assert isinstance(details, dict)
    assert details["is_pseudo_involution"]
    assert details["phi_is_involution"]
    assert details["g_equation_holds"]
