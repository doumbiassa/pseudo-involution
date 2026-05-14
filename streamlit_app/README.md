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

### Local LAN sharing

```bash
streamlit run streamlit_app/app.py --server.address 0.0.0.0
```

Collaborators on the same network can then hit
`http://your-machine.local:8501`.

### Public hosting on Streamlit Community Cloud (free tier)

The repo already ships with the deployment config:

- [`requirements.txt`](../requirements.txt) — pip dependencies + the
  local `psinv` package (via `-e .`).
- [`.streamlit/config.toml`](../.streamlit/config.toml) — UI theme and
  server-size knobs.
- [`.streamlit/secrets.toml.example`](../.streamlit/secrets.toml.example) —
  template (no secrets currently required).

**To deploy**:

1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign
   in with your GitHub account.
2. Click "New app" and select this repository
   (`drdixon24/pseudo-involution-discovery`).
3. **App file path**: `streamlit_app/app.py`
4. **Branch**: `main`
5. Click "Deploy". Streamlit Cloud builds the environment from
   `requirements.txt` (~3–5 minutes the first time) and serves the
   app at a URL like
   `https://drdixon24-pseudo-involution-discovery.streamlit.app`.
6. Whenever you push a commit to `main`, the app auto-redeploys.

**Note on private repos.** The free Streamlit Community Cloud tier
supports public repos. Private-repo deployment requires Streamlit Pro
or making the repo public. For research distribution that's fine; if
you need to keep it private, the LAN sharing path above is the
no-cost alternative.
