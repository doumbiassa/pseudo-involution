"""Cross-check the fast integer recursion against the sympy reference."""
from fractions import Fraction

import pytest
import sympy as sp

from psinv.representation.fast_recursion import (
    fast_f_from_phi,
    fast_g_from_f_via_c,
    fast_phi_from_even_params,
)
from psinv.representation.free_params import f_from_phi, phi_from_even_params
from psinv.representation.g_recovery import g_from_f_via_c

z = sp.Symbol("z")


def _sympy_to_fraction_list(expr, N):
    out = []
    for k in range(N + 1):
        c = sp.simplify(expr.coeff(z, k))
        out.append(Fraction(int(c.p), int(c.q)) if c.is_Rational else Fraction(0))
    return out


@pytest.mark.parametrize(
    "even_params, odd_c, N",
    [
        ({2: 0, 4: 0}, (1, 0, 0), 12),       # Pascal-ish setup
        ({2: 0, 4: 0}, (2, 0, 0), 12),       # f=z, c_1=2 family member
        ({2: 0, 4: 0}, (2, 2, 0), 12),       # S={1, 3} family member
        ({2: 0, 4: 0}, (2, 2, 2), 14),       # S={1, 3, 5}
        ({2: -1, 4: 0}, (1, 1, -1), 10),     # b_2 != 0 case
        ({2: 1, 4: 0}, (2, 0, 0), 10),       # another b_2 != 0
        ({2: 0, 4: -1}, (0, 2, 2), 12),      # b_4 != 0, c binary
    ],
)
def test_fast_matches_sympy(even_params, odd_c, N):
    phi_ref = phi_from_even_params(even_params, N)
    f_ref = f_from_phi(phi_ref)
    g_ref = g_from_f_via_c(f_ref, N, odd_c_values=odd_c,
                          verify_consistency=False)

    phi_fast = fast_phi_from_even_params(even_params, N)
    f_fast = fast_f_from_phi(phi_fast)
    g_fast = fast_g_from_f_via_c(f_fast, N, odd_c_values=odd_c)

    ref = _sympy_to_fraction_list(g_ref, N)
    assert ref == g_fast


def test_fast_scales_to_n100():
    """Empirical check that N=100 finishes in seconds for an easy case."""
    import time
    t0 = time.time()
    phi = fast_phi_from_even_params({2: 0, 4: 0}, 100)
    f = fast_f_from_phi(phi)
    g = fast_g_from_f_via_c(f, 100, odd_c_values=(2, 2, 2))
    elapsed = time.time() - t0
    assert len(g) == 101
    assert g[0] == 1
    # On any modern machine this should be under 10 s; we give plenty of slack.
    assert elapsed < 60.0
