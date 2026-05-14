"""Shared data loaders for the Streamlit explorer.

All data files are read once and cached in memory by Streamlit's
`@st.cache_data` decorator. Reconstructing sympy expressions from
the JSON-serialised strings is done lazily, per-family or
per-discovery, so the app starts up quickly.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import streamlit as st
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
DISCOVERIES_PATH = ROOT / "data" / "discoveries" / "all_discoveries.json"
PHASE1_PATH = ROOT / "data" / "discoveries" / "auto_theorems_phase1.json"
PHASE2_PATH = ROOT / "data" / "discoveries" / "auto_theorems_phase2.json"
OEIS_GF_PATH = ROOT / "data" / "discoveries" / "all_discoveries_with_gf.json"

z = sp.Symbol("z")
a = sp.Symbol("a")


@st.cache_data
def load_discoveries() -> list[dict]:
    raw = json.loads(DISCOVERIES_PATH.read_text())
    return raw["discoveries"]


@st.cache_data
def load_phase1() -> list[dict]:
    if not PHASE1_PATH.exists():
        return []
    return json.loads(PHASE1_PATH.read_text())["theorems"]


@st.cache_data
def load_phase2() -> list[dict]:
    if not PHASE2_PATH.exists():
        return []
    return json.loads(PHASE2_PATH.read_text()).get("families", [])


@st.cache_data
def load_oeis_gfs() -> dict:
    """Map OEIS id -> {name, gf_lines} from the exp_022 closed-form export."""
    if not OEIS_GF_PATH.exists():
        return {}
    raw = json.loads(OEIS_GF_PATH.read_text())
    return raw.get("oeis_closed_forms", {})


def reconstruct_family(family: dict) -> dict[str, Any]:
    """
    Rebuild sympy expressions for g(a, z) and f(a, z) from the JSON-stored
    coefficient lists.

    The Phase 1 JSON stores `g_leftmost_column` and `f_column` as lists of
    `sp.sstr` of each z^k coefficient (a polynomial in a). We sympify each
    one and reassemble.
    """
    g_expr = sp.Integer(0)
    for k, s in enumerate(family.get("g_leftmost_column", [])):
        if s and s != "0":
            g_expr += sp.sympify(s) * z**k
    f_expr = sp.Integer(0)
    for k, s in enumerate(family.get("f_column", [])):
        if s and s != "0":
            f_expr += sp.sympify(s) * z**k
    return {"g": sp.expand(g_expr), "f": sp.expand(f_expr), "a": a}


def specialise_family(family: dict, a_value) -> dict[str, Any]:
    """Substitute a -> a_value and return integer (g, f) Taylor columns."""
    parts = reconstruct_family(family)
    g_specialised = sp.expand(parts["g"].subs(a, sp.sympify(a_value)))
    f_specialised = sp.expand(parts["f"].subs(a, sp.sympify(a_value)))

    def col(expr, n):
        out = []
        for k in range(n + 1):
            c = sp.simplify(expr.coeff(z, k))
            try:
                out.append(int(c))
            except (TypeError, ValueError):
                out.append(c)
        return out

    n = max(len(family.get("g_leftmost_column", [])),
            len(family.get("f_column", []))) - 1
    return {
        "g": g_specialised,
        "f": f_specialised,
        "g_column": col(g_specialised, n),
        "f_column": col(f_specialised, n),
    }


def discovery_signature(discovery: dict) -> str:
    """Short human label for a single discovery row."""
    coefs = discovery.get("leftmost_g", [])
    head = ", ".join(str(c) for c in coefs[:6])
    return f"[{head}, ...]"


def oeis_url(oeis_id: str) -> str:
    return f"https://oeis.org/{oeis_id}"


def oeis_search_url(coefficients) -> str:
    """Build an OEIS search URL for the first few terms of a sequence."""
    terms = ",".join(str(int(c)) for c in coefficients[:8]
                     if isinstance(c, (int,)) or
                     (hasattr(c, "is_integer") and c.is_integer))
    return f"https://oeis.org/search?q={terms}"
