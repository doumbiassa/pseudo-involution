"""
B-sequence ↔ pseudo-involution: forward and reverse directions.

Background. A Riordan pseudo-involution has a pseudo-involutory
companion f(z), with Phi(z) = f(-z) satisfying Phi(Phi(z)) = z.
Writing Phi(z) = -z + b_2 z^2 + b_3 z^3 + ... the coefficients
(b_2, b_3, b_4, ...) are the "b-sequence" of the pseudo-involution.

Theorem 4.1 of Davenport-Dixon-Doumbia (2026) gives the forward
direction: every pseudo-involution determines a b-sequence in which
the even-indexed values (b_2, b_4, b_6, ...) are free parameters and
the odd-indexed values (b_3, b_5, b_7, ...) are uniquely forced by
the recursion [z^n] Phi(Phi(z)) = 0.

This module implements the **converse**: given a candidate b-sequence
[b_2, b_3, b_4, ...] supplied by the user, do its values agree with
the Theorem-4.1 recursion (so it actually comes from a
pseudo-involution)? If yes, we return the implied (g, f) — using the
canonical c-parameterisation (1, 0, 0, ...) for g. If no, we report
the first odd index where the input disagrees with the recursion's
forced value.

This complements the existing forward pipeline: it lets a user paste
any integer sequence and get an immediate "yes/no, and here's why"
verdict.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Sequence

from psinv.representation.fast_recursion import (
    fast_f_from_phi,
    fast_g_from_f_via_c,
    fast_phi_from_even_params,
)


def check_b_sequence(
    b_sequence: Sequence[int],
    canonical_g: bool = True,
) -> dict:
    """
    Given a candidate b-sequence [b_2, b_3, ..., b_M], test whether
    it agrees with the pseudo-involution recursion (Theorem 4.1).

    Parameters
    ----------
    b_sequence : iterable of int
        Coefficients b_2, b_3, b_4, ... — at least four entries
        (so we have at least b_2, b_3, b_4, b_5 to check b_5 against
        b_2 and b_4).
    canonical_g : bool
        If True and the b-sequence is valid, also construct the
        canonical g via the c-parameterisation c = (1, 0, 0, ...).

    Returns
    -------
    dict with keys
        is_pseudo_involutory : bool
        N                    : effective truncation order
        input_b              : list of input b values, indexed by k
                               (so input_b[2] = b_2, etc.; index 0 and 1
                               are None / -1).
        forced_odd_b         : the recursion's forced values for odd
                               indices b_3, b_5, b_7, ...
        first_mismatch_index : odd k at which input != forced, or None
                               if everything agrees.
        phi_coeffs           : recursion-built Phi(z) coefficients
                               (always populated to length N+1)
        f_coeffs             : f(z) = Phi(-z) coefficients
        g_coeffs             : canonical g coefficients (only if
                               canonical_g and is_pseudo_involutory)
    """
    b = list(b_sequence)
    if len(b) < 4:
        return {
            "is_pseudo_involutory": False,
            "error": "Need at least four entries (b_2, b_3, b_4, b_5).",
        }
    # M = highest index represented. Index i in b corresponds to b_{i+2}.
    M = len(b) + 1  # last input index
    N = M           # recursion truncation order

    # Pull even parameters from the input.
    even_params: dict = {}
    for k in range(2, M + 1):
        if k % 2 == 0:
            even_params[k] = b[k - 2]

    # Run the recursion to get the forced odd values.
    phi = fast_phi_from_even_params(even_params, N)
    # phi has length N+1; phi[k] is the coefficient of z^k.
    # Compare phi[k] against input for odd k = 3, 5, ..., up to M.
    forced_odd = {}
    input_odd = {}
    mismatches = []
    for k in range(3, M + 1, 2):
        forced_odd[k] = phi[k]
        input_odd[k] = Fraction(b[k - 2])
        if forced_odd[k] != input_odd[k]:
            mismatches.append(k)

    is_pi = len(mismatches) == 0
    result = {
        "is_pseudo_involutory": is_pi,
        "N": N,
        "input_b": [None, None] + list(b),
        "forced_odd_b": forced_odd,
        "input_odd_b": input_odd,
        "first_mismatch_index": mismatches[0] if mismatches else None,
        "all_mismatch_indices": mismatches,
        "phi_coeffs": phi,
        "f_coeffs": fast_f_from_phi(phi),
    }
    if is_pi and canonical_g:
        try:
            g = fast_g_from_f_via_c(result["f_coeffs"], N,
                                    odd_c_values=(1, 0, 0))
            result["g_coeffs"] = g
        except Exception as e:  # noqa: BLE001
            result["g_coeffs"] = None
            result["g_error"] = str(e)
    return result


def b_sequence_from_phi_coefficients(phi_coeffs) -> list[int]:
    """
    Convenience helper: given the coefficient list of Phi(z) from the
    recursion, return the b-sequence (b_2, b_3, ..., b_N) as integers.
    """
    out: list[int] = []
    for k in range(2, len(phi_coeffs)):
        c = phi_coeffs[k]
        if hasattr(c, "denominator"):
            if c.denominator != 1:
                raise ValueError(
                    f"Phi has non-integer coefficient at index {k}: {c}"
                )
            out.append(int(c.numerator))
        else:
            out.append(int(c))
    return out
