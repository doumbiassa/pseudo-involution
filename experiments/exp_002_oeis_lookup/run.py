"""
Phase 1.5 — OEIS validation of the grid-search hits.

For each unique integer-g leftmost column found by exp_001, query OEIS
and record the top match (if any). This is what turns "valid pseudo-
involutions" into "candidate combinatorial sequences" for the paper.

Sequences are queried twice: once at full length (9 terms), once at
6 terms. Long queries are picky about exact coefficient agreement;
short queries find broader matches but more false positives.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from psinv.search.oeis import lookup

EXP_DIR = Path(__file__).parent
PHASE1_PATH = EXP_DIR.parent / "exp_001_baseline_grid" / "results.json"


def main() -> None:
    data = json.loads(PHASE1_PATH.read_text())
    sequences = data["unique_integer_g"]
    print(f"Querying OEIS for {len(sequences)} unique integer-g sequences ...\n")

    matches_full: list[dict] = []
    matches_short_only: list[dict] = []
    misses: list[tuple] = []
    skipped_trivial: list[tuple] = []

    start = time.time()
    for idx, entry in enumerate(sequences, 1):
        seq = tuple(int(c) for c in entry["leftmost_g"])
        # Skip the all-zero-after-1 case (it's the identity Riordan array).
        if seq[0] == 1 and all(v == 0 for v in seq[1:]):
            skipped_trivial.append(seq)
            continue

        full_hits = lookup(seq) or []
        short_seq = seq[: min(6, len(seq))]
        short_hits = lookup(short_seq) if short_seq != seq else full_hits
        short_hits = short_hits or []

        record = {
            "leftmost_g": list(seq),
            "even_params": entry["first_witness"]["even_params"],
            "odd_h": entry["first_witness"]["odd_h"],
            "full_match": full_hits[0] if full_hits else None,
            "short_match": short_hits[0] if short_hits else None,
            "short_match_count": len(short_hits),
            "full_match_count": len(full_hits),
        }
        if full_hits:
            matches_full.append(record)
            top = full_hits[0]
            print(f"  [{idx:2d}/{len(sequences)}]  {top['id']}  full match  -- {top['name'][:64]}")
        elif short_hits:
            matches_short_only.append(record)
            top = short_hits[0]
            print(f"  [{idx:2d}/{len(sequences)}]  {top['id']}  short-prefix match  -- {top['name'][:60]}")
        else:
            misses.append(seq)
            print(f"  [{idx:2d}/{len(sequences)}]  no OEIS match for {seq}")

    elapsed = time.time() - start

    print()
    print(f"Done in {elapsed:.1f}s")
    print(f"  full-length OEIS matches:   {len(matches_full):3d}")
    print(f"  short-prefix only matches:  {len(matches_short_only):3d}")
    print(f"  no match:                   {len(misses):3d}")
    print(f"  trivial (g=1) skipped:      {len(skipped_trivial):3d}")

    output = {
        "queried": len(sequences),
        "elapsed_seconds": round(elapsed, 2),
        "stats": {
            "full_match": len(matches_full),
            "short_only_match": len(matches_short_only),
            "miss": len(misses),
            "skipped_trivial": len(skipped_trivial),
        },
        "full_match": matches_full,
        "short_only_match": matches_short_only,
        "misses": [list(s) for s in misses],
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(output, indent=2, default=str))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
