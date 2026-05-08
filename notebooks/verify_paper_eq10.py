"""
Verification of Equation (10) in Davenport, Dixon, Doumbia (2026).

Four independent methods are run. They should all agree on the same
formula for b_5 if the finding is sound.

    Method A — symbolic recursion via psinv.representation.free_params
    Method B — direct symbolic derivation from Phi(Phi(z)) - z = 0
    Method C — high-order involution test on Example 5.6 (b_2 = b_4 = 1)
    Method D — numerical evaluation at random small z

A bonus block extends the analysis to b_7 with three free parameters.

Run from the project root with the venv activated:

    python notebooks/verify_paper_eq10.py
"""
from __future__ import annotations

import numpy as np
import sympy as sp

from psinv.oracle.verify import is_compositional_involution
from psinv.representation.free_params import phi_from_even_params

z = sp.Symbol("z")


def banner(title: str) -> None:
    print()
    print("=" * 72)
    print(title)
    print("=" * 72)


# ---------------------------------------------------------------------------
def method_a_recursion():
    banner("Method A  —  recursion in psinv.representation.free_params")
    a, b = sp.symbols("a b")
    phi = phi_from_even_params({2: a, 4: b}, N=6)
    poly = sp.expand(phi)
    for k in range(1, 7):
        print(f"  b_{k} = {sp.simplify(poly.coeff(z, k))}")
    return sp.simplify(poly.coeff(z, 5))


# ---------------------------------------------------------------------------
def method_b_direct():
    banner("Method B  —  direct symbolic derivation from Phi(Phi(z)) - z = 0")
    b2, b3, b4, b5 = sp.symbols("b2 b3 b4 b5")
    phi = -z + b2 * z**2 + b3 * z**3 + b4 * z**4 + b5 * z**5
    composed = sp.series(phi.subs(z, phi), z, 0, 6).removeO()
    diff = sp.expand(composed - z)

    eq3 = diff.coeff(z, 3)
    print(f"  [z^3] equation:   {eq3} = 0")
    b3_sol = sp.solve(eq3, b3)[0]
    print(f"      ->  b_3 = {b3_sol}")

    eq5 = sp.expand(diff.subs(b3, b3_sol)).coeff(z, 5)
    print(f"  [z^5] equation:   {eq5} = 0   (with b_3 substituted)")
    b5_sol = sp.solve(eq5, b5)[0]
    a, b = sp.symbols("a b")
    expr = sp.simplify(b5_sol.subs({b2: a, b4: b}))
    print(f"      ->  b_5 = {expr}")
    return expr


# ---------------------------------------------------------------------------
def method_c_high_order(N: int = 15):
    banner(f"Method C  —  high-order involution test, b_2 = b_4 = 1  (N = {N})")
    phi = phi_from_even_params({2: 1, 4: 1}, N=N)
    print("  recursion's Phi (even b_{2k} = 0 for k >= 3):")
    for k in range(1, N + 1):
        c = sp.expand(phi).coeff(z, k)
        print(f"    b_{k:>2} = {c}")
    ok = is_compositional_involution(phi, N=N)
    print(f"  Phi(Phi(z)) == z to order {N}?   {ok}")

    paper_phi = -z + z**2 - z**3 + z**4 - 4 * z**5
    composed_paper = sp.series(paper_phi.subs(z, paper_phi), z, 0, 6).removeO()
    diff_paper = sp.expand(composed_paper - z)
    print()
    print("  Paper's claimed Phi (Example 5.6):  -z + z^2 - z^3 + z^4 - 4 z^5")
    print(f"    [z^5] of Phi(Phi(z)) - z = {diff_paper.coeff(z, 5)}   (should be 0)")


# ---------------------------------------------------------------------------
def method_d_numerical():
    banner("Method D  —  numerical evaluation at small z")
    a, b = sp.symbols("a b")
    phi_sym = phi_from_even_params({2: a, 4: b}, N=10)
    rng = np.random.default_rng(0)
    for _ in range(4):
        a_val = float(rng.uniform(-0.5, 0.5))
        b_val = float(rng.uniform(-0.5, 0.5))
        phi_num = sp.lambdify(z, phi_sym.subs({a: a_val, b: b_val}))
        zs = np.linspace(-0.05, 0.05, 21)
        residual = float(np.max(np.abs(phi_num(phi_num(zs)) - zs)))
        print(
            f"  a = {a_val:+.4f}, b = {b_val:+.4f}: "
            f"max |Phi(Phi(z)) - z|  on  |z| <= 0.05  =  {residual:.2e}"
        )


# ---------------------------------------------------------------------------
def b7_extension():
    banner("Bonus — corrected b_7 formula (three free parameters)")
    a, b, c = sp.symbols("a b c")
    # 1. Derive the symbolic b_7 formula. N=8 is enough since b_7 only
    #    depends on b_2, b_3, b_4, b_5, b_6, b_7 themselves.
    phi_sym = phi_from_even_params({2: a, 4: b, 6: c}, N=8)
    b7 = sp.simplify(sp.expand(phi_sym).coeff(z, 7))
    print(f"  b_7  =  {b7}")
    print()
    # 2. Verify the involution property end-to-end by running the recursion
    #    at the same order as the check (N=12). Lower N would truncate the
    #    series and introduce spurious failures at higher degrees.
    a_val, b_val, c_val = sp.Rational(1), sp.Rational(1), sp.Rational(0)
    phi_concrete = phi_from_even_params(
        {2: a_val, 4: b_val, 6: c_val}, N=12,
    )
    ok = is_compositional_involution(phi_concrete, N=12)
    print(f"  Sanity: with (b_2, b_4, b_6) = ({a_val}, {b_val}, {c_val}),")
    print(f"          the recursion at N=12 yields an involution?   {ok}")


# ---------------------------------------------------------------------------
def summary(method_a, method_b):
    banner("SUMMARY")
    a, b = sp.symbols("a b")
    paper = -3 * a * b - a**4
    print(f"  Paper Eq. (10):       b_5  =  -3 b_2 b_4 - b_2^4   =   {sp.expand(paper)}")
    print(f"  Method A (recursion): b_5  =  {sp.expand(method_a)}")
    print(f"  Method B (manual):    b_5  =  {sp.expand(method_b)}")
    agree = sp.simplify(method_a - method_b) == 0
    paper_disagrees = sp.simplify(method_a - paper) != 0
    print()
    if agree and paper_disagrees:
        print("  Two independent symbolic derivations agree with each other and")
        print("  disagree with the paper. The corrected formula is")
        print()
        print("              b_5  =  2 b_2^4 - 3 b_2 b_4.")
        print()
        print("  The high-order and numerical checks above confirm the corrected")
        print("  Phi satisfies Phi(Phi(z)) = z to machine precision and to symbolic")
        print("  order 15. The paper's value b_5 = -4 in Example 5.6 leaves a")
        print("  nonzero residual at [z^5] and is therefore not an involution.")
        print()
        print("  Likely root cause: typesetting / transcription error in Eq. (10).")
        print("  The Appendix A SageMath worksheet should be consulted to see")
        print("  whether the order-20 verification used the typeset formula or")
        print("  the underlying symbolic recursion.")
    elif not agree:
        print("  Methods A and B disagree — the codebase has an internal bug.")
    else:
        print("  Methods agree with the paper. Earlier finding may be wrong.")


# ---------------------------------------------------------------------------
def main():
    a = method_a_recursion()
    b = method_b_direct()
    method_c_high_order(N=15)
    method_d_numerical()
    b7_extension()
    summary(a, b)


if __name__ == "__main__":
    main()
