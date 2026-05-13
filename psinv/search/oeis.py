"""
OEIS lookup for integer sequences discovered during the search.

The OEIS API documented at https://oeis.org/hints.html accepts a
comma-separated list of terms via the ``q`` parameter and returns
JSON when ``fmt=json``. We cache responses on disk so repeated runs
of the search do not hammer the public API, and we sleep briefly
between fresh requests to stay polite.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Sequence

import requests

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "oeis_cache"
USER_AGENT = "psinv-research/0.0.1 (academic; Riordan pseudo-involution discovery)"
SEARCH_URL = "https://oeis.org/search"
DEFAULT_SLEEP = 1.0


def _format_query(seq: Sequence) -> str:
    """Render a sequence as the comma-separated form OEIS expects."""
    out = []
    for v in seq:
        iv = int(v)
        if iv != v:
            raise ValueError(f"OEIS lookup only supports integer sequences, got {v!r}")
        out.append(str(iv))
    return ",".join(out)


def _cache_path(query: str) -> Path:
    h = hashlib.sha1(query.encode()).hexdigest()[:16]
    return CACHE_DIR / f"{h}.json"


def _data_starts_with(data: str, prefix: Sequence) -> bool:
    """Check whether the comma-separated OEIS `data` field begins with `prefix`."""
    if not data:
        return False
    try:
        oeis_terms = [int(x.strip()) for x in data.split(",") if x.strip()]
    except ValueError:
        return False
    if len(oeis_terms) < len(prefix):
        return False
    return all(oeis_terms[i] == int(prefix[i]) for i in range(len(prefix)))


def lookup(
    seq: Sequence,
    *,
    sleep: float = DEFAULT_SLEEP,
    max_results: int = 5,
    timeout: float = 30.0,
    require_prefix: bool = False,
) -> list[dict] | None:
    """
    Look up an integer sequence in OEIS. Returns None when the API
    reports no match, otherwise a list of up to `max_results` entries
    with keys ``id``, ``name``, ``data``.

    With ``require_prefix=True``, only entries whose data field begins
    with `seq` are kept; this filters out OEIS's permissive substring
    matching, which would otherwise yield false positives on sparse
    sequences. Caches the unfiltered result in
    ``data/oeis_cache/<sha1>.json``.
    """
    query = _format_query(seq)
    cp = _cache_path(query)
    if cp.exists():
        result = json.loads(cp.read_text())
        if require_prefix and result:
            result = [r for r in result if _data_starts_with(r.get("data", ""), seq)]
            if not result:
                return None
        return result

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    time.sleep(sleep)
    resp = requests.get(
        SEARCH_URL,
        params={"q": query, "fmt": "json"},
        headers={"User-Agent": USER_AGENT},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    # OEIS returns either a top-level list of matches, or a dict with
    # 'results'. Handle both.
    if isinstance(payload, list):
        raw_results = payload
    elif isinstance(payload, dict):
        raw_results = payload.get("results") or []
    else:
        raw_results = []
    if not raw_results:
        result: list[dict] | None = None
    else:
        result = []
        for r in raw_results[:max_results]:
            num = r.get("number", 0)
            result.append({
                "id": f"A{num:06d}",
                "name": r.get("name", ""),
                "data": (r.get("data") or "")[:200],
            })
    cp.write_text(json.dumps(result, indent=2))
    if require_prefix and result:
        result = [r for r in result if _data_starts_with(r.get("data", ""), seq)]
        if not result:
            return None
    return result


def lookup_full(
    oeis_id: str,
    *,
    sleep: float = DEFAULT_SLEEP,
    timeout: float = 30.0,
) -> dict | None:
    """
    Fetch the full OEIS entry for a specific id (e.g. 'A000108').

    Unlike `lookup`, this hits the direct ``/<id>.json`` endpoint and
    returns the full record, including `formula`, `name`, `data`,
    `offset`, `comment`, `xref`, `keyword`, and any other fields OEIS
    provides. The result is cached on disk.

    Returns None on 404.
    """
    if not oeis_id.startswith("A"):
        raise ValueError(f"OEIS id must start with 'A', got {oeis_id!r}")
    cp = CACHE_DIR / f"full_{oeis_id}.json"
    if cp.exists():
        return json.loads(cp.read_text())

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    time.sleep(sleep)
    resp = requests.get(
        SEARCH_URL,
        params={"q": f"id:{oeis_id}", "fmt": "json"},
        headers={"User-Agent": USER_AGENT},
        timeout=timeout,
    )
    resp.raise_for_status()
    payload = resp.json()
    if isinstance(payload, list):
        payload = payload[0] if payload else None
    elif isinstance(payload, dict):
        results = payload.get("results") or []
        payload = results[0] if results else None
    cp.write_text(json.dumps(payload, indent=2) if payload is not None else "null")
    return payload


def lookup_all(
    sequences: Sequence[Sequence],
    *,
    sleep: float = DEFAULT_SLEEP,
    skip_trivial: bool = True,
) -> dict:
    """
    Look up many sequences. Returns ``{tuple(seq): result_or_None}``.

    With ``skip_trivial=True`` we skip the all-zeros-after-leading-1
    sequence (matches the identity Riordan array, A000007 / A000004
    plus a 1) since it is not a discovery.
    """
    out: dict = {}
    for seq in sequences:
        seq_t = tuple(int(v) for v in seq)
        if skip_trivial and seq_t[0] == 1 and all(v == 0 for v in seq_t[1:]):
            out[seq_t] = "trivial-skipped"
            continue
        try:
            out[seq_t] = lookup(seq_t, sleep=sleep)
        except Exception as e:  # noqa: BLE001 -- robust to network blips
            out[seq_t] = {"error": str(e)}
    return out
