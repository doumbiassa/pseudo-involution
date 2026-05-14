"""Tests for the b-sequence converse check."""
from psinv.representation.b_sequence import (
    b_sequence_from_phi_coefficients,
    check_b_sequence,
)
from psinv.representation.fast_recursion import fast_phi_from_even_params


def test_accepts_valid_b_sequence_from_recursion():
    """A b-sequence built by the recursion itself must verify as valid."""
    even_params = {2: 1, 4: -1, 6: 2}
    phi = fast_phi_from_even_params(even_params, 12)
    b_seq = b_sequence_from_phi_coefficients(phi)
    result = check_b_sequence(b_seq)
    assert result["is_pseudo_involutory"], (
        f"Recursion-built b-sequence rejected. "
        f"Mismatches: {result['all_mismatch_indices']}"
    )


def test_rejects_arbitrary_b_sequence():
    """Random integers (not following the recursion) should be rejected."""
    # Phi(Phi(z)) = z forces b_3 = -b_2^2 = -1 when b_2 = 1.
    # Supply b_3 = 0 instead; the check must catch this.
    b_seq = [1, 0, 0, 0]  # b_2=1, b_3=0, b_4=0, b_5=0
    result = check_b_sequence(b_seq)
    assert not result["is_pseudo_involutory"]
    assert result["first_mismatch_index"] == 3


def test_rejects_eq10_paper_error_value():
    """
    The original paper claims b_5 = -3 b_2 b_4 - b_2^4. With b_2 = b_4 = 1
    that gives b_5 = -4. The correct value is b_5 = 2 b_2^4 - 3 b_2 b_4 = -1.
    A b-sequence using the paper's (incorrect) value should be rejected
    by our check.
    """
    # b_2 = 1, b_3 = -1 (correct), b_4 = 1, b_5 = -4 (paper's wrong value)
    b_seq = [1, -1, 1, -4]
    result = check_b_sequence(b_seq)
    assert not result["is_pseudo_involutory"]
    assert result["first_mismatch_index"] == 5
    # And the correct forced value should be -1
    assert result["forced_odd_b"][5] == -1


def test_pascal_b_sequence():
    """
    Pascal: phi(z) = -z + z^2 - z^3 + z^4 - z^5 + ... (geometric).
    All b_n = (-1)^n. Check that this passes.
    """
    b_seq = [1, -1, 1, -1, 1, -1, 1, -1]
    result = check_b_sequence(b_seq)
    assert result["is_pseudo_involutory"]
