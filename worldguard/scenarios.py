"""Deterministic what-if exploration, never a forecast."""
from __future__ import annotations
from typing import Mapping
from .scoring import COMPONENTS, calculate_gfvs, valid_number


def apply_scenario(record: Mapping, deltas: Mapping[str, float]) -> dict:
    """Add hypothetical *score points* per component, clipping to [0, 100].

    It would be incorrect to interpret these adjustments as changes in real
    inflation, production volume or household food-security outcomes.
    """
    modified = dict(record)
    for name in COMPONENTS:
        current = record.get(name)
        if valid_number(current):
            delta = float(deltas.get(name, 0))
            modified[name] = round(min(100, max(0, float(current) + delta)), 2)
    return modified


def scenario_comparison(record: Mapping, deltas: Mapping[str, float]) -> dict:
    altered = apply_scenario(record, deltas)
    initial_score = calculate_gfvs(record)
    simulated_score = calculate_gfvs(altered)
    return {
        "before": initial_score,
        "after": simulated_score,
        "difference": round(simulated_score - initial_score, 2)
        if initial_score is not None and simulated_score is not None else None,
        "changed": altered,
    }
