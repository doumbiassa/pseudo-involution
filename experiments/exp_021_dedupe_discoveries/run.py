"""
Combine all discovery runs into a single canonical artifact.

Sources:
  exp_005  -- 120 unique sequences from the original 5x5x5x5 c-grid
              (small grid {-1..2}^5 plus the +/-2 augment)
  exp_012  -- 135 unique sequences from the GBM-filtered wider grid
              ({-3..3}^5 with single GBM)
  exp_020  -- 216 unique sequences from the GBM-ensemble run
              ({-3..3}^5 with 5-model ensemble)

Plus all OEIS prefix-match results from:
  exp_004  -- OEIS validation of exp_005's discoveries
  exp_013  -- OEIS validation of exp_012's discoveries
  exp_020  -- OEIS validation of ensemble's discoveries

Outputs:
  data/discoveries/all_discoveries.json    -- canonical, deduplicated
  notes/all_discoveries.md                 -- human-readable handoff
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
OUT_JSON = ROOT / "data" / "discoveries" / "all_discoveries.json"
OUT_MD = ROOT / "notes" / "all_discoveries.md"


def load_exp_005():
    """exp_005 / discovered_pseudo_involutions.md grew from
    data/discoveries/discoveries.json (120 entries, with full coeffs)."""
    p = ROOT / "data" / "discoveries" / "discoveries.json"
    if not p.exists():
        return []
    data = json.loads(p.read_text())
    out = []
    for entry in data.get("matched", []) + data.get("novel", []):
        leftmost = tuple(int(c) for c in entry["leftmost_g"])
        out.append({
            "leftmost_g": leftmost,
            "params": entry["params"],
            "source": "exp_005",
            "g_coeffs": entry.get("g_coeffs"),
            "f_coeffs": entry.get("f_coeffs"),
        })
    return out


def load_exp_012():
    """exp_012 saved unique_sequences.json (135 sequences, no params)."""
    p = ROOT / "experiments" / "exp_012_gbm_wider_sweep" / "unique_sequences.json"
    if not p.exists():
        return []
    seqs = json.loads(p.read_text())
    return [{"leftmost_g": tuple(int(c) for c in s),
             "params": None,
             "source": "exp_012"}
            for s in seqs]


def load_exp_020():
    """exp_020 saved full hit records with params."""
    p = ROOT / "experiments" / "exp_020_ensemble_oeis" / "results.json"
    if not p.exists():
        return []
    data = json.loads(p.read_text())
    out = []
    for entry in data.get("matched", []):
        out.append({
            "leftmost_g": tuple(int(c) for c in entry["leftmost_g"]),
            "params": entry.get("params"),
            "source": "exp_020",
            "score": entry.get("score"),
        })
    for seq in data.get("novel", []):
        out.append({
            "leftmost_g": tuple(int(c) for c in seq),
            "params": None,
            "source": "exp_020",
        })
    return out


def load_oeis_hits():
    """Aggregate OEIS-match information across runs."""
    hits: dict[tuple, dict] = {}   # leftmost -> {oeis_id, name, witness, source}
    sources = [
        ("exp_004", ROOT / "experiments/exp_004_oeis_validation_v2/results.json"),
        ("exp_013", ROOT / "experiments/exp_013_gbm_wider_oeis/results.json"),
        ("exp_020", ROOT / "experiments/exp_020_ensemble_oeis/results.json"),
    ]
    for src, p in sources:
        if not p.exists():
            continue
        data = json.loads(p.read_text())
        # exp_004 stored matches in 'by_oeis_id' with leftmost_g in witnesses
        for oid, info in data.get("by_oeis_id", {}).items():
            for w in info.get("witnesses", []):
                if isinstance(w, dict):
                    leftmost = tuple(int(c) for c in w["leftmost_g"])
                else:
                    leftmost = tuple(int(c) for c in w)
                hits.setdefault(leftmost, {
                    "oeis_id": oid,
                    "oeis_name": info["name"],
                    "first_seen": src,
                })
    return hits


def main() -> None:
    print("Loading sources ...")
    exp_005 = load_exp_005()
    exp_012 = load_exp_012()
    exp_020 = load_exp_020()
    oeis_hits = load_oeis_hits()
    print(f"  exp_005: {len(exp_005)} entries")
    print(f"  exp_012: {len(exp_012)} entries")
    print(f"  exp_020: {len(exp_020)} entries")
    print(f"  OEIS hits across all runs: {len(oeis_hits)} unique sequences "
          f"matched, {len({h['oeis_id'] for h in oeis_hits.values()})} distinct OEIS ids")

    # Deduplicate by leftmost_g, keeping the first occurrence and tracking sources.
    canon: dict[tuple, dict] = {}
    sources_per_seq: dict[tuple, list[str]] = defaultdict(list)
    for entry in exp_005 + exp_012 + exp_020:
        leftmost = entry["leftmost_g"]
        sources_per_seq[leftmost].append(entry["source"])
        if leftmost not in canon:
            canon[leftmost] = entry

    # Skip the trivial all-zero-after-1 sequence.
    trivial = (1,) + (0,) * (len(next(iter(canon))) - 1) if canon else None
    if trivial in canon:
        canon.pop(trivial)
        sources_per_seq.pop(trivial, None)

    print(f"\nDeduplicated unique sequences: {len(canon)}")

    # Annotate with OEIS info
    matched_count = 0
    novel_count = 0
    for leftmost, entry in canon.items():
        entry["sources"] = sorted(set(sources_per_seq[leftmost]))
        if leftmost in oeis_hits:
            entry["oeis"] = oeis_hits[leftmost]
            matched_count += 1
        else:
            novel_count += 1
    print(f"  OEIS-prefix-matched: {matched_count}")
    print(f"  candidate-novel:     {novel_count}")

    # ---- write JSON ----
    output = {
        "summary": {
            "total_unique_sequences": len(canon),
            "oeis_matched": matched_count,
            "candidate_novel": novel_count,
            "distinct_oeis_ids": len({h["oeis_id"] for h in oeis_hits.values()}),
            "sources": {
                "exp_005": len(exp_005),
                "exp_012": len(exp_012),
                "exp_020": len(exp_020),
            },
        },
        "discoveries": [
            {
                "leftmost_g": list(leftmost),
                "sources": entry["sources"],
                "first_witness_params": entry.get("params"),
                "oeis_match": entry.get("oeis"),
            }
            for leftmost, entry in canon.items()
        ],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(output, indent=2, default=str))
    print(f"\nWrote {OUT_JSON} ({len(canon)} entries)")

    # ---- write Markdown ----
    matched = [(l, e) for l, e in canon.items() if "oeis" in e]
    novel = [(l, e) for l, e in canon.items() if "oeis" not in e]
    matched.sort(key=lambda kv: kv[1]["oeis"]["oeis_id"])

    lines = []
    lines.append("# Canonical list of verified pseudo-involutions discovered")
    lines.append("")
    lines.append("All entries below are integer-coefficient leftmost columns of")
    lines.append("Riordan pseudo-involutions $(g, f)$ that pass the symbolic")
    lines.append("oracle $\\Phi(\\Phi(z)) = z$ and $g(z) g(-f(z)) = 1$ at order 8 or 10.")
    lines.append("")
    lines.append(f"## Summary")
    lines.append("")
    lines.append(f"- **Total unique sequences:** {len(canon)}")
    lines.append(f"- **OEIS prefix-matched (8 leading terms):** {matched_count}")
    lines.append(f"- **Candidate-novel (no OEIS prefix match):** {novel_count}")
    lines.append(f"- **Distinct OEIS IDs covered:** {len({h['oeis_id'] for h in oeis_hits.values()})}")
    lines.append(f"- **Sources:** exp_005 ({len(exp_005)}) + exp_012 ({len(exp_012)}) + exp_020 ({len(exp_020)})")
    lines.append("")
    lines.append("## Group A --- OEIS prefix matches")
    lines.append("")
    lines.append("| OEIS id | leading 8 coefficients | source(s) | first witness $(b_2, b_4, c_1, c_3, c_5)$ |")
    lines.append("|---|---|---|---|")
    for leftmost, entry in matched:
        oid = entry["oeis"]["oeis_id"]
        srcs = ", ".join(entry["sources"])
        params = entry.get("params") or "(not recorded)"
        if isinstance(params, dict):
            params = (params.get("b_2", 0), params.get("b_4", 0),
                      params.get("c_1", 0), params.get("c_3", 0),
                      params.get("c_5", 0))
        leading = list(leftmost[:8])
        lines.append(f"| {oid} | {leading} | {srcs} | {params} |")
    lines.append("")
    lines.append(f"## Group B --- {len(novel)} candidate-novel sequences")
    lines.append("")
    lines.append("Each is a verified pseudo-involution leftmost column whose first")
    lines.append("8 coefficients do not appear at the start of any OEIS entry as of")
    lines.append("the project lookup date (2026-05-08). These are candidates for new")
    lines.append("OEIS submissions pending combinatorial identification.")
    lines.append("")
    lines.append("(Full list of " + str(len(novel)) + " sequences, sorted by leading absolute value:)")
    lines.append("")
    novel.sort(key=lambda kv: tuple(abs(c) for c in kv[0]))
    for i, (leftmost, entry) in enumerate(novel, 1):
        srcs = ", ".join(entry["sources"])
        leading = list(leftmost)
        lines.append(f"{i:3d}. `{leading}`  [sources: {srcs}]")
    lines.append("")
    OUT_MD.write_text("\n".join(lines))
    print(f"Wrote {OUT_MD} ({len(canon)} entries)")


if __name__ == "__main__":
    main()
