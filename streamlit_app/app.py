"""Streamlit landing page for the pseudo-involution discovery explorer.

Run from the project root with:

    streamlit run streamlit_app/app.py

The app is designed for mathematicians (not coders). Every interaction
renders mathematics in LaTeX; the sidebar lets you navigate between
discovery browsing, parametric-family exploration, on-the-fly
pseudo-involution verification, and one-click LaTeX export.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))         # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))      # for `psinv`

import streamlit as st

from _data import (
    load_discoveries,
    load_phase1,
    load_phase2,
)

st.set_page_config(
    page_title="Pseudo-involution discovery explorer",
    page_icon="∮",
    layout="wide",
)

st.title("Pseudo-involution discovery explorer")
st.markdown(
    "A research tool for the Riordan-group community: browse the "
    "computer-verified pseudo-involution columns and parametric families "
    "produced by the ML pipeline of Davenport, Dixon & Doumbia (2026+), "
    "and verify your own conjectures against the same symbolic oracle."
)

discoveries = load_discoveries()
phase1 = load_phase1()
phase2 = load_phase2()

n_total = len(discoveries)
n_oeis = sum(1 for d in discoveries if d.get("oeis_match"))
n_novel = n_total - n_oeis
n_families = len(phase1)
n_phase2 = sum(
    1 for r in phase2 if r.get("g_fit") or r.get("f_fit")
)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Discoveries", n_total)
c2.metric("OEIS-matched", n_oeis)
c3.metric("Novel", n_novel)
c4.metric("Parametric families", n_families)
c5.metric("Closed-form recognised", n_phase2 if phase2 else "—")

st.markdown("---")

st.subheader("How to use this tool")
st.markdown(
    """
**Discoveries.** Every row is a verified pseudo-involution leftmost column
$g(z) = g_0 + g_1 z + g_2 z^2 + \\ldots$ obtained by running the symbolic
oracle on a candidate Riordan array $(g, f)$. The pseudo-involution
identity $D \\cdot \\mathrm{diag}((-1)^n) \\cdot D = I$ has been checked
exactly up to truncation order 20.

**Parametric families.** A *family* is a one-parameter extension
$(g(a, z), f(a, z))$ in which one of the five recursion coordinates has
been promoted to a free indeterminate $a$. The truncated identities
$\\Phi(\\Phi(z)) - z \\equiv 0$ and $g(z)\\,g(-f(z)) - 1 \\equiv 0$ are
verified as identities in $\\mathbb{Q}[a]\\,[\\![z]\\!]$, so each family is
a *certified-mod-$z^{N+1}$* theorem.

**What's novel here for Riordan researchers.**

1. The 25 parametric families are new theorems — each one extends a single
   Riordan array to a continuous one-parameter family.
2. A growing list of leftmost columns (currently
"""
    f"{n_novel}" """) do not appear in the OEIS. Specialising any family at a
   new integer $a$-value produces another candidate sequence for OEIS
   submission.
3. The verifier page lets you paste a proposed $(g, f)$ pair and have the
   pseudo-involution identities checked instantly.
"""
)

st.markdown("---")
st.subheader("Where to start")
st.markdown(
    "- **Discoveries** &nbsp;— sortable, filterable table of every verified column.\n"
    "- **Families** &nbsp;— browse the 25 parametric families and substitute "
    "values of $a$ live.\n"
    "- **Verifier** &nbsp;— paste a candidate $(g, f)$ and verify the "
    "pseudo-involution identities.\n"
    "- **LaTeX export** &nbsp;— copy any family or discovery as a "
    "ready-to-paste theorem environment."
)

st.markdown("---")
st.caption(
    "External resources: "
    "[OEIS](https://oeis.org) for sequence lookups · "
    "[Riordan calculator](https://riordancalculator.com) for computing "
    "the leftmost column of any proposed $(g, f)$."
)
