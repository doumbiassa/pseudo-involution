"""
Export the verified pseudo-involutions from exp_003 in human-readable form.

Combines:
  - exp_003 grid results (121 unique integer-g leftmost columns + witnesses)
  - exp_004 OEIS prefix-match validation (6 matched, 114 novel)

Produces:
  - notes/discovered_pseudo_involutions.md  -- the printable handoff for
    Dr. Davenport, sectioned by OEIS status, with parameters and the
    first 11 g and f coefficients of each.
  - data/discoveries/discoveries.json       -- the same data in
    machine-readable form, for follow-up scripts.
"""
from __future__ import annotations

import json
import sympy as sp
from pathlib import Path

from psinv import make_pseudo_involution

ROOT = Path(__file__).resolve().parents[2]
EXP_DIR = Path(__file__).parent
PHASE3_PATH = ROOT / "experiments/exp_003_c_param_grid/results.json"
PHASE4_PATH = ROOT / "experiments/exp_004_oeis_validation_v2/results.json"
OUT_MD = ROOT / "notes/discovered_pseudo_involutions.md"
OUT_JSON = ROOT / "data/discoveries/discoveries.json"

z = sp.Symbol("z")


def _coeffs(expr, N):
    poly = sp.expand(expr)
    return [str(sp.simplify(poly.coeff(z, k))) for k in range(N + 1)]


def main() -> None:
    grid = json.loads(PHASE3_PATH.read_text())
    oeis = json.loads(PHASE4_PATH.read_text())

    # Build a map  leftmost_tuple  ->  {oeis_id, oeis_name}  for matched sequences.
    matched: dict = {}
    for oid, info in oeis.get("by_oeis_id", {}).items():
        for w in info.get("witnesses", []):
            key = tuple(int(c) for c in w["leftmost_g"])
            matched[key] = {"id": oid, "name": info.get("name", "")}

    discoveries: list[dict] = []
    for entry in grid["unique_integer_g"]:
        leftmost = tuple(int(c) for c in entry["leftmost_g"])
        if leftmost[0] == 1 and all(v == 0 for v in leftmost[1:]):
            continue  # the trivial g = 1
        even = entry["first_witness"]["even_params"]
        b2 = int(even.get("2", 0))
        b4 = int(even.get("4", 0))
        odd_c = [int(c) for c in entry["first_witness"]["odd_c"]]
        c1, c3, c5 = (odd_c + [0, 0, 0])[:3]
        # Re-build (g, f) so we have the full f polynomial for the report.
        g, f = make_pseudo_involution(
            {2: b2, 4: b4}, N=10, odd_c_values=(c1, c3, c5),
        )
        category = matched.get(leftmost)
        discoveries.append({
            "leftmost_g": list(leftmost),
            "params": {"b_2": b2, "b_4": b4, "c_1": c1, "c_3": c3, "c_5": c5},
            "g_coeffs": _coeffs(g, 10),
            "f_coeffs": _coeffs(f, 10),
            "oeis": category,
        })

    # Stable order: matched first, then novel.
    matched_list = [d for d in discoveries if d["oeis"]]
    novel_list = [d for d in discoveries if not d["oeis"]]

    # ---------- Markdown report ----------
    lines = []
    lines.append("# Verified pseudo-involutions found in the c-parameterised grid")
    lines.append("")
    lines.append("All entries below pass the symbolic pseudo-involution check at order 10")
    lines.append("(Theorem 3.2 of the paper). Each row records the parameter values used to")
    lines.append("generate it, the leading 11 coefficients of `g`, and the leading 11")
    lines.append("coefficients of `f`. The Riordan array is `(g, f)`; the leftmost matrix")
    lines.append("column is the listed `g_coeffs`.")
    lines.append("")
    lines.append("Search grid:")
    lines.append("    even (b_2, b_4)        in {-1, 0, 1, 2}")
    lines.append("    odd  (c_1, c_3, c_5)   in {-1, 0, 1, 2}")
    lines.append("    truncation order N = 10")
    lines.append("")
    lines.append(f"Total verified pseudo-involutions with integer `g`: {len(discoveries)}")
    lines.append(f"  with prefix match in OEIS (8 leading terms): {len(matched_list)}")
    lines.append(f"  with no OEIS prefix match (novel candidates): {len(novel_list)}")
    lines.append("")
    lines.append("**On the word \"new\".** A sequence in the *novel* group has its first 8")
    lines.append("coefficients not appearing as the leading prefix of any OEIS entry as of")
    lines.append("the 2026-05-08 lookup. These could be:")
    lines.append("")
    lines.append("  (a) genuinely new combinatorial sequences worth submitting to OEIS;")
    lines.append("  (b) existing OEIS sequences whose published version starts at a")
    lines.append("      different offset and so is not picked up by prefix matching;")
    lines.append("  (c) specific instances of a multi-parameter family already in OEIS.")
    lines.append("")
    lines.append("The pseudo-involution itself, `(g, f)` with the listed coefficients,")
    lines.append("is in every case a verified element of the corrected Riordan group")
    lines.append("multi-parameter family (see Corollary in `notes/handoff_for_davenport.md`).")
    lines.append("")

    # Matched
    lines.append("## Group A — connections to existing OEIS entries")
    lines.append("")
    for d in matched_list:
        oeis_info = d["oeis"]
        lines.append(f"### {oeis_info['id']} — {oeis_info['name'][:200]}")
        lines.append("")
        p = d["params"]
        lines.append(f"Parameters: `b_2 = {p['b_2']}`, `b_4 = {p['b_4']}`, "
                     f"`c_1 = {p['c_1']}`, `c_3 = {p['c_3']}`, `c_5 = {p['c_5']}`")
        lines.append("")
        lines.append("g coefficients (leftmost column of the Riordan array):")
        lines.append(f"    {', '.join(d['g_coeffs'])}")
        lines.append("")
        lines.append("f coefficients (Riordan multiplier):")
        lines.append(f"    {', '.join(d['f_coeffs'])}")
        lines.append("")

    # Novel
    lines.append("")
    lines.append(f"## Group B — {len(novel_list)} candidates with no OEIS prefix match")
    lines.append("")
    lines.append("Each `(g, f)` below is verified to satisfy")
    lines.append("`g(z) g(-f(z)) = 1` and `Phi(Phi(z)) = z` to order 10, where `Phi(z) = f(-z)`.")
    lines.append("")
    for i, d in enumerate(novel_list, 1):
        p = d["params"]
        lines.append(f"### B.{i:03d}.   `b_2 = {p['b_2']}`, `b_4 = {p['b_4']}`, "
                     f"`c_1 = {p['c_1']}`, `c_3 = {p['c_3']}`, `c_5 = {p['c_5']}`")
        lines.append("")
        lines.append(f"  g: `{', '.join(d['g_coeffs'])}`")
        lines.append(f"  f: `{', '.join(d['f_coeffs'])}`")
        lines.append("")

    OUT_MD.write_text("\n".join(lines))
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "summary": {
            "verified_pseudo_involutions_with_integer_g": len(discoveries),
            "with_oeis_prefix_match": len(matched_list),
            "novel_no_match": len(novel_list),
        },
        "matched": matched_list,
        "novel": novel_list,
    }, indent=2, default=str))

    print(f"Wrote {OUT_MD} ({len(discoveries)} entries)")
    print(f"Wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
