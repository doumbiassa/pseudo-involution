"""
Apply closed-form recognition to all 357 unique discoveries.

For each entry in data/discoveries/all_discoveries.json:
  - If OEIS-matched: query OEIS for the full entry, parse `formula`
    field for generating function lines, attach them.
  - Always: attempt sympy guess from leading coefficients. Sympy will
    find rational GFs reliably; algebraic and transcendental GFs are
    out of reach for the simple guess and will be reported as None.

Outputs:
  data/discoveries/all_discoveries_with_gf.json     -- canonical
  notes/closed_forms.md                              -- human-readable

Sympy is slow; we cap at ~5s per sequence by limiting Padé degree.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import sympy as sp

from psinv.closed_form.oeis_extractor import extract_gf_from_oeis
from psinv.closed_form.symbolic_guess import guess_gf

ROOT = Path(__file__).resolve().parents[2]
IN_PATH = ROOT / "data" / "discoveries" / "all_discoveries.json"
OUT_JSON = ROOT / "data" / "discoveries" / "all_discoveries_with_gf.json"
OUT_MD = ROOT / "notes" / "closed_forms.md"


def main() -> None:
    data = json.loads(IN_PATH.read_text())
    discoveries = data["discoveries"]
    print(f"Loaded {len(discoveries)} unique discoveries.")

    # Group by OEIS-matched vs novel
    oeis_ids = sorted({
        d["oeis_match"]["oeis_id"] for d in discoveries
        if d.get("oeis_match") is not None
    })
    print(f"OEIS-matched discoveries: {sum(1 for d in discoveries if d.get('oeis_match'))}")
    print(f"Novel discoveries:        {sum(1 for d in discoveries if not d.get('oeis_match'))}")
    print(f"Distinct OEIS ids:        {len(oeis_ids)}")

    # Phase 1: Pull OEIS closed forms for matched discoveries
    print("\nPhase 1: extracting closed forms from OEIS entries ...")
    oeis_gfs: dict[str, dict] = {}
    for oid in oeis_ids:
        info = extract_gf_from_oeis(oid)
        oeis_gfs[oid] = info
        n_gf = len(info["gf_lines"])
        print(f"  {oid}: {n_gf} G.f. line(s) extracted")
        for line in info["gf_lines"][:2]:
            print(f"    -> {line[:100]}")

    # Phase 2: For every discovery, attempt sympy guess on leading coeffs
    print("\nPhase 2: sympy closed-form guesses on all discoveries ...")
    start = time.time()
    n_rational = 0
    n_no_fit = 0
    for i, d in enumerate(discoveries):
        coefs = d["leftmost_g"]
        # Only attempt if coefficients are all integer
        if not all(isinstance(c, int) for c in coefs):
            d["sympy_guess"] = {"rational": None, "notes": "non-integer"}
            continue
        try:
            g = guess_gf(coefs, max_denominator_degree=3)
        except Exception as e:  # noqa: BLE001
            g = {"rational": None, "confidence": 0, "degree": None,
                 "notes": f"error: {e}"}
        # Store
        d["sympy_guess"] = {
            "rational": str(sp.simplify(g["rational"])) if g["rational"] is not None else None,
            "confidence": g.get("confidence"),
            "n_validation": g.get("n_validation"),
            "degree": list(g["degree"]) if g.get("degree") else None,
            "notes": g.get("notes", ""),
        }
        if g["rational"] is not None:
            n_rational += 1
        else:
            n_no_fit += 1
        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(discoveries)} done  "
                  f"({n_rational} rational fits so far)")
    elapsed = time.time() - start
    print(f"  total: {n_rational} rational GFs, {n_no_fit} no-fit "
          f"({elapsed:.1f}s)")

    # Attach OEIS GF info to each matched discovery
    for d in discoveries:
        match = d.get("oeis_match")
        if match:
            info = oeis_gfs.get(match["oeis_id"], {})
            d["oeis_closed_form"] = {
                "oeis_id": match["oeis_id"],
                "name": info.get("name", ""),
                "gf_lines": info.get("gf_lines", []),
            }

    # Save consolidated JSON
    out = {
        "summary": data["summary"],
        "discoveries": discoveries,
        "oeis_closed_forms": oeis_gfs,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, default=str))
    print(f"\nWrote {OUT_JSON}")

    # ---- Markdown report ----
    lines: list[str] = []
    lines.append("# Closed forms for discovered pseudo-involutions")
    lines.append("")
    lines.append("This document combines closed-form generating functions extracted")
    lines.append("from OEIS for the matched discoveries, and sympy-guessed rational")
    lines.append("closed forms for the novel discoveries. The Riordan calculator at")
    lines.append("[riordancalculator.com](https://riordancalculator.com) can be used")
    lines.append("to verify any proposed (g, f) pair by computing the resulting")
    lines.append("Riordan array's leftmost column.")
    lines.append("")
    lines.append(f"## Coverage")
    lines.append("")
    lines.append(f"- Total unique discoveries: {len(discoveries)}")
    lines.append(f"- With OEIS-blessed closed form: {sum(1 for d in discoveries if d.get('oeis_closed_form'))}")
    lines.append(f"- With sympy rational fit:        {n_rational}")
    lines.append(f"- Total with some closed form:    {sum(1 for d in discoveries if d.get('oeis_closed_form') or d.get('sympy_guess', {}).get('rational'))}")
    lines.append("")
    lines.append("Novel discoveries without a rational fit may still have algebraic")
    lines.append("or transcendental closed forms (e.g., involving $\\sqrt{1-4z}$ or")
    lines.append("$\\exp$), which sympy's simple guess cannot recover. Manual")
    lines.append("inspection or specialised software (gfun in Maple) may help.")
    lines.append("")
    lines.append("## Group A — OEIS-blessed closed forms")
    lines.append("")
    for oid in oeis_ids:
        info = oeis_gfs.get(oid, {})
        name = info.get("name", "")
        gf_lines = info.get("gf_lines", [])
        # find an example witness
        witness = None
        for d in discoveries:
            match = d.get("oeis_match")
            if match and match.get("oeis_id") == oid:
                witness = d
                break
        lines.append(f"### {oid}: {name}")
        lines.append("")
        if witness:
            lines.append(f"Witness parameters: `{witness.get('first_witness_params')}`")
            lines.append("")
            lines.append(f"Leading coefficients: `{witness['leftmost_g']}`")
            lines.append("")
        if gf_lines:
            lines.append("**OEIS-listed generating functions:**")
            lines.append("")
            for gf in gf_lines[:5]:
                lines.append(f"- `{gf}`")
            lines.append("")
        else:
            lines.append("*(No explicit G.f. line found in OEIS entry; consult `name` for")
            lines.append("a functional equation or defining relation.)*")
            lines.append("")
    lines.append("## Group B — sympy rational fits among novel discoveries")
    lines.append("")
    rational_novel = [d for d in discoveries
                     if not d.get("oeis_match")
                     and d.get("sympy_guess", {}).get("rational")]
    if rational_novel:
        lines.append(f"Sympy found rational generating functions for "
                     f"{len(rational_novel)} of the novel discoveries:")
        lines.append("")
        lines.append("| leading coeffs | parameters | rational g(z) |")
        lines.append("|---|---|---|")
        for d in rational_novel[:50]:
            coefs = d["leftmost_g"][:6]
            params = d.get("first_witness_params") or "?"
            gf = d["sympy_guess"]["rational"]
            lines.append(f"| `{coefs}...` | `{params}` | `{gf}` |")
        if len(rational_novel) > 50:
            lines.append(f"| ... | ... | (+{len(rational_novel) - 50} more in JSON) |")
    else:
        lines.append("No novel discovery yielded a rational fit at degree <= 3.")
        lines.append("This is expected since most Riordan pseudo-involutions are")
        lines.append("algebraic, not rational.")
    lines.append("")
    lines.append("## Group C — novel discoveries without sympy fit")
    lines.append("")
    no_fit = [d for d in discoveries
              if not d.get("oeis_match")
              and not d.get("sympy_guess", {}).get("rational")]
    lines.append(f"{len(no_fit)} novel discoveries did not yield a rational fit at")
    lines.append("degree $\\leq 3$. These are the candidates for combinatorial")
    lines.append("identification --- their closed forms may be algebraic")
    lines.append("(e.g.\\ involving square roots, hypergeometric expressions) or")
    lines.append("transcendental (involving $\\exp$, $\\log$). The full list is in")
    lines.append("`data/discoveries/all_discoveries_with_gf.json`.")
    lines.append("")
    lines.append("### How to verify a proposed closed form on the Riordan calculator")
    lines.append("")
    lines.append("1. Open [riordancalculator.com](https://riordancalculator.com).")
    lines.append("2. In the `g:` field, enter the proposed g(z) (e.g. `1/(1-z)`).")
    lines.append("3. In the `f:` field, enter the corresponding f(z) (use the")
    lines.append("   `params` recorded in the JSON to reconstruct).")
    lines.append("4. Click *Compute*; compare the leftmost column with the")
    lines.append("   `leftmost_g` recorded here.")
    lines.append("")
    OUT_MD.write_text("\n".join(lines))
    print(f"Wrote {OUT_MD}")


if __name__ == "__main__":
    main()
