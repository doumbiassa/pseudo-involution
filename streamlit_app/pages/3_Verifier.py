"""Verifier page.

Paste a candidate Riordan pair (g, f) and have the symbolic oracle
check the pseudo-involution identities. The expected input format is
ordinary Python/sympy syntax (e.g. `1/(1-z)`, `sqrt(1-4*z)`,
`z*(1 - z)`). The page renders the input as LaTeX immediately, so
mathematicians can confirm parsing before running the check.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from _data import load_discoveries, oeis_search_url
from psinv.oracle.verify import is_pseudo_involution

st.set_page_config(page_title="Verify a (g, f) pair", page_icon="∮",
                   layout="wide")

z = sp.Symbol("z")

st.title("Verify a candidate $(g, f)$ pair")
st.caption(
    "Paste a proposed Riordan array. The symbolic oracle checks whether "
    "$(g, f)$ defines a pseudo-involution by verifying both "
    "$\\Phi(\\Phi(z)) = z$ (with $\\Phi(z) = f(-z)$) and "
    "$g(z)\\,g(-f(z)) = 1$ as truncated power-series identities."
)

st.subheader("Quick examples")
examples = {
    "Pascal":       ("1 / (1 - z)",          "z / (1 - z)"),
    "Catalan companion": (
        "(1 - sqrt(1 - 4*z)) / (2*z)",
        "z * ((1 - sqrt(1 - 4*z)) / (2*z))**3",
    ),
    "Central binomial": (
        "1 / sqrt(1 - 4*z)",
        "z / (1 - 4*z)",
    ),
    "Big Schroeder": (
        "(1 - z - sqrt(1 - 6*z + z**2)) / (2*z)",
        "z * ((1 - z - sqrt(1 - 6*z + z**2)) / (2*z))**2",
    ),
}
chips = st.columns(len(examples))
prefill_g = ""
prefill_f = ""
for col, (name, (eg, ef)) in zip(chips, examples.items()):
    if col.button(name):
        prefill_g, prefill_f = eg, ef

with st.form("verifier_form"):
    col_g, col_f = st.columns(2)
    g_text = col_g.text_area(
        "$g(z) = $", value=prefill_g, height=80,
        placeholder="1 / (1 - z)",
    )
    f_text = col_f.text_area(
        "$f(z) = $", value=prefill_f, height=80,
        placeholder="z / (1 - z)",
    )
    order = st.slider(
        "Truncation order $N$ (the identities are checked mod $z^{N+1}$)",
        min_value=5, max_value=30, value=15, step=1,
    )
    submitted = st.form_submit_button("Verify")

if submitted:
    if not g_text.strip() or not f_text.strip():
        st.error("Please provide both g(z) and f(z).")
    else:
        try:
            g_expr = sp.sympify(g_text, locals={"z": z})
            f_expr = sp.sympify(f_text, locals={"z": z})
        except Exception as exc:  # noqa: BLE001
            st.error(f"Couldn't parse one of the inputs: {exc}")
            st.stop()

        st.markdown("**Parsed input:**")
        st.markdown(f"$$g(z) = {sp.latex(g_expr)}$$")
        st.markdown(f"$$f(z) = {sp.latex(f_expr)}$$")

        with st.spinner(f"Verifying to order {order} ..."):
            details = is_pseudo_involution(
                g_expr, f_expr, N=order, return_details=True
            )

        verdict = details["is_pseudo_involution"]
        if verdict:
            st.success(f"✓ $(g, f)$ is a pseudo-involution mod $z^{{{order+1}}}$.")
        else:
            st.error(f"✗ $(g, f)$ is not a pseudo-involution mod $z^{{{order+1}}}$.")

        c1, c2 = st.columns(2)
        c1.metric(
            "$\\Phi(\\Phi(z)) = z$",
            "yes" if details["phi_is_involution"] else "no",
        )
        c2.metric(
            "$g(z) \\cdot g(-f(z)) = 1$",
            "yes" if details["g_equation_holds"] else "no",
        )

        if verdict:
            st.markdown("---")
            st.markdown("**Leftmost column of the associated Riordan array:**")
            try:
                g_series = sp.series(g_expr, z, 0, 12).removeO()
                col = []
                for k in range(12):
                    c = sp.simplify(g_series.coeff(z, k))
                    try:
                        col.append(int(c))
                    except (TypeError, ValueError):
                        col.append(c)
                st.code(", ".join(str(c) for c in col), language=None)
                if all(isinstance(c, int) for c in col):
                    st.link_button(
                        "Look this column up in OEIS",
                        oeis_search_url(col),
                    )
                    # Match against existing discoveries.
                    discoveries = load_discoveries()
                    match = next(
                        (d for d in discoveries
                         if d["leftmost_g"][:8] == col[:8]),
                        None,
                    )
                    if match:
                        st.info(
                            f"This column matches an existing discovery "
                            f"in our catalogue. "
                            + (f"OEIS id: {match['oeis_match']['oeis_id']}"
                               if match.get("oeis_match")
                               else "(novel — not in OEIS)")
                        )
                    else:
                        st.info(
                            "This leftmost column does not match any "
                            "existing discovery in our catalogue."
                        )
            except Exception as exc:  # noqa: BLE001
                st.warning(f"Could not expand g(z) as a power series: {exc}")

st.markdown("---")
st.caption(
    "Input syntax follows ordinary Python/sympy: `**` for powers, "
    "`sqrt(x)` for square roots, `(1-z)*(1+z)` for products. "
    "The truncation order trades certainty for speed: at $N = 30$, the "
    "identities are checked through $z^{30}$, which is decisive for any "
    "low-degree closed form."
)
