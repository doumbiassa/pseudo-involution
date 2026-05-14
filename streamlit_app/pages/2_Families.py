"""Family explorer page.

The 25 one-parameter pseudo-involution families produced by Phase 1.
Each is a computer-verified theorem of the form

    For every value of a in characteristic 0, the Riordan array
    (g(a, z), f(a, z)) defined below is a pseudo-involution mod z^{N+1}.

The page renders f and g as LaTeX, lets the user specialise a to any
integer, and links out to OEIS for the resulting concrete sequence.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from _data import (
    load_phase1,
    load_phase2,
    oeis_search_url,
    oeis_url,
    reconstruct_family,
    specialise_family,
)

st.set_page_config(page_title="Parametric families", page_icon="∮",
                   layout="wide")

st.title("Parametric pseudo-involution families")
st.caption(
    "Each family fixes four of the five recursion coordinates "
    "(b_2, b_4, c_1, c_3, c_5) and lets the fifth vary as a free "
    "indeterminate $a$. The two defining identities "
    "$\\Phi(\\Phi(z))=z$ and $g(z)\\,g(-f(z))=1$ are verified "
    "symbolically in $\\mathbb{Q}[a][\\![z]\\!]$ to truncation order 10."
)

phase1 = load_phase1()
phase2 = {r["conjecture_id"]: r for r in load_phase2()}

if not phase1:
    st.warning(
        "No parametric families available. Run "
        "`experiments/exp_023_theorem_phase1/run.py` first."
    )
    st.stop()

# Pre-build a friendly label for each family.
def family_label(fam: dict) -> str:
    fixed = fam["fixed_params"]
    fixed_str = ", ".join(f"{k}={v}" for k, v in fixed.items())
    oeis = ", ".join(fam.get("oeis_rediscoveries", []))
    extra = f"  (OEIS: {oeis})" if oeis else ""
    return f"{fam['conjecture_id']}  —  varying {fam['varying_axis']}; fixed: {fixed_str}{extra}"

ids = [f["conjecture_id"] for f in phase1]
labels = [family_label(f) for f in phase1]

st.sidebar.header("Pick a family")
choice_idx = st.sidebar.selectbox(
    "Family", range(len(phase1)), format_func=lambda i: labels[i]
)
fam = phase1[choice_idx]

st.subheader(fam["conjecture_id"])

col_l, col_r = st.columns([2, 1])
with col_l:
    st.markdown(
        f"**Varying parameter:** $${fam['varying_axis']} = a$$"
    )
    st.markdown(
        "**Fixed parameters:** "
        + ", ".join(f"$${k} = {v}$$"
                    for k, v in fam["fixed_params"].items())
    )
    st.markdown(
        "**Independently-verified witnesses (integer $a$-values):** "
        + ", ".join(str(v) for v in fam["witness_a_values"])
    )
with col_r:
    oeis_ids = fam.get("oeis_rediscoveries", [])
    if oeis_ids:
        st.markdown("**OEIS sequences appearing in this family:**")
        for oid in oeis_ids:
            st.markdown(f"- [{oid}]({oeis_url(oid)})")
    st.markdown(
        f"**Verification status:** all of "
        f"witness reproduction, $\\Phi$ involutory, and "
        f"$g(z) g(-f(z))=1$ hold mod $z^{{11}}$."
    )

st.markdown("### Symbolic family")
parts = reconstruct_family(fam)
g_expr, f_expr = parts["g"], parts["f"]
st.markdown("$$f(a, z) = " + sp.latex(f_expr) + "$$")
st.markdown("$$g(a, z) = " + sp.latex(g_expr) + "$$")

st.markdown("### Closed-form recognition (Phase 2)")
p2 = phase2.get(fam["conjecture_id"])
if p2 is None:
    st.info("Phase 2 (closed-form recognition) has not been run yet for this family.")
else:
    cols = st.columns(2)
    for col, label, key in (
        (cols[0], "g(a, z)", "g_fit"),
        (cols[1], "f(a, z)", "f_fit"),
    ):
        fit = p2.get(key)
        with col:
            st.markdown(f"**{label}**")
            if fit is None:
                st.markdown(
                    "_No low-degree closed form found at the searched "
                    "algebraic / rational budgets. The family may be "
                    "algebraic of higher degree or transcendental._"
                )
            elif fit["kind"] == "rational":
                P = sp.sympify(fit["P"])
                Q = sp.sympify(fit["Q"])
                st.markdown(
                    f"$$\\text{{{label}}} = "
                    f"\\frac{{{sp.latex(P)}}}{{{sp.latex(Q)}}}$$"
                )
                st.caption(
                    f"rational, degree {fit['degrees'][0]} / "
                    f"{fit['degrees'][1]}; validated on "
                    f"{fit['n_validation']} held-out z-coefficients"
                )
            else:
                rel = sp.sympify(fit["relation"])
                G_sym = sp.Symbol(fit.get("G_symbol", "_G"))
                st.markdown("$$" + sp.latex(rel) + " = 0$$")
                st.caption(
                    f"algebraic relation (level "
                    f"{tuple(fit['level'])}); with "
                    f"$ G = $ {label}; validated on "
                    f"{fit['n_validation']} held-out z-coefficients"
                )

st.markdown("---")
st.markdown("### Try a specific $a$")

a_val = st.number_input(
    "Substitute $a = $",
    value=int(fam["witness_a_values"][0]) if fam["witness_a_values"] else 0,
    step=1,
)
spec = specialise_family(fam, a_val)

st.markdown(f"**Substituted $g(z)$ at $a = {a_val}$:**")
st.markdown("$$g(z) = " + sp.latex(spec["g"]) + "$$")
st.markdown(f"**Substituted $f(z)$ at $a = {a_val}$:**")
st.markdown("$$f(z) = " + sp.latex(spec["f"]) + "$$")

g_col_clean = [c for c in spec["g_column"] if isinstance(c, int)]
st.markdown(
    "**Resulting leftmost column (integer entries only):** "
    + ", ".join(str(c) for c in g_col_clean[:11])
)

if g_col_clean:
    st.link_button(
        "Look this column up in OEIS",
        oeis_search_url(g_col_clean),
    )

st.markdown("---")
st.caption(
    "Tip: substituting an integer $a$ that is *not* in the witness list "
    "produces a leftmost column that the pipeline has not seen. If OEIS "
    "doesn't recognise it either, that's a candidate for a new submission."
)
