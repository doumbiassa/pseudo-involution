"""
Autonomous research-runner.

A long-running loop that samples (b_2, b_4, c_1, c_3, c_5)
parameters, runs the full discovery pipeline on each, logs every
hit (integer-coefficient pseudo-involution) with its closed form
when available, and adapts its sampler over time to favour regions
of parameter space that have been productive.

Components:
    sampler.AdaptiveSampler  — weighted-distribution sampler that
                               updates as discoveries accumulate.
    runner.run_forever       — the main loop. Sample → verify →
                               extend → search → log.

CLI entry point:
    python -m psinv.auto.runner [--hours N] [--seed S]

The log is JSONL at data/discoveries/auto_research_log.jsonl, one
record per discovery. The Streamlit "Auto research" page tails this
file to show live progress.
"""

from psinv.auto.runner import run_forever
from psinv.auto.sampler import AdaptiveSampler

__all__ = ["run_forever", "AdaptiveSampler"]
