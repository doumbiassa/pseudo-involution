"""
Extract closed-form generating functions from full OEIS entries.

OEIS entries often contain `G.f.:` lines in the `formula` field that
spell out the generating function as a mathematical expression. We
parse these out, normalise the variable name to `z`, and return a
list of candidate expressions for downstream sympy parsing.
"""
from __future__ import annotations

import re
from typing import Iterable

from psinv.search.oeis import lookup_full


def _is_gf_relevant(line: str) -> bool:
    """Quick filter: does this line plausibly describe a generating function?"""
    if not isinstance(line, str):
        return False
    needles = ("G.f.", "g.f.", "enerating function", "xpansion of")
    return any(n in line for n in needles)


def extract_gf_lines(
    formulas: list[str] | str | None,
    name: str | None = None,
) -> list[str]:
    """
    From an OEIS `formula` field (and optionally the `name` field),
    return every line that plausibly describes the generating function.

    We do NOT try to parse the expression; we just collect the line
    after light normalisation (variable x -> z, trailing author
    references stripped). Humans can read and copy from the result;
    sympy can parse the rational ones; algebraic and functional-equation
    forms stay textual.
    """
    sources: list[str] = []
    if name:
        sources.append(name)
    if formulas is None:
        pass
    elif isinstance(formulas, str):
        sources.append(formulas)
    else:
        sources.extend([s for s in formulas if isinstance(s, str)])

    found: list[str] = []
    seen: set[str] = set()
    for line in sources:
        if not _is_gf_relevant(line):
            continue
        # Strip trailing author attribution
        clean = re.sub(r"\s+-\s+_[^_]+_.*$", "", line).strip()
        # Strip trailing punctuation
        clean = clean.rstrip(" .;")
        # Substitute x -> z but avoid clobbering exp, max, etc.
        norm = re.sub(r"(?<![A-Za-z])x(?![A-Za-z])", "z", clean)
        if norm and norm not in seen:
            seen.add(norm)
            found.append(norm)
    return found


def extract_gf_from_oeis(oeis_id: str) -> dict:
    """
    Look up `oeis_id` in OEIS and return a dict containing:
        - name:       OEIS entry name
        - gf_lines:   list of generating-function expressions (as strings)
        - formula:    full formula field (for context)
        - keywords:   OEIS keywords (`keyword` field)
    """
    entry = lookup_full(oeis_id)
    if entry is None:
        return {"name": "", "gf_lines": [], "formula": [], "keywords": []}
    return {
        "name": entry.get("name", ""),
        "gf_lines": extract_gf_lines(
            entry.get("formula", []),
            name=entry.get("name", ""),
        ),
        "formula": entry.get("formula", []),
        "keywords": entry.get("keyword", "").split(",") if entry.get("keyword") else [],
    }
