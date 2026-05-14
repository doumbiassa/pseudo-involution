"""
Find clusters of discoveries that vary along a single parameter axis.

A "1-parameter cluster" is a set of >= 3 discoveries whose
`first_witness_params` agree on four of the five axes
{b_2, b_4, c_1, c_3, c_5} and differ on the fifth, with >= 3 distinct
values on the varying axis.

These clusters are candidates for a parametric-family theorem:
        for all a, (g_a(z), f_a(z)) is a pseudo-involution.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable

PARAM_AXES = ("b_2", "b_4", "c_1", "c_3", "c_5")


def _param_key_without(params: dict, axis: str) -> tuple:
    """Hashable signature of the 4 axes other than `axis`."""
    return tuple((k, params.get(k, 0)) for k in PARAM_AXES if k != axis)


def detect_one_param_clusters(
    discoveries: Iterable[dict],
    min_size: int = 3,
) -> list[dict]:
    """
    Detect clusters of discoveries varying in one parameter axis.

    Parameters
    ----------
    discoveries : iterable of discovery dicts
        Each must have keys `first_witness_params` and `leftmost_g`.
    min_size : minimum number of discoveries to count as a cluster.

    Returns
    -------
    list of cluster dicts, each with:
        - varying_axis:  str, name of the varying parameter
        - fixed_params:  dict mapping the four fixed axes to their values
        - members:       list of (a_value, discovery_dict), sorted by a_value
        - distinct_a_values: number of distinct values of the varying axis
    """
    discoveries = list(discoveries)
    seen: set[tuple] = set()
    clusters: list[dict] = []

    # Only discoveries with dict-form parameters carry the (b, c) encoding
    # used by the recursion. The other 200+ entries came from experiments
    # with a different parameterisation or no parameters recorded.
    eligible = [d for d in discoveries
                if isinstance(d.get("first_witness_params"), dict)]

    for axis in PARAM_AXES:
        buckets: dict[tuple, list[tuple]] = defaultdict(list)
        for d in eligible:
            params = d["first_witness_params"]
            sig = _param_key_without(params, axis)
            a_val = params.get(axis, 0)
            buckets[sig].append((a_val, d))

        for sig, members in buckets.items():
            distinct = {a for a, _ in members}
            if len(distinct) < min_size:
                continue
            # Deduplicate clusters identified through different axes that
            # happen to coincide (shouldn't occur with five axes, but guard).
            sig_key = (axis,) + sig
            if sig_key in seen:
                continue
            seen.add(sig_key)
            members_sorted = sorted(members, key=lambda x: (x[0], id(x[1])))
            clusters.append({
                "varying_axis": axis,
                "fixed_params": dict(sig),
                "members": members_sorted,
                "distinct_a_values": len(distinct),
                "size": len(members),
            })

    clusters.sort(
        key=lambda c: (-c["distinct_a_values"], -c["size"], c["varying_axis"])
    )
    return clusters


def summarize_clusters(clusters: list[dict]) -> str:
    """Short human-readable cluster summary."""
    if not clusters:
        return "No one-parameter clusters detected."
    lines = [f"Detected {len(clusters)} one-parameter clusters."]
    by_axis: dict[str, int] = defaultdict(int)
    for c in clusters:
        by_axis[c["varying_axis"]] += 1
    for axis, n in sorted(by_axis.items()):
        lines.append(f"  axis {axis}: {n} cluster(s)")
    sizes = [c["distinct_a_values"] for c in clusters]
    lines.append(
        f"  distinct-a-value sizes: min={min(sizes)}, "
        f"max={max(sizes)}, median={sorted(sizes)[len(sizes)//2]}"
    )
    return "\n".join(lines)
