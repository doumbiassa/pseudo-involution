"""Parallel exp_028 — fan subsets across all CPU cores."""
from __future__ import annotations

import json, os, sys, time
from itertools import chain, combinations
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from run import g_S_series, analyse_nonneg, INDICES, N_TERMS, OUT_JSON


def nonempty_subsets(items):
    s = list(items)
    return list(chain.from_iterable(combinations(s, r) for r in range(1, len(s) + 1)))


def process_one(S):
    t0 = time.time()
    col = g_S_series(S, N_TERMS)
    info = analyse_nonneg(col)
    info["S"] = list(S)
    info["column"] = col
    info["seconds"] = round(time.time() - t0, 2)
    return info


def main():
    subsets = nonempty_subsets(INDICES)
    n_cpu = int(os.environ.get("SLURM_CPUS_ON_NODE", os.cpu_count() or 1))
    print(f"Running {len(subsets)} subsets on {n_cpu} cores", flush=True)

    t0 = time.time()
    with Pool(processes=n_cpu) as pool:
        results = []
        for i, info in enumerate(pool.imap_unordered(process_one, subsets), 1):
            results.append(info)
            print(f"[{i}/{len(subsets)}] S={info['S']} "
                  f"all_nonneg={info['all_nonneg']} ({info['seconds']}s)",
                  flush=True)

    results.sort(key=lambda r: (len(r["S"]), r["S"]))
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2))
    print(f"\nDone in {round(time.time() - t0, 1)}s. Wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
