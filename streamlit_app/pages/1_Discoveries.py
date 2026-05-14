"""Browse-all-discoveries page.

A filterable table over the 357 verified leftmost columns. Each row
links into a detail panel that shows the full column, the recursion
parameters (if recorded), and OEIS lookup helpers.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

from _data import discovery_signature, load_discoveries, oeis_search_url, oeis_url

st.set_page_config(page_title="Discoveries", page_icon="∮", layout="wide")

st.title("Discoveries")
st.caption(
    "Every row is a Riordan-array leftmost column $g(z)$ that was "
    "produced by an integer-coefficient pseudo-involution and verified "
    "symbolically to truncation order 20."
)

discoveries = load_discoveries()

# Build a tabular view.
rows = []
for i, d in enumerate(discoveries):
    params = d.get("first_witness_params")
    p_str = ""
    if isinstance(params, dict):
        p_str = ", ".join(f"{k}={v}" for k, v in params.items())
    elif isinstance(params, list):
        p_str = str(params)
    oeis = d.get("oeis_match")
    rows.append({
        "Index": i,
        "Leading coefficients": discovery_signature(d),
        "OEIS match": (oeis["oeis_id"] if oeis else "(novel)"),
        "OEIS name": (oeis["oeis_name"] if oeis else ""),
        "Recursion parameters": p_str or "—",
        "Sources": ", ".join(d.get("sources", [])),
    })
df = pd.DataFrame(rows)

# Sidebar filters.
st.sidebar.header("Filter")
mode = st.sidebar.radio(
    "Show",
    ["All", "Only OEIS-matched", "Only novel"],
    index=0,
)
if mode == "Only OEIS-matched":
    df_view = df[df["OEIS match"] != "(novel)"]
elif mode == "Only novel":
    df_view = df[df["OEIS match"] == "(novel)"]
else:
    df_view = df

query = st.sidebar.text_input(
    "Filter by leading coefficients (substring match)", value=""
)
if query:
    df_view = df_view[df_view["Leading coefficients"]
                      .str.contains(query, case=False, regex=False)]

st.sidebar.markdown(f"**Showing {len(df_view)} of {len(df)}** discoveries.")

st.dataframe(
    df_view.set_index("Index"),
    use_container_width=True,
    hide_index=False,
)

st.markdown("---")
st.subheader("Inspect a single discovery")

idx = st.number_input(
    "Discovery index",
    min_value=0,
    max_value=len(discoveries) - 1,
    value=int(df_view.iloc[0]["Index"]) if len(df_view) else 0,
    step=1,
)
d = discoveries[idx]

col_a, col_b = st.columns([2, 1])
with col_a:
    st.markdown("**Leftmost column $g(z)$ (first 11 coefficients):**")
    st.code(", ".join(str(c) for c in d["leftmost_g"]), language=None)

    params = d.get("first_witness_params")
    if isinstance(params, dict):
        st.markdown(
            "**First witness recursion parameters:** "
            + ", ".join(f"`{k} = {v}`" for k, v in params.items())
        )
    elif params:
        st.markdown(f"**First witness parameters (raw):** `{params}`")
    else:
        st.markdown("_No recursion parameters recorded for this discovery._")

with col_b:
    oeis = d.get("oeis_match")
    if oeis:
        st.markdown(
            f"**OEIS:** [{oeis['oeis_id']}]({oeis_url(oeis['oeis_id'])})"
        )
        st.markdown(f"_{oeis['oeis_name']}_")
        st.markdown(
            f"First seen in experiment: `{oeis.get('first_seen', '?')}`"
        )
    else:
        st.markdown("**OEIS:** _no prefix match in the OEIS catalogue_")
        st.link_button(
            "Search OEIS for this column",
            oeis_search_url(d["leftmost_g"]),
        )
    st.markdown(
        f"**Sources:** {', '.join(d.get('sources', [])) or '—'}"
    )

st.markdown("---")
st.caption(
    "Tip: a novel discovery is a candidate for OEIS submission. "
    "Click _Search OEIS for this column_ to confirm it's not already there "
    "in a different presentation."
)
