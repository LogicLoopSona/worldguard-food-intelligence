"""Bundled, clearly synthetic datasets and reproducible example series."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from .scoring import COMPONENTS, calculate_gfvs, component_coverage, screening_band

ROOT = Path(__file__).resolve().parent.parent


def load_countries() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "demo_countries.csv")
    required = {"country", "iso3", "region"} | set(COMPONENTS)
    absent = required - set(df.columns)
    if absent:
        raise ValueError(f"Missing demo columns: {sorted(absent)}")
    for name in COMPONENTS:
        df[name] = pd.to_numeric(df[name], errors="coerce")
    if df.iso3.duplicated().any():
        raise ValueError("Country codes must be unique")
    df["gfvs"] = df.apply(lambda row: calculate_gfvs(row.to_dict()), axis=1)
    df["band"] = df.gfvs.apply(lambda value: screening_band(None if pd.isna(value) else value))
    df["coverage_count"] = df.apply(lambda row: component_coverage(row.to_dict())[0], axis=1)
    df["coverage_label"] = df.coverage_count.astype(str) + "/4 components"
    return df


def load_india() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "demo_india.csv")
    for name in COMPONENTS:
        df[name] = pd.to_numeric(df[name], errors="coerce")
    df["gfvs"] = df.apply(lambda row: calculate_gfvs(row.to_dict()), axis=1)
    df["band"] = df.gfvs.apply(lambda value: screening_band(None if pd.isna(value) else value))
    return df


def illustrative_trend(country: dict) -> pd.DataFrame:
    """Deterministic chart-only synthetic example, never observed historical data."""
    target = calculate_gfvs(country)
    if target is None:
        return pd.DataFrame(columns=["year", "gfvs"])
    # Relative pattern purely for UI demonstration; it is not historical evidence.
    shifts = [7, -1, 4, -3, 0]
    years = [2021, 2022, 2023, 2024, 2025]
    return pd.DataFrame({"year": years,
                         "gfvs": [max(0, min(100, round(target + x, 2))) for x in shifts]})
