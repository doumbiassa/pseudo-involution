"""
Verification of the multi-parameter g family — re Proposition 4.3 of
Davenport, Dixon, Doumbia (2026).

The paper's Proposition 4.3 asserts that the [z^n] coefficient of
    g(z) * g(-f(z)) - 1 = 0
gives a linear equation for c_n with leading coefficient 2, hence
that c_n is uniquely determined for every n. Direct symbolic
computation shows the coefficient on c_n at degree n is

        1 + (-f'(0))^n  =  1 + (-1)^n  =  { 2  for even n,
                                          { 0  for odd n.

So c_n is determined uniquely only for even n. At odd n the [z^n]
equation is independent of c_n; it becomes a consistency constraint
on c_1, ..., c_{n-1} that is automatically satisfied for any
pseudo-involutory f.

Consequence: pseudo-involutions sharing a fixed f form an
INFINITE-DIMENSIONAL family, with one free parameter at each odd n.
Proposition 5.2 of the paper, ((1 - a z)^r, z / (1 - a z)), is a
one-parameter slice of this larger family.

Four independent methods are run below.

    Method A — symbolic proof: extract the coefficient on c_n directly.
    Method B — exhibit two distinct pseudo-involutions sharing Pascal's f.
    Method C — five distinct pseudo-involutions, all with the same f.
    Method D — verify consistency at odd n is automatic for several f.

Run from the project root with the venv activated:

    python notebooks/verify_prop_4_3.py
"""
from __future__ import annotations

import sympy as sp

from psinv.oracle.verify import is_pseudo_involution
from psinv.representation.g_recovery import g_from_f

z = sp.Symbol("z")


def banner(title: str) -> None:
    print()
    print("=" * 72)
    print(title)
    print("=" * 72)


# ---------------------------------------------------------------------------
def method_a_symbolic_coefficient():
    banner("Method A  —  symbolic proof: coefficient of c_n is 1 + (-1)^n")
    print("  By the chain rule on truncated power series:")
    print("    [z^n] g(z) g(-f(z))  =  sum_{i+j=n} c_i [z^j] g(-f)")
    print("    [z^j] g(-f)          =  sum_k c_k [z^j] (-f)^k")
    print()
    print("  c_n appears only via:")
    print("    (i = n, j = 0):  c_n * 1 * 1                = c_n")
    print("    (i = 0, j = n, k = n):  1 * c_n * (-f'(0))^n = c_n * (-1)^n")
    print()
    print("  Hence: total coefficient on c_n at [z^n] is  1 + (-1)^n.")
    print()

    a2, a3, a4 = sp.symbols("a2 a3 a4")
    c1, c2, c3, c4 = sp.symbols("c1 c2 c3 c4")
    f = z + a2 * z**2 + a3 * z**3 + a4 * z**4
    g = 1 + c1 * z + c2 * z**2 + c3 * z**3 + c4 * z**4
    diff = sp.expand(sp.series(g * g.subs(z, -f), z, 0, 5).removeO() - 1)

    print("  Symbolic check, general f and g truncated to degree 4:")
    for n in range(1, 5):
        coeff = diff.coeff(z, n)
        cn = sp.Symbol(f"c{n}")
        cn_coeff = coeff.coeff(cn)
        expected = 2 if n % 2 == 0 else 0
        print(f"    [z^{n}]:  coefficient on c_{n} is {cn_coeff}   (expected {expected})")


# ---------------------------------------------------------------------------
def method_b_two_pascals():
    banner("Method B  —  Two distinct pseudo-involutions sharing Pascal's f")
    f = z / (1 - z)

    # The classical Pascal triangle has h_n = 1/n (since h = -log(1-z)).
    odd_pascal = (
        sp.Integer(1),
        sp.Rational(1, 3),
        sp.Rational(1, 5),
        sp.Rational(1, 7),
    )
    g_pascal = g_from_f(f, N=8, odd_h_values=odd_pascal)

    # An alternative member with h_3 zeroed out.
    g_alt = g_from_f(f, N=8, odd_h_values=(1, 0, 0, 0))

    print(f"  f = z / (1 - z)")
    print(f"  g_Pascal (odd_h = 1, 1/3, 1/5, 1/7): {sp.expand(g_pascal)}")
    print(f"  g_alt    (odd_h = 1,   0,   0,   0): {sp.expand(g_alt)}")
    print()
    distinct = sp.simplify(g_pascal - g_alt) != 0
    both_ok = (
        is_pseudo_involution(g_pascal, f, N=8)
        and is_pseudo_involution(g_alt, f, N=8)
    )
    print(f"  Distinct?                     {distinct}")
    print(f"  Both pass the oracle at N=8?  {both_ok}")


# ---------------------------------------------------------------------------
def method_c_multidim_family():
    banner("Method C  —  Multi-parameter family beyond Prop 5.2")
    print("  Prop 5.2 gives a one-parameter family ((1 - a z)^r, z/(1 - a z))")
    print("  for fixed a. Below, with a = 1, we exhibit five pseudo-involutions")
    print("  sharing the same f = z/(1-z), each obtained by an independent")
    print("  choice of (h_1, h_3, h_5). Three are NOT in the (1 - z)^r family.")
    print()
    f = z / (1 - z)
    cases = [
        (1, sp.Rational(1, 3), sp.Rational(1, 5)),  # Pascal: r = -1
        (-1, sp.Rational(-1, 3), sp.Rational(-1, 5)),  # r = 1: g = 1 - z
        (1, 0, 0),                                   # NOT in (1-z)^r family
        (1, 1, 0),                                   # NOT in (1-z)^r family
        (2, -1, 0),                                  # NOT in (1-z)^r family
    ]
    print(f"  {'(h_1, h_3, h_5)':<36}{'oracle?':<10}{'first 6 coeffs of g':<40}")
    print(f"  {'-'*35:<36}{'-'*8:<10}{'-'*38:<40}")
    for h_odd in cases:
        g = g_from_f(f, N=6, odd_h_values=h_odd)
        ok = is_pseudo_involution(g, f, N=6)
        first6 = [sp.expand(g).coeff(z, k) for k in range(6)]
        print(f"  {str(tuple(h_odd)):<36}{str(ok):<10}{str(first6):<40}")


# ---------------------------------------------------------------------------
def method_d_consistency():
    banner("Method D  —  Consistency at odd n is automatic for known f")
    print("  At odd n the [z^n] equation involves only h_1, ..., h_{n-1}.")
    print("  For any pseudo-involutory f, that constraint must hold")
    print("  automatically. We check several known f at N = 9.")
    print()
    examples = {
        "Pascal               z/(1-z)": z / (1 - z),
        "Central binomial     z/(1-4z)": z / (1 - 4 * z),
        "Big Schroder         z * r^2 ": (
            z * ((1 - z - sp.sqrt(1 - 6 * z + z**2)) / (2 * z)) ** 2
        ),
        "Catalan companion    z * C^3 ": (
            z * ((1 - sp.sqrt(1 - 4 * z)) / (2 * z)) ** 3
        ),
    }
    for name, f in examples.items():
        try:
            _ = g_from_f(f, N=9, verify_consistency=True)
            status = "✓  no consistency violation up to n = 9"
        except RuntimeError as e:
            status = f"✗  FAILED — {e}"
        print(f"  {name:34}{status}")


# ---------------------------------------------------------------------------
def main():
    method_a_symbolic_coefficient()
    method_b_two_pascals()
    method_c_multidim_family()
    method_d_consistency()
    banner("CONCLUSION")
    print("  Proposition 4.3's claim of unique determination of c_n at")
    print("  order n is correct only for even n. For odd n the [z^n]")
    print("  equation is independent of c_n; it serves as a consistency")
    print("  constraint on h_1, ..., h_{n-1} that is automatically")
    print("  satisfied for any pseudo-involutory f.")
    print()
    print("  Pseudo-involutions sharing a fixed f therefore form an")
    print("  infinite-dimensional family, with one free parameter at")
    print("  each odd n. Prop 5.2's one-parameter ((1 - a z)^r) family")
    print("  is one slice of that larger family.")
    print()
    print("  Practical implication for the ML search (Phase 1+):")
    print("  the search must sweep both the even-Phi parameters AND")
    print("  the odd h_n values, since each (f, odd_h) pair is a")
    print("  distinct pseudo-involution.")


if __name__ == "__main__":
    main()
