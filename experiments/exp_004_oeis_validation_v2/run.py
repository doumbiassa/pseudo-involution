"""
Phase 1.7 — OEIS validation of the c-parameterisation grid (exp_003).

Uses the prefix-match filter so we only count entries whose OEIS data
*starts* with our sequence. This rejects the substring-coincidence
matches that dominated exp_002.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from psinv.search.oeis import lookup

EXP_DIR = Path(__file__).parent
PHASE_PATH = EXP_DIR.parent / "exp_003_c_param_grid" / "results.json"
PREFIX_TERMS = 8  # require this many leading terms to agree


def main() -> None:
    data = json.loads(PHASE_PATH.read_text())
    sequences = data["unique_integer_g"]
    print(f"Querying OEIS (prefix mode, >={PREFIX_TERMS} leading terms) "
          f"for {len(sequences)} unique integer-g sequences ...\n")

    prefix_matches: list[dict] = []
    novel: list[dict] = []
    skipped_trivial: list[tuple] = []

    start = time.time()
    for idx, entry in enumerate(sequences, 1):
        seq = tuple(int(c) for c in entry["leftmost_g"])
        if seq[0] == 1 and all(v == 0 for v in seq[1:]):
            skipped_trivial.append(seq)
            continue
        # Use enough leading terms that random matches are rare.
        prefix = seq[:PREFIX_TERMS]
        try:
            hits = lookup(prefix, require_prefix=True)
        except Exception as e:  # noqa: BLE001
            hits = None
            print(f"  [{idx:3d}/{len(sequences)}]  ERROR  {seq}: {e}")
            continue

        record = {
            "leftmost_g": list(seq),
            "even_params": entry["first_witness"]["even_params"],
            "odd_c": entry["first_witness"]["odd_c"],
            "first_f": entry["first_witness"]["first_f"],
            "matches": hits,
        }
        if hits:
            prefix_matches.append(record)
            top = hits[0]
            print(f"  [{idx:3d}/{len(sequences)}]  PREFIX  {top['id']}  --  "
                  f"{top['name'][:60]}")
        else:
            novel.append(record)

    elapsed = time.time() - start

    # Group prefix-matches by OEIS id
    by_oeis: dict = {}
    for m in prefix_matches:
        for hit in m["matches"]:
            by_oeis.setdefault(hit["id"], []).append(m)

    print()
    print(f"Done in {elapsed:.1f}s")
    print(f"  prefix matches:  {len(prefix_matches):4d}")
    print(f"  novel (no match):{len(novel):4d}")
    print(f"  trivial skipped: {len(skipped_trivial):4d}")
    print(f"  distinct OEIS ids matched: {len(by_oeis)}")
    print()
    print("OEIS ids that prefix-match at least one of our sequences:")
    for oid, mlist in sorted(by_oeis.items(), key=lambda x: -len(x[1])):
        name = mlist[0]["matches"][0]["name"][:80]
        print(f"  {oid}  ({len(mlist):2d} of our sequences)  -- {name}")

    output = {
        "queried": len(sequences),
        "prefix_terms": PREFIX_TERMS,
        "elapsed_seconds": round(elapsed, 2),
        "stats": {
            "prefix_matches": len(prefix_matches),
            "novel_no_match": len(novel),
            "trivial_skipped": len(skipped_trivial),
            "distinct_oeis_ids": len(by_oeis),
        },
        "by_oeis_id": {
            oid: {
                "name": mlist[0]["matches"][0]["name"],
                "count": len(mlist),
                "witnesses": [
                    {
                        "leftmost_g": m["leftmost_g"],
                        "even_params": m["even_params"],
                        "odd_c": m["odd_c"],
                    }
                    for m in mlist[:5]  # cap witnesses per id
                ],
            }
            for oid, mlist in sorted(by_oeis.items(), key=lambda x: -len(x[1]))
        },
        "novel": novel[:30],  # cap for size
        "novel_total_count": len(novel),
    }
    out_path = EXP_DIR / "results.json"
    out_path.write_text(json.dumps(output, indent=2, default=str))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    main()
