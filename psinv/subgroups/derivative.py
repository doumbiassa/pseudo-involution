"""
Derivative subgroup analysis for Riordan pseudo-involutions.

The **derived (commutator) subgroup** of a group G is
    G' = [G, G] = <{[a, b] = a^{-1} b^{-1} a b : a, b in G}>

For the pseudo-involution subgroup P of the Riordan group, this module
provides:

    1. riordan_inverse(g, f, N)   -- exact compositional inverse in R
    2. riordan_product(...)       -- group multiplication (also in exp_031)
    3. riordan_commutator(...)    -- [a, b] = a^{-1} b^{-1} a b
    4. derivative_array(g, f, N) -- the "formal derivative" Riordan array
                                     (g * f'/z, f), used in Barry's work
    5. is_in_appell(f, N)        -- True iff f(z) = z (Appell subgroup)
    6. derived_subgroup_sample(elements, N, depth) -- BFS over commutators

All arithmetic is exact using fractions.Fraction (no sympy).

Mathematical background
-----------------------
Riordan group multiplication:
    (g1, f1) * (g2, f2) = (g1(z) * g2(f1(z)),  f2(f1(z)))

Riordan group inverse (Shapiro 1991):
    (g, f)^{-1} = (1 / g(f_bar(z)),  f_bar(z))
where f_bar is the compositional inverse of f  (f(f_bar(z)) = z).

Commutator:
    [(g1, f1), (g2, f2)] = (g1, f1)^{-1} * (g2, f2)^{-1}
                          * (g1, f1) * (g2, f2)

Formal derivative array (Barry 2015):
    D(g, f) = (g(z) * f'(z) / f'(0),  f(z))
This is a group homomorphism on the Lagrange subgroup {f(z)} but NOT
on the full Riordan group. We observe whether D maps pseudo-involutions
to pseudo-involutions.

Observation targets for the derivative subgroup study
------------------------------------------------------
* Is P' = [P, P] trivial, finite, or infinite?
* Do commutators of Appell pseudo-involutions stay in Appell?
* Does the formal-derivative map D preserve the pseudo-involution
  property?
* What is the abelianisation P / P'?  (P is abelian iff P' = {id})
"""
from __future__ import annotations

from fractions import Fraction
from typing import Sequence

Coeffs = list[Fraction]

# ---------------------------------------------------------------------------
# Truncated polynomial arithmetic (self-contained, no psinv imports needed)
# ---------------------------------------------------------------------------

def _zero(N: int) -> Coeffs:
    return [Fraction(0)] * (N + 1)


def _poly_mul(a: Coeffs, b: Coeffs, N: int) -> Coeffs:
    out = _zero(N)
    for i, ai in enumerate(a):
        if ai == 0 or i > N:
            continue
        for j in range(min(len(b), N + 1 - i)):
            bj = b[j]
            if bj:
                out[i + j] += ai * bj
    return out


def _poly_compose(p: Coeffs, q: Coeffs, N: int) -> Coeffs:
    """p(q(z)) mod z^{N+1}.  Requires q[0] == 0."""
    result = _zero(N)
    deg = len(p) - 1
    while deg >= 0 and p[deg] == 0:
        deg -= 1
    if deg < 0:
        return result
    cur = _zero(N)
    cur[0] = p[deg]
    for k in range(deg - 1, -1, -1):
        cur = _poly_mul(cur, q, N)
        if k < len(p):
            cur[0] += p[k]
    return cur


def _poly_inv_series(a: Coeffs, N: int) -> Coeffs:
    """1/a(z) mod z^{N+1}, requires a[0] != 0."""
    if a[0] == 0:
        raise ValueError("Series not invertible: a[0] == 0")
    inv = _zero(N)
    inv[0] = Fraction(1) / a[0]
    for n in range(1, N + 1):
        s = Fraction(0)
        for k in range(1, n + 1):
            if k < len(a) and a[k] != 0:
                s += a[k] * inv[n - k]
        inv[n] = -s / a[0]
    return inv


def _compose_inv(f: Coeffs, N: int) -> Coeffs:
    """
    Compositional inverse f_bar such that f(f_bar(z)) = z mod z^{N+1}.
    Requires f[0] == 0 and f[1] != 0.
    """
    if f[0] != 0:
        raise ValueError("f[0] must be 0 for compositional inverse")
    if f[1] == 0:
        raise ValueError("f[1] must be nonzero for compositional inverse")
    # Newton iteration in the ring of truncated power series:
    # Given current approximation h, update h <- h - (f(h) - z) / f'(h)|_{z^0}
    # We use the direct coefficient-by-coefficient approach (Lagrange inversion).
    f_bar = _zero(N)
    f_bar[1] = Fraction(1) / f[1]
    for n in range(2, N + 1):
        # [z^n] f(f_bar(z)) must equal [z^n] z = 0 (for n >= 2).
        # f_bar[n] is the only unknown; extract linear coefficient.
        f_bar[n] = Fraction(0)
        comp_0 = _poly_compose(f, f_bar, n)[n]
        f_bar[n] = Fraction(1)
        comp_1 = _poly_compose(f, f_bar, n)[n]
        beta = comp_1 - comp_0
        alpha = comp_0
        if beta == 0:
            raise RuntimeError(f"_compose_inv: degenerate at n={n}")
        f_bar[n] = -alpha / beta
    return f_bar


def _poly_deriv(p: Coeffs) -> Coeffs:
    """Formal derivative d/dz, dropping the leading constant."""
    if len(p) <= 1:
        return [Fraction(0)]
    return [Fraction(k) * p[k] for k in range(1, len(p))]


# ---------------------------------------------------------------------------
# Core Riordan group operations
# ---------------------------------------------------------------------------

def riordan_product(
    g1: Coeffs, f1: Coeffs,
    g2: Coeffs, f2: Coeffs,
    N: int,
) -> tuple[Coeffs, Coeffs]:
    """(g1, f1) * (g2, f2) in the Riordan group, truncated to degree N."""
    g2_at_f1 = _poly_compose(g2, f1, N)
    f2_at_f1 = _poly_compose(f2, f1, N)
    new_g = _poly_mul(g1, g2_at_f1, N)
    return new_g, f2_at_f1


def riordan_inverse(g: Coeffs, f: Coeffs, N: int) -> tuple[Coeffs, Coeffs]:
    """
    (g, f)^{-1} = (1 / g(f_bar(z)),  f_bar(z))
    where f_bar is the compositional inverse of f.
    """
    f_bar = _compose_inv(f, N)
    g_at_fbar = _poly_compose(g, f_bar, N)
    inv_g = _poly_inv_series(g_at_fbar, N)
    return inv_g, f_bar


def riordan_commutator(
    g1: Coeffs, f1: Coeffs,
    g2: Coeffs, f2: Coeffs,
    N: int,
) -> tuple[Coeffs, Coeffs]:
    """
    [a, b] = a^{-1} b^{-1} a b  in the Riordan group.
    """
    ig1, if1 = riordan_inverse(g1, f1, N)
    ig2, if2 = riordan_inverse(g2, f2, N)
    # a^{-1} b^{-1}
    step1_g, step1_f = riordan_product(ig1, if1, ig2, if2, N)
    # * a
    step2_g, step2_f = riordan_product(step1_g, step1_f, g1, f1, N)
    # * b
    comm_g, comm_f = riordan_product(step2_g, step2_f, g2, f2, N)
    return comm_g, comm_f


# ---------------------------------------------------------------------------
# Formal derivative array  D(g, f) = (g * f' / f'(0),  f)
# ---------------------------------------------------------------------------

def derivative_array(g: Coeffs, f: Coeffs, N: int) -> tuple[Coeffs, Coeffs]:
    """
    The "Barry derivative" Riordan array D(g, f) = (g(z) * f'(z) / f'(0), f(z)).

    This lifts the ordinary formal derivative into the Riordan group:
    the f component is unchanged, and g is multiplied by the normalised
    derivative of f.  When f(z) = z (Appell subgroup) this simplifies to
    D(g, z) = (g(z), z), i.e., the identity on the Appell subgroup.

    For non-Appell elements the map is non-trivial and does NOT generally
    preserve the pseudo-involution property.
    """
    fp = _poly_deriv(f)                    # f'(z), degree N-1
    fp_padded = list(fp) + [Fraction(0)] * max(0, N + 1 - len(fp))
    f0_prime = fp_padded[0]                # f'(0)
    if f0_prime == 0:
        raise ValueError("f'(0) == 0; derivative array not defined.")
    normalised_fp = [c / f0_prime for c in fp_padded[:N + 1]]
    new_g = _poly_mul(g, normalised_fp, N)
    return new_g, list(f[:N + 1]) + [Fraction(0)] * max(0, N + 1 - len(f))


# ---------------------------------------------------------------------------
# Pseudo-involution oracle (fast, no sympy)
# ---------------------------------------------------------------------------

def _check_involution(phi: Coeffs, N: int) -> bool:
    """True iff phi(phi(z)) == z mod z^{N+1}."""
    comp = _poly_compose(phi, phi, N)
    target = _zero(N)
    target[1] = Fraction(1)
    return all(comp[k] == target[k] for k in range(N + 1))


def _check_g_relation(g: Coeffs, f: Coeffs, N: int) -> bool:
    """True iff g(z) * g(-f(z)) == 1 mod z^{N+1}."""
    neg_f = [-c for c in f[:N + 1]]
    g_at_neg_f = _poly_compose(g, neg_f, N)
    product = _poly_mul(g, g_at_neg_f, N)
    if product[0] != Fraction(1):
        return False
    return all(product[k] == 0 for k in range(1, N + 1))


def is_pseudo_involution_fast(g: Coeffs, f: Coeffs, N: int) -> bool:
    """
    Fast (no sympy) pseudo-involution check to degree N.
    Phi(z) = f(-z); we check Phi(Phi(z)) = z and g(z)*g(-f(z)) = 1.
    """
    phi = [(-c if k % 2 == 1 else c) for k, c in enumerate(f[:N + 1])]
    return _check_involution(phi, N) and _check_g_relation(g, f, N)


# ---------------------------------------------------------------------------
# Appell-subgroup membership test
# ---------------------------------------------------------------------------

def is_in_appell(f: Coeffs, N: int) -> bool:
    """True iff f(z) = z (all higher-degree coefficients are zero)."""
    if len(f) < 2 or f[1] != Fraction(1):
        return False
    return all(f[k] == Fraction(0) for k in range(2, min(len(f), N + 1)))


# ---------------------------------------------------------------------------
# Coefficient tuple hashing
# ---------------------------------------------------------------------------

def _coeffs_to_key(g: Coeffs, f: Coeffs, N: int) -> tuple:
    """Hashable representation of a Riordan element up to degree N."""
    gk = tuple(int(c.numerator) * 10**9 + int(c.denominator)
               for c in g[:N + 1])
    fk = tuple(int(c.numerator) * 10**9 + int(c.denominator)
               for c in f[:N + 1])
    return (gk, fk)


def _coeffs_to_floats(c: Coeffs, N: int) -> list[float]:
    return [float(c[k]) if k < len(c) else 0.0 for k in range(N + 1)]


# ---------------------------------------------------------------------------
# Derived subgroup BFS sampler
# ---------------------------------------------------------------------------

def derived_subgroup_sample(
    elements: list[tuple[Coeffs, Coeffs]],
    N: int,
    depth: int = 2,
    max_size: int = 500,
) -> dict:
    """
    Approximate the derived subgroup [G, G] by BFS over commutators.

    Starting from `elements` (the seed pseudo-involutions), compute all
    pairwise commutators, add new elements to the pool, and repeat for
    `depth` rounds.

    Returns
    -------
    dict with keys:
        "identity"          : bool -- True iff every commutator is identity
        "elements"          : list of (g_coeffs, f_coeffs) as float lists
        "is_pseudo_inv"     : list of bool for each element
        "in_appell"         : list of bool for each element
        "rounds"            : list of round statistics
        "commutator_count"  : total commutators evaluated
    """
    identity_g = _zero(N)
    identity_g[0] = Fraction(1)
    identity_f = _zero(N)
    identity_f[1] = Fraction(1)
    id_key = _coeffs_to_key(identity_g, identity_f, N)

    pool: list[tuple[Coeffs, Coeffs]] = list(elements)
    seen: set[tuple] = {_coeffs_to_key(g, f, N) for g, f in pool}
    seen.add(id_key)

    rounds_log = []
    total_comms = 0

    for round_idx in range(1, depth + 1):
        new_elements = []
        n = len(pool)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                g1, f1 = pool[i]
                g2, f2 = pool[j]
                try:
                    cg, cf = riordan_commutator(g1, f1, g2, f2, N)
                except Exception:
                    continue
                total_comms += 1
                key = _coeffs_to_key(cg, cf, N)
                if key not in seen:
                    seen.add(key)
                    new_elements.append((cg, cf))
                    if len(pool) + len(new_elements) >= max_size:
                        break
            else:
                continue
            break

        pool.extend(new_elements)
        rounds_log.append({
            "round": round_idx,
            "new_commutators": len(new_elements),
            "pool_size": len(pool),
        })
        if not new_elements:
            break

    # Annotate each element
    is_pi = [is_pseudo_involution_fast(g, f, N) for g, f in pool]
    in_app = [is_in_appell(f, N) for g, f in pool]

    # The derived subgroup is trivial iff every commutator is identity
    all_identity = all(
        _coeffs_to_key(g, f, N) == id_key for g, f in pool
    )

    return {
        "identity": all_identity,
        "elements": [
            {
                "g": _coeffs_to_floats(g, N),
                "f": _coeffs_to_floats(f, N),
            }
            for g, f in pool
        ],
        "is_pseudo_inv": is_pi,
        "in_appell": in_app,
        "rounds": rounds_log,
        "commutator_count": total_comms,
    }
