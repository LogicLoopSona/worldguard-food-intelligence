"""Explainable rule-based demonstration flags, not operational emergency alerts."""
from __future__ import annotations
from typing import Mapping
from .scoring import COMPONENTS, calculate_gfvs, valid_number


def build_alert(record: Mapping, component_threshold: float = 65,
                score_threshold: float = 70) -> dict | None:
    drivers = [label for name, (label, _) in COMPONENTS.items()
               if valid_number(record.get(name)) and float(record[name]) >= component_threshold]
    score = calculate_gfvs(record)
    if score is None:
        return None
    if len(drivers) < 2 and score < score_threshold:
        return None
    return {"country": str(record.get("country", "Unknown")),
            "score": score, "drivers": drivers,
            "reason": (f"{len(drivers)} component indicators ≥{component_threshold:g}"
                       if len(drivers) >= 2 else f"GFVS ≥{score_threshold:g}"),
            "priority": "Investigate"}
