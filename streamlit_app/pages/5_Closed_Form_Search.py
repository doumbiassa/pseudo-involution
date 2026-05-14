"""Closed-form search page.

User pastes (or picks) an integer sequence; the algebraic-equation
search hunts for a polynomial relation `A(z) g(z)^d + ... = 0` that
the sequence satisfies, and recovers the explicit closed form via
the quadratic formula when applicable. Results render as LaTeX.

The search runs synchronously; if it returns nothing within the
per-level wall-clock budget (default 5 s each), the page reports
"no closed form found within this budget" — an honest negative.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from _data import load_discoveries, load_phase1, reconstruct_family, specialise_family
from psinv.closed_form.algebraic_search import search_closed_form
from psinv.closed_form.sequence_extender import extend_leftmost_column

st.set_page_config(page_title="Closed-form search", page_icon="∮",
                   layout="wide")

z = sp.Symbol("z")

st.title("Closed-form search")
st.caption(
    "Given an integer sequence, search for an algebraic generating "
    "function whose Taylor expansion at $z = 0$ reproduces it. The "
    "search fits a polynomial relation $A(z) g(z)^d + B(z) g(z)^{d-1} "
    "+ \\ldots + C(z) = 0$ of bounded degree, validates the relation "
    "on a held-out tail of coefficients, and (for quadratic relations) "
    "solves the equation explicitly via the quadratic formula."
)

st.markdown("---")
st.subheader("Where does the sequence come from?")
source = st.radio(
    "Source",
    [
        "Pick from the discoveries catalogue",
        "Specialise a parametric family at integer a",
        "Paste a sequence (comma-separated integers)",
    ],
    index=0,
    horizontal=False,
)

sequence: list[int] | None = None
context_text = ""

if source == "Pick from the discoveries catalogue":
    discoveries = load_discoveries()
    eligible_idx = [i for i, d in enumerate(discoveries)
                    if isinstance(d.get("first_witness_params"), dict)]
    if not eligible_idx:
        st.warning("No discoveries with recorded recursion parameters.")
        st.stop()
    idx = st.selectbox(
        "Discovery (only those whose recursion parameters were recorded "
        "can be extended to more terms)",
        eligible_idx,
        format_func=lambda i: (
            f"#{i}: " + ", ".join(str(c) for c in discoveries[i]["leftmost_g"][:6])
            + ("  " + discoveries[i]["oeis_match"]["oeis_id"]
               if discoveries[i].get("oeis_match") else "  (novel)")
        ),
    )
    d = discoveries[idx]
    extend_n = st.slider(
        "Extend the leftmost column to N + 1 terms (re-runs the recursion)",
        min_value=11, max_value=24, value=18, step=1,
    )
    ext = extend_leftmost_column(d, N=extend_n)
    if ext is None:
        st.error("Failed to extend this sequence.")
        st.stop()
    sequence = ext
    if d.get("oeis_match"):
        context_text = (
            f"Discovery is OEIS-matched: "
            f"[{d['oeis_match']['oeis_id']}]"
            f"(https://oeis.org/{d['oeis_match']['oeis_id']}) — "
            f"{d['oeis_match']['oeis_name']}."
        )
    else:
        context_text = "Discovery is novel (no OEIS prefix match)."

elif source == "Specialise a parametric family at integer a":
    phase1 = load_phase1()
    if not phase1:
        st.warning("No parametric families available.")
        st.stop()
    fam_idx = st.selectbox(
        "Family",
        range(len(phase1)),
        format_func=lambda i: phase1[i]["conjecture_id"],
    )
    fam = phase1[fam_idx]
    a_val = st.number_input(
        "Substitute $a = $",
        value=int(fam["witness_a_values"][0])
            if fam["witness_a_values"] else 0,
        step=1,
    )
    spec = specialise_family(fam, a_val)
    seq_full = [c for c in spec["g_column"] if isinstance(c, int)]
    sequence = seq_full
    context_text = (
        f"Specialisation of family `{fam['conjecture_id']}` at $a = {a_val}$. "
        f"Fixed parameters: " + ", ".join(f"`{k} = {v}`"
                                          for k, v in fam["fixed_params"].items())
    )

else:  # paste
    text = st.text_area(
        "Sequence (comma-separated integers)",
        value="1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862, 16796, 58786",
        height=80,
    )
    try:
        sequence = [int(x.strip()) for x in text.split(",") if x.strip()]
    except ValueError:
        st.error("Couldn't parse. Use comma-separated integers.")
        st.stop()

if not sequence:
    st.stop()

st.markdown("---")
st.subheader("Sequence to search")
st.code(", ".join(str(c) for c in sequence), language=None)
if context_text:
    st.caption(context_text)

st.markdown("**Search budget**")
c1, c2 = st.columns(2)
with c1:
    n_val = st.slider("Held-out tail (n_val) for validation",
                      min_value=2, max_value=6, value=3)
with c2:
    per_level_s = st.slider("Per-attempt time budget (seconds)",
                            min_value=1.0, max_value=15.0, value=5.0, step=1.0)

if st.button("Search"):
    with st.spinner("Searching ..."):
        result = search_closed_form(
            sequence, n_val=n_val, per_level_seconds=per_level_s
        )

    if result is None:
        st.error(
            "No closed form found within the search budget "
            f"(G_deg ≤ 2, z_deg ≤ 4, per-level wall-clock {per_level_s}s)."
        )
        st.info(
            "Possible reasons: the sequence may satisfy an algebraic "
            "equation of higher degree than the budget allows; it may "
            "be D-finite (LDE-satisfying) without being algebraic; or "
            "it may be genuinely transcendental. For D-finite "
            "recognition, Maple's `gfun` package is the canonical "
            "next step."
        )
    else:
        is_relation = result.get("closed_form_is_relation", False)
        if is_relation:
            st.success(
                f"Algebraic relation found at level "
                f"$(G_{{deg}}, z_{{deg}}) = {tuple(result['level'])}$. "
                "The degree is too high for a clean explicit closed form, "
                "so the relation itself is the certificate: $g(z)$ is "
                "the unique power series with the given initial value "
                "satisfying the polynomial equation below."
            )
        else:
            st.success(
                f"Closed form found at algebraic level "
                f"$(G_{{deg}}, z_{{deg}}) = {tuple(result['level'])}$."
            )
            cf = sp.simplify(result["closed_form"])
            st.markdown("**Closed form:**")
            st.latex(f"g(z) = {sp.latex(cf)}")

        st.markdown("**Defining algebraic relation:**")
        rel = result["relation"]
        G_sym = result["G_symbol"]
        st.latex(f"{sp.latex(rel)} = 0 \\quad\\text{{(with }} {G_sym} = g(z)\\text{{)}}")

        if "discriminant" in result:
            st.markdown("**Discriminant inside the square root:**")
            st.latex(f"\\Delta = {sp.latex(sp.expand(result['discriminant']))}")

        st.caption(
            f"Validated by extrapolation: the relation holds on a "
            f"{n_val}-coefficient held-out tail."
        )

st.markdown("---")
st.caption(
    "How this works: the search builds a linear system of "
    "(n_fit - 1) equations in the coefficients of a polynomial "
    "relation $A(z) g^d + \\ldots = 0$ of total degree $\\leq$ "
    "(G_deg + 1)(z_deg + 1) - 1. A nontrivial null vector is a "
    "candidate relation; for quadratic relations the explicit "
    "$g(z)$ is recovered as $g = (-B \\pm \\sqrt{B^2 - 4AC}) / (2A)$ "
    "with the branch chosen to match the constant term."
)
