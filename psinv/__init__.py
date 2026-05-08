"""ML-driven discovery of Riordan pseudo-involutions."""

__version__ = "0.0.2"

from psinv.representation import f_from_phi, g_from_f, phi_from_even_params
from psinv.representation.g_recovery import g_from_f_via_c


def make_pseudo_involution(
    even_params,
    N,
    odd_h_values=None,
    odd_c_values=None,
):
    """
    End-to-end pipeline: from a choice of free parameters, construct a
    Riordan pseudo-involution (g, f) truncated at degree N.

    Two parameterisations of the multi-parameter g-family are supported.
    Specify exactly one of `odd_h_values` or `odd_c_values`; if both are
    None, defaults to ``odd_c_values = (1,)`` (the c-parameterisation
    is preferred for finding integer-coefficient sequences).

    Parameters
    ----------
    even_params : dict[int, value]
        Maps even integer k >= 2 to the coefficient b_k of Phi.
    N : int
        Truncation order.
    odd_h_values : sequence, optional
        Free values of h_1, h_3, h_5, ... where h = log g. Useful when
        you want to parameterise via the multiplicative structure.
    odd_c_values : sequence, optional
        Free values of c_1, c_3, c_5, ... where g = 1 + sum c_n z^n.
        Useful when you want integer g coefficients directly (Pascal,
        Schröder etc. live on integer-c grid points).

    Returns
    -------
    (g, f) : tuple of sympy expressions in z
    """
    if odd_h_values is not None and odd_c_values is not None:
        raise ValueError("specify only one of odd_h_values or odd_c_values")

    phi = phi_from_even_params(even_params, N=N)
    f = f_from_phi(phi)

    if odd_h_values is not None:
        g = g_from_f(f, N=N, odd_h_values=odd_h_values)
    else:
        g = g_from_f_via_c(f, N=N, odd_c_values=odd_c_values)
    return g, f


__all__ = [
    "__version__",
    "f_from_phi",
    "g_from_f",
    "g_from_f_via_c",
    "make_pseudo_involution",
    "phi_from_even_params",
]
