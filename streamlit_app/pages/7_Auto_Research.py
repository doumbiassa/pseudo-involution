"""Live tail of the autonomous research runner's discovery log.

The runner is a separate background process (started from a terminal
with `python -m psinv.auto.runner`). This page shows a continuously-
updating table of every integer-coefficient pseudo-involution it has
discovered, with the closed form when one was recognised.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))    # for `_data`
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))    # for `psinv`

LOG_PATH = (Path(__file__).resolve().parents[2]
            / "data" / "discoveries" / "auto_research_log.jsonl")

st.set_page_config(page_title="Auto research", page_icon="∮",
                   layout="wide")

st.title("Autonomous research runner")
st.caption(
    "Live tail of the discovery log produced by the autonomous "
    "research-runner. The runner is a separate background process — "
    "start it from a terminal with `python -m psinv.auto.runner` (or "
    "`python -m psinv.auto.runner --hours 4 --seed 0` to bound a run). "
    "Every integer-coefficient pseudo-involution it finds appears here, "
    "with the closed form when one was recognised."
)

st.markdown("---")

if not LOG_PATH.exists():
    st.warning(
        f"No log file at `{LOG_PATH}` yet. Start the runner with:\n\n"
        "```bash\n"
        "python -m psinv.auto.runner --hours 1\n"
        "```"
    )
    st.stop()

# Read the log.
events: list[dict] = []
with open(LOG_PATH) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass

discoveries = [e for e in events if e.get("event") == "discovery"]
progress = [e for e in events if e.get("event") == "progress"]
control = [e for e in events if e.get("event") in ("start", "stop")]

# Top-level stats.
n_disc = len(discoveries)
n_cf = sum(1 for d in discoveries if d.get("closed_form"))
last_event = events[-1] if events else None
running = last_event and last_event.get("event") not in ("stop",)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total discoveries", n_disc)
c2.metric("With closed form", n_cf)
c3.metric("Status", "running" if running else "stopped")
if discoveries:
    last_t = discoveries[-1]["time"]
    age = time.time() - last_t
    c4.metric("Last discovery (s ago)", f"{age:.0f}")
else:
    c4.metric("Last discovery (s ago)", "—")

st.markdown("---")
st.subheader("Recent discoveries")

if not discoveries:
    st.info("No discoveries logged yet.")
else:
    rows = []
    for d in reversed(discoveries[-100:]):  # most recent first, cap at 100
        params = d.get("params", {})
        rows.append({
            "Hit #": d.get("hit_index"),
            "When": time.strftime("%H:%M:%S", time.localtime(d["time"])),
            "b_2": params.get("b_2"),
            "b_4": params.get("b_4"),
            "c_1": params.get("c_1"),
            "c_3": params.get("c_3"),
            "c_5": params.get("c_5"),
            "First 8 column terms": ", ".join(
                str(c) for c in d["leftmost_column"][:8]
            ),
            "Closed form": d.get("closed_form") or "—",
        })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Sampler weights (last progress snapshot)")
if progress:
    last = progress[-1]
    weights = last.get("sampler_weights", {})
    st.caption(
        f"At progress checkpoint #{len(progress)}: {last['n_seen']} parameter "
        f"tuples tried, {last['n_hits']} hits, "
        f"{last['n_closed_form']} closed forms."
    )
    for axis, vw in weights.items():
        bars = []
        for v, w in vw.items():
            bars.append(f"`{v:+d}`: {w}")
        st.markdown(f"**{axis}**: " + " &nbsp;·&nbsp; ".join(bars))
else:
    st.caption("No progress snapshots yet (first one fires at hit #50).")

st.markdown("---")
st.caption(
    "**Behind the scenes.** The runner uses an adaptive sampler: every "
    "successful hit nudges that hit's parameter values up in the "
    "weighted distribution. Over time the sampler concentrates on "
    "productive regions of parameter space, but never zeros any value "
    "out, so it can still find rare discoveries outside the productive "
    "zone. The mathematical content is the standard discovery pipeline "
    "(fast recursion → integer-check → dedup → algebraic-closed-form "
    "search); the *automation* is what's new."
)

st.button("Refresh", use_container_width=False)
