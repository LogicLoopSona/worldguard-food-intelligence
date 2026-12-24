"""Transparent, provisional screening score. Not a validated food-security index."""
from __future__ import annotations

from math import isfinite
from typing import Mapping

COMPONENTS = {
    "price": ("Food-price pressure", 0.30),
    "economic": ("Economic vulnerability", 0.25),
    "agricultural": ("Agricultural stress", 0.25),
    "production": ("Production stress", 0.20),
}
MIN_COMPONENTS = 3


def valid_number(value: object) -> bool:
    """True for a finite score in the [0, 100] range; None / NaN are missing."""
    try:
        candidate = float(value)
        return isfinite(candidate) and 0 <= candidate <= 100
    except (ValueError, TypeError):
        return False


def component_coverage(record: Mapping) -> tuple[int, int]:
    present = sum(valid_number(record.get(name)) for name in COMPONENTS)
    return present, len(COMPONENTS)


def calculate_gfvs(record: Mapping) -> float | None:
    """Weighted mean of available components (renormalized); requires >=3/4.

    Missing is never zero, and invalid values (including out-of-range) are
    not accepted. Reweighting is explicitly a prototype assumption.
    """
    available = [(float(record[name]), weight) for name, (_, weight) in COMPONENTS.items()
                 if valid_number(record.get(name))]
    if len(available) < MIN_COMPONENTS:
        return None
    denominator = sum(weight for _, weight in available)
    return round(sum(value * weight for value, weight in available) / denominator, 2)


def screening_band(score: float | None) -> str:
    """Illustrative band, not an official food-security classification."""
    if score is None or not valid_number(score):
        return "Insufficient evidence"
    if score < 25:
        return "Lower"
    if score < 50:
        return "Moderate"
    if score < 75:
        return "Elevated"
    return "High"


def contributions(record: Mapping) -> list[dict]:
    """Dimension-level contributions that sum to the displayed GFVS (mod rounding)."""
    usable = [(name, float(record[name]), label, weight)
              for name, (label, weight) in COMPONENTS.items()
              if valid_number(record.get(name))]
    if len(usable) < MIN_COMPONENTS:
        return []
    total_weight = sum(weight for _, _, _, weight in usable)
    return [{"dimension": label, "component": value,
             "effective_weight": weight / total_weight,
             "contribution": round(value * weight / total_weight, 2)}
            for _, value, label, weight in usable]
