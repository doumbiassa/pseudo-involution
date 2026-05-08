"""
OEIS prefix-match validation of the 135 unique GBM-top sequences from
the wider sweep (exp_012). Uses 8-leading-term prefix to suppress
substring coincidences.

Outputs:
  results.json          summary stats + matched sequences
  novel_sequences.json  the verified-pseudo-involution sequences with
                        no OEIS prefix match (candidates for new entries)
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from psinv.search.oeis import lookup

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
SEQ_PATH = ROOT / "experiments" / "exp_012_gbm_wider_sweep" / "unique_sequences.json"
PREFIX_TERMS = 8


def main() -> None:
    sequences = json.loads(SEQ_PATH.read_text())
    print(f"Querying OEIS (prefix mode, >={PREFIX_TERMS} leading terms) "
          f"for {len(sequences)} unique GBM-top sequences ...\n")

    matched: list[dict] = []
    novel: list[list] = []
    skipped_trivial: list = []

    start = time.time()
    for idx, seq in enumerate(sequences, 1):
        seq_t = tuple(seq)
        if seq_t[0] == 1 and all(v == 0 for v in seq_t[1:]):
            skipped_trivial.append(seq_t)
            continue
        prefix = seq_t[:PREFIX_TERMS]
        try:
            hits = lookup(prefix, require_prefix=True)
        except Exception as e:  # noqa: BLE001
            print(f"  [{idx:3d}/{len(sequences)}]  ERROR: {e}")
            continue
        if hits:
            top = hits[0]
            matched.append({
                "leftmost_g": list(seq_t),
                "matches": hits[:3],
            })
            print(f"  [{idx:3d}/{len(sequences)}]  {top['id']}  --  "
                  f"{top['name'][:60]}")
        else:
            novel.append(list(seq_t))

    elapsed = time.time() - start

    by_oeis: dict = {}
    for m in matched:
        for hit in m["matches"]:
            by_oeis.setdefault(hit["id"], []).append(m)

    print()
    print(f"Done in {elapsed:.1f}s")
    print(f"  prefix-matched:   {len(matched):4d}")
    print(f"  novel candidates: {len(novel):4d}")
    print(f"  trivial skipped:  {len(skipped_trivial):4d}")
    print(f"  distinct OEIS ids: {len(by_oeis)}")

    if by_oeis:
        print("\nOEIS ids that prefix-match at least one of our sequences:")
        for oid, mlist in sorted(by_oeis.items(), key=lambda x: -len(x[1])):
            name = mlist[0]["matches"][0]["name"][:80]
            print(f"  {oid}  ({len(mlist):2d} of our sequences)  -- {name}")

    out = {
        "queried": len(sequences),
        "prefix_terms": PREFIX_TERMS,
        "elapsed_seconds": round(elapsed, 2),
        "stats": {
            "prefix_matched": len(matched),
            "novel": len(novel),
            "trivial_skipped": len(skipped_trivial),
            "distinct_oeis_ids": len(by_oeis),
        },
        "by_oeis_id": {
            oid: {
                "name": mlist[0]["matches"][0]["name"],
                "count": len(mlist),
                "witnesses": [m["leftmost_g"] for m in mlist[:5]],
            }
            for oid, mlist in sorted(by_oeis.items(), key=lambda x: -len(x[1]))
        },
        "matched_full": matched,
    }
    (EXP_DIR / "results.json").write_text(json.dumps(out, indent=2, default=str))
    (EXP_DIR / "novel_sequences.json").write_text(json.dumps(novel, indent=2))
    print(f"\nSaved to {EXP_DIR / 'results.json'}")


if __name__ == "__main__":
    main()
