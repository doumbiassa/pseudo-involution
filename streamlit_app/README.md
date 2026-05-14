# Pseudo-involution discovery explorer

A Streamlit app for browsing the pseudo-involution discoveries
produced by the ML pipeline. Designed for the Riordan community
(mathematicians, not coders).

## Run locally

From the project root:

```bash
pip install -e .[ui]
streamlit run streamlit_app/app.py
```

A browser tab opens at `http://localhost:8501`.

## Pages

- **Home** — overview and counts.
- **Discoveries** — sortable / filterable table of every verified
  pseudo-involution leftmost column. Each row links to OEIS.
- **Families** — explore the 25 parametric pseudo-involution families.
  Rendered in LaTeX; substitute any integer value of the parameter
  `a` to specialise the family on the fly.
- **Verifier** — paste a candidate `(g, f)` pair. The symbolic oracle
  checks both pseudo-involution identities and tells you exactly
  which one (if any) fails.
- **LaTeX export** — copy any family or discovery as a ready-to-paste
  `theorem` environment for your paper.

## Sharing

For local sharing on a LAN, run with `--server.address 0.0.0.0` and
collaborators can hit `http://your-machine.local:8501`.

For public hosting, Streamlit Community Cloud (free tier) accepts a
GitHub repo URL and serves the app at a stable URL with no Docker
or container setup required.
