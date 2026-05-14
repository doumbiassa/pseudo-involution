# Deploy the Streamlit UI to a private Hugging Face Space

This is the recommended deployment path for a team-only UI: free,
no credit card, the URL is private and you control who has access.

## One-time setup (~10 min)

### 1. Create a Hugging Face account

Go to [huggingface.co/join](https://huggingface.co/join) and sign up
(use your professional email if you'd like the team to recognise the
account). Confirm the email.

### 2. Create a Private Space

1. Click your avatar (top-right) → **"+ New Space"**.
2. **Owner**: your username (or an organisation if you've already
   created one for the lab).
3. **Space name**: `pseudo-involution-discovery` (or any slug — this
   becomes part of the URL).
4. **License**: pick whatever fits — `mit` is a safe default for
   research code; if this is unpublished work pick `other`.
5. **SDK**: **Streamlit**.
6. **Hardware**: free tier (`CPU basic`) is plenty.
7. **Space visibility**: **Private**.
8. Click **Create Space**.

Hugging Face will create an empty Space and show you a `git clone`
URL like:

```
https://huggingface.co/spaces/<your-username>/pseudo-involution-discovery
```

Copy this URL.

### 3. Authenticate the Hugging Face git remote

In a terminal:

```bash
pip install --upgrade huggingface_hub          # if not already installed
huggingface-cli login
```

Paste an access token from
[huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
(create one with "write" permission). This lets git push to your
Space without prompting for a password every time.

### 4. Push the repo to the Space

From the project root (`~/Documents/pseudo-involutions-ml`):

```bash
git remote add huggingface https://huggingface.co/spaces/<your-username>/pseudo-involution-discovery
git push huggingface ml-pipeline:main
```

Replace `<your-username>` with your actual HF username. After the
push, the Space starts building automatically.

**The build takes ~5 minutes** — HF Spaces installs everything from
`requirements.txt`, sees the `app_file: streamlit_app/app.py` in the
README front-matter, and launches the app.

### 5. Watch the build (optional)

Visit your Space URL in a browser:

```
https://huggingface.co/spaces/<your-username>/pseudo-involution-discovery
```

You'll see a **"Building"** badge. Click **"Logs"** to watch the
install. When it finishes you'll see the live app.

### 6. Invite the team

In the Space, **Settings** → **Share Access** (you may need
**Settings → Members** depending on UI version). Add each team
member by their Hugging Face username. They'll get an invitation
email and immediately have access to the Space.

The Space URL is the team's URL. Bookmark it and share it.

## Updating the app after the initial deploy

Every time you push to the `huggingface` remote, the Space
rebuilds:

```bash
git push huggingface ml-pipeline:main
```

If you make changes to the code locally, commit them first to your
working branch (`ml-pipeline`), then push to both remotes:

```bash
git push origin ml-pipeline                       # to GitHub (private)
git push huggingface ml-pipeline:main             # to HF Space (private)
```

## Troubleshooting

### "Build failed: pip can't resolve `-e .`"

If you see this in the HF build logs, change `requirements.txt`'s
last line from `-e .` to a regular install:

```text
# requirements.txt (last line)
.
```

(That installs the local package directly without editable mode.)
Re-push.

### "App imports fail with `ModuleNotFoundError: psinv`"

This means the `-e .` install didn't pick up the package. Solutions:

1. Verify `pyproject.toml` is in the repo root.
2. As a workaround, add to the top of `streamlit_app/app.py`:
   ```python
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
   ```

### "Build OOMs (out of memory)"

The free HF tier is 16 GB RAM, which is generous. If you ever hit
this it would be because of a runaway symbolic computation. The
Verifier and Closed-Form Search pages cap input length; if you need
larger limits, edit the page files.

## Cost & limits (as of 2026)

- **Free tier**: unlimited private Spaces, 16 GB RAM, 2 vCPU. Spaces
  go to sleep after periods of no traffic and wake on next request
  (~5 s cold start). For team-internal use this is fine.
- **Upgrade if needed**: paid CPU/GPU tiers exist if cold-starts or
  resource limits become a real problem; the free tier is plenty for
  this app.
