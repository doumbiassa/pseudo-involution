"""
Autonomous research runner.

Loops indefinitely (or for a fixed wall-clock budget): sample a
parameter tuple, run the discovery pipeline on it, log every hit
(integer-coefficient pseudo-involution) and, when possible, its
closed form.

Designed to run as a standalone process; the log file is a JSONL
(one record per discovery + status updates) that downstream UIs can
tail in real time.

Usage:

    python -m psinv.auto.runner               # run forever
    python -m psinv.auto.runner --hours 4     # run for 4 hours
    python -m psinv.auto.runner --hits 100    # stop after 100 hits
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from fractions import Fraction
from pathlib import Path

from psinv.auto.sampler import AdaptiveSampler
from psinv.closed_form.algebraic_search import search_closed_form
from psinv.representation.fast_recursion import (
    fast_f_from_phi,
    fast_g_from_f_via_c,
    fast_phi_from_even_params,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG_PATH = ROOT / "data" / "discoveries" / "auto_research_log.jsonl"


def _all_integer(coeffs) -> bool:
    return all(
        (isinstance(c, Fraction) and c.denominator == 1) or isinstance(c, int)
        for c in coeffs
    )


def _to_ints(coeffs) -> list[int]:
    return [int(c.numerator) if isinstance(c, Fraction) else int(c)
            for c in coeffs]


def run_forever(
    log_path: Path = DEFAULT_LOG_PATH,
    *,
    hours: float | None = None,
    max_hits: int | None = None,
    n_terms: int = 22,
    seed: int | None = None,
    closed_form_n_terms: int = 18,
    progress_every: int = 50,
) -> None:
    """Main loop. Streams discoveries to `log_path` as JSONL."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    sampler = AdaptiveSampler()
    if seed is not None:
        sampler.rng.seed(seed)

    t_start = time.time()
    deadline = t_start + hours * 3600 if hours else None
    n_seen = 0
    n_integer = 0
    n_hits = 0  # = n_integer here; alias
    n_closed_form = 0
    seen_columns: set[tuple[int, ...]] = set()
    log_file = open(log_path, "a", buffering=1)

    def emit(record: dict) -> None:
        log_file.write(json.dumps(record, default=str) + "\n")

    emit({"event": "start", "time": time.time(), "pid": os.getpid()})

    try:
        while True:
            if deadline is not None and time.time() > deadline:
                emit({"event": "stop", "reason": "time-budget reached"})
                break
            if max_hits is not None and n_hits >= max_hits:
                emit({"event": "stop", "reason": "max-hits reached"})
                break

            params = sampler.sample()
            n_seen += 1

            # Run the fast recursion.
            try:
                phi = fast_phi_from_even_params(
                    {2: params["b_2"], 4: params["b_4"]}, n_terms
                )
                f = fast_f_from_phi(phi)
                g = fast_g_from_f_via_c(
                    f, n_terms,
                    odd_c_values=(params["c_1"], params["c_3"], params["c_5"]),
                )
            except Exception as e:  # noqa: BLE001
                continue  # bad parameter combination; skip

            if not _all_integer(g):
                continue  # not an integer-coefficient column
            col = _to_ints(g)

            n_integer += 1

            # Dedup
            col_key = tuple(col[:11])
            if col_key in seen_columns:
                continue
            seen_columns.add(col_key)

            n_hits += 1
            sampler.record_hit(params)

            # Attempt closed-form recognition.
            try:
                cf_result = search_closed_form(
                    col[:closed_form_n_terms + 1], n_val=3,
                    per_level_seconds=2.0,
                )
            except Exception:  # noqa: BLE001
                cf_result = None

            record = {
                "event": "discovery",
                "time": time.time(),
                "params": params,
                "leftmost_column": col,
                "closed_form": (str(cf_result["closed_form"])
                                if cf_result else None),
                "closed_form_level": (list(cf_result["level"])
                                     if cf_result else None),
                "hit_index": n_hits,
                "n_seen": n_seen,
            }
            emit(record)
            if cf_result:
                n_closed_form += 1

            if n_hits % progress_every == 0:
                emit({
                    "event": "progress",
                    "time": time.time(),
                    "n_seen": n_seen,
                    "n_integer": n_integer,
                    "n_hits": n_hits,
                    "n_closed_form": n_closed_form,
                    "sampler_weights": sampler.snapshot(),
                })
    finally:
        log_file.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hours", type=float, default=None,
                        help="stop after this many hours")
    parser.add_argument("--hits", type=int, default=None,
                        help="stop after this many new discoveries")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--n-terms", type=int, default=22,
                        help="truncation order for the recursion")
    parser.add_argument("--log",
                        type=Path, default=DEFAULT_LOG_PATH,
                        help="JSONL log file")
    args = parser.parse_args()
    run_forever(
        log_path=args.log,
        hours=args.hours,
        max_hits=args.hits,
        n_terms=args.n_terms,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
