"""B-sequence converse page.

Given a candidate b-sequence (the coefficients of Phi(z) = -z + b_2 z^2 + ...),
verify whether the sequence agrees with the Theorem-4.1 recursion —
i.e., whether it actually comes from a pseudo-involution. If yes, the
canonical (g, f) pair is computed and rendered.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from psinv.representation.b_sequence import check_b_sequence

z = sp.Symbol("z")

st.set_page_config(page_title="B-sequence checker", page_icon="∮",
                   layout="wide")

st.title("B-sequence checker")
st.caption(
    "Given a candidate b-sequence — the coefficients of "
    "$\\Phi(z) = -z + b_2 z^2 + b_3 z^3 + b_4 z^4 + \\ldots$ — verify "
    "whether the sequence agrees with the pseudo-involution recursion "
    "(Theorem 4.1 of Davenport, Dixon, Doumbia 2026). If it does, the "
    "canonical $(g, f)$ pair is constructed automatically. If it does "
    "not, the page shows you exactly which odd-indexed b value is "
    "wrong, and what the correct value is."
)

st.markdown("---")
st.subheader("Input the b-sequence")
st.markdown(
    "Enter the coefficients $b_2, b_3, b_4, b_5, \\ldots$ separated by "
    "commas. The first entry is $b_2$, the second is $b_3$, and so on. "
    "At least four entries are required (so we can check $b_5$ against "
    "$b_2$ and $b_4$)."
)

st.subheader("Quick examples")
chips = st.columns(4)
prefill = ""
if chips[0].button("Pascal (b_n = (-1)^n)"):
    prefill = "1, -1, 1, -1, 1, -1, 1, -1"
if chips[1].button("All zero (b_n = 0)"):
    prefill = "0, 0, 0, 0, 0, 0, 0, 0"
if chips[2].button("Paper Eq.(10) wrong value"):
    prefill = "1, -1, 1, -4, 0, 0"
if chips[3].button("Eq.(10) correct value"):
    prefill = "1, -1, 1, -1, 0, 0"

text = st.text_area(
    "Comma-separated b-sequence (b_2, b_3, b_4, ...)",
    value=prefill or "1, -1, 1, -1, 1, -1, 1, -1",
    height=80,
)

if st.button("Check"):
    try:
        b_seq = [int(x.strip()) for x in text.split(",") if x.strip()]
    except ValueError:
        st.error("Could not parse — please give comma-separated integers.")
        st.stop()
    if len(b_seq) < 4:
        st.error("Need at least four entries (b_2, b_3, b_4, b_5).")
        st.stop()

    result = check_b_sequence(b_seq)

    if result["is_pseudo_involutory"]:
        st.success(
            "✓ Valid pseudo-involutory b-sequence. The Theorem-4.1 "
            "recursion is satisfied through every odd index up to "
            f"$b_{{{result['N']}}}$."
        )
        # Show the implied Phi(z), f(z), canonical g(z)
        phi = sum(c * z**k for k, c in enumerate(result["phi_coeffs"]))
        f = sum(c * z**k for k, c in enumerate(result["f_coeffs"]))
        st.markdown("**Implied $\\Phi(z) = f(-z)$:**")
        st.latex(f"\\Phi(z) = {sp.latex(phi)}")
        st.markdown("**Implied $f(z)$:**")
        st.latex(f"f(z) = {sp.latex(f)}")
        if result.get("g_coeffs"):
            g = sum(c * z**k for k, c in enumerate(result["g_coeffs"]))
            st.markdown(
                "**Canonical $g(z)$** (using c-parameterisation "
                "$c = (1, 0, 0, \\ldots)$):"
            )
            st.latex(f"g(z) = {sp.latex(g)}")
            st.info(
                "This is one specific pseudo-involution with the given "
                "$f$. By Proposition 4.3 of the paper, there are "
                "infinitely many other choices of $g$ that also work — "
                "one for every choice of odd c-parameters $c_1, c_3, "
                "c_5, \\ldots$."
            )
    else:
        st.error(
            f"✗ Not a pseudo-involutory b-sequence. The first disagreement "
            f"with the Theorem-4.1 recursion is at $b_{{{result['first_mismatch_index']}}}$."
        )
        idx = result["first_mismatch_index"]
        st.markdown(
            f"- **You provided:** $b_{{{idx}}} = {result['input_odd_b'][idx]}$"
        )
        st.markdown(
            f"- **The recursion forces:** $b_{{{idx}}} = "
            f"{result['forced_odd_b'][idx]}$"
        )
        all_mismatches = result["all_mismatch_indices"]
        if len(all_mismatches) > 1:
            st.markdown(
                f"_(In total, {len(all_mismatches)} odd indices disagree.)_"
            )
        st.markdown("---")
        st.markdown(
            "**Note.** The pseudo-involution recursion uniquely "
            "determines every odd-indexed $b_n$ from the even-indexed "
            "ones $b_2, b_4, b_6, \\ldots$. If you'd like to construct "
            "a valid b-sequence with the same even values, use the "
            "**recursion** path on the Verifier page."
        )

st.markdown("---")
st.caption(
    "**Why this check matters.** It implements the *converse* direction "
    "of Theorem 4.1: given any candidate b-sequence (even-indexed and "
    "odd-indexed entries together), the page tells you whether it "
    "actually comes from a pseudo-involution. The forward direction is "
    "in the textbook; the converse is rarely tested computationally."
)
