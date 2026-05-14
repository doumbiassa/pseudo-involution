"""LaTeX export page.

Given a parametric family or an individual discovery, emit a
ready-to-paste LaTeX theorem environment that the user can drop into
a paper. The environments use standard `amsmath` / `amsthm` macros
and require no project-specific preamble.
"""
from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from _data import (
    discovery_signature,
    load_discoveries,
    load_phase1,
    oeis_url,
    reconstruct_family,
)

st.set_page_config(page_title="LaTeX export", page_icon="∮", layout="wide")

st.title("LaTeX export")
st.caption(
    "Copy any parametric family or individual discovery as a ready-to-paste "
    "$\\LaTeX$ theorem environment. The output uses only standard "
    "`amsmath` + `amsthm` macros."
)

mode = st.radio(
    "What do you want to export?",
    ["Parametric family", "Individual discovery"],
    horizontal=True,
)


def family_to_latex(fam: dict) -> str:
    parts = reconstruct_family(fam)
    g_expr = parts["g"]
    f_expr = parts["f"]
    fixed = ", ".join(
        f"{k} = {v}" for k, v in fam["fixed_params"].items()
    )
    witnesses = ", ".join(str(v) for v in fam["witness_a_values"])
    oeis = fam.get("oeis_rediscoveries", [])
    oeis_str = ""
    if oeis:
        oeis_str = (
            "  Specialising at integer values of $a$ recovers the OEIS "
            f"sequence{'s' if len(oeis) > 1 else ''} "
            + ", ".join(rf"\href{{https://oeis.org/{oid}}}{{{oid}}}"
                        for oid in oeis)
            + ".\n"
        )
    return (
        "\\begin{theorem}[Parametric family "
        f"{fam['conjecture_id']}]\n"
        "  For every $a$ in a commutative ring of characteristic zero, the "
        f"Riordan array $(g(a,z), f(a,z))$ with $a = {fam['varying_axis']}$ "
        f"and fixed parameters ${fixed}$ is a pseudo-involution mod $z^{{11}}$, "
        "where\n"
        "  \\begin{align*}\n"
        f"    f(a, z) &= {sp.latex(f_expr)}, \\\\\n"
        f"    g(a, z) &= {sp.latex(g_expr)}.\n"
        "  \\end{align*}\n"
        f"  Independently-verified integer witnesses: $a \\in \\{{{witnesses}\\}}$.\n"
        + oeis_str +
        "\\end{theorem}\n"
        "\\begin{proof}[Proof sketch]\n"
        "  Both defining identities $\\Phi(\\Phi(z)) = z$ and "
        "$g(z)\\,g(-f(z)) = 1$ are checked exactly as power-series "
        "identities in $\\mathbb{Q}[a][\\![z]\\!]$ through order $z^{10}$ "
        "by the auto-theorem pipeline (Phase 1).\n"
        "\\end{proof}\n"
    )


def discovery_to_latex(d: dict, idx: int) -> str:
    coefs = d["leftmost_g"]
    oeis = d.get("oeis_match")
    params = d.get("first_witness_params")
    p_str = ""
    if isinstance(params, dict):
        p_str = ", ".join(f"{k} = {v}" for k, v in params.items())
    elif params:
        p_str = str(params)
    intro = (
        "An OEIS-matched discovery"
        if oeis else "A novel discovery (no OEIS prefix match)"
    )
    oeis_line = ""
    if oeis:
        oeis_line = (
            f"  Matches OEIS entry "
            rf"\href{{{oeis_url(oeis['oeis_id'])}}}{{{oeis['oeis_id']}}}"
            f": \\emph{{{oeis['oeis_name']}}}.\n"
        )
    coef_str = ",\\ ".join(str(c) for c in coefs)
    params_line = (
        f"  Recursion parameters of the first witness: ${p_str}$.\n"
        if p_str else ""
    )
    return (
        f"\\begin{{theorem}}[Discovery {idx}]\n"
        f"  {intro}. The leftmost column of the associated Riordan "
        f"pseudo-involution is\n"
        f"  $$ g(z) = {coef_str},\\ \\ldots $$\n"
        f"{oeis_line}{params_line}"
        "  Verified pseudo-involution mod $z^{20}$ by the symbolic oracle.\n"
        "\\end{theorem}\n"
    )


if mode == "Parametric family":
    phase1 = load_phase1()
    if not phase1:
        st.warning("No parametric families available yet.")
        st.stop()
    fam_idx = st.selectbox(
        "Family",
        range(len(phase1)),
        format_func=lambda i: phase1[i]["conjecture_id"],
    )
    fam = phase1[fam_idx]
    st.markdown("**Rendered preview:**")
    st.latex(
        rf"f(a, z) = {sp.latex(reconstruct_family(fam)['f'])}"
    )
    st.latex(
        rf"g(a, z) = {sp.latex(reconstruct_family(fam)['g'])}"
    )
    st.markdown("**LaTeX source (copy from here):**")
    st.code(family_to_latex(fam), language="latex")

else:
    discoveries = load_discoveries()
    idx = st.number_input(
        "Discovery index",
        min_value=0,
        max_value=len(discoveries) - 1,
        value=0,
        step=1,
    )
    d = discoveries[idx]
    st.markdown(
        f"**Leading coefficients:** `{discovery_signature(d)}`  "
        f"&nbsp; — &nbsp; "
        f"{'OEIS: ' + d['oeis_match']['oeis_id'] if d.get('oeis_match') else '_novel_'}"
    )
    st.markdown("**LaTeX source (copy from here):**")
    st.code(discovery_to_latex(d, idx), language="latex")

st.markdown("---")
st.caption(
    "Required preamble in your paper: `\\usepackage{amsmath, amsthm, "
    "hyperref}` and a theorem environment declared (e.g. "
    "`\\newtheorem{theorem}{Theorem}`)."
)
