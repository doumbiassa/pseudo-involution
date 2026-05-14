# Autonomous research runner

The `psinv.auto.runner` module is a long-running daemon that
continuously samples Riordan-pseudo-involution candidates, verifies
them, and logs every hit. A separate Streamlit page tails the log so
you can watch new discoveries arrive in real time.

This is the "machine learning model that automatically does the
research" piece. The ML inside it is the adaptive sampler — a simple
empirical-Bayes weighted distribution that nudges itself toward
productive parameter regions as discoveries accumulate.

## Quick start

### From the terminal

```bash
# Run forever (Ctrl-C to stop):
python -m psinv.auto.runner

# Or bounded:
python -m psinv.auto.runner --hours 4              # 4 wall-clock hours
python -m psinv.auto.runner --hits 200             # stop after 200 discoveries
python -m psinv.auto.runner --hours 1 --seed 42    # reproducible
```

The log is written to
`data/discoveries/auto_research_log.jsonl` — one JSON line per event.
Each `discovery` event records:

- `params`: the $(b_2, b_4, c_1, c_3, c_5)$ tuple that produced the
  hit
- `leftmost_column`: 23-term integer column of the resulting $g(z)$
- `closed_form`: the recognised closed form (if any), or `null`
- `closed_form_level`: the $(G_{\deg}, z_{\deg})$ pair that succeeded
- `hit_index`: cumulative count of unique discoveries
- `n_seen`: how many candidate tuples were tested to find this one

Every 50 hits the runner also emits a `progress` event containing
the current sampler weights, so you can see the adaptive
distribution in action.

### In the browser

Start the runner in one terminal as above, then in a second terminal:

```bash
streamlit run streamlit_app/app.py
```

Navigate to the **"7 — Auto Research"** page. It shows the live tail
of discoveries, the closed-form recognitions, and the sampler's
current weight distribution.

## What the adaptive sampler does

Each of the five parameter axes $(b_2, b_4, c_1, c_3, c_5)$ has a
weighted distribution over a small integer grid (default
$\{-2, -1, 0, 1, 2\}$). The sampler draws one value per axis,
weighted by the current distribution.

After each successful hit, every axis's chosen value gets a small
weight bump. So if hits with $b_2 = 0$ are common (as we know from
prior runs: the family is at $b_2 = 0$), the sampler concentrates on
$b_2 = 0$ over time. But it never zeros any weight out, so it still
occasionally explores other values and can find unexpected
discoveries.

This is the simplest possible "learning to research" component —
empirical Bayes with a Dirichlet prior, no neural network needed.
The mathematical content (the discovery pipeline itself) is unchanged
from the rest of this repo; the *automation* is the new piece.

## How it relates to the other components

- The **discovery pipeline** (`psinv/closed_form/` + `psinv/oracle/`)
  decides whether a candidate is a real pseudo-involution and
  whether it has a recognisable closed form. The runner just calls
  these in a loop.
- The **fast recursion** (`psinv/representation/fast_recursion.py`)
  makes the per-candidate cost cheap enough that a sustained-loop
  runner is practical (~10 ms per candidate at $N = 22$).
- The **B-sequence checker** (`psinv/representation/b_sequence.py`)
  is the complementary direction: given a *specific* candidate
  b-sequence, decide whether it's pseudo-involutory. The runner
  *generates* candidates and pipes them through; the checker
  *verifies* one a user supplied.

## What this is — and isn't

This is **not** an "AI that discovers theorems on its own." Real
AI-for-mathematics systems (FunSearch, AlphaProof, LLM-driven theorem
provers) live at a different layer of abstraction and are
multi-month research projects in their own right.

This **is** an autonomous-research-runner that automates the
parameter-sampling + verification + closed-form recognition loop that
a Riordan researcher would otherwise do by hand. Over hours-to-days
of wall clock, it builds up a database of discoveries with closed
forms that a human can then study for patterns — exactly the workflow
that produced the headline infinite-family theorem in this project.
