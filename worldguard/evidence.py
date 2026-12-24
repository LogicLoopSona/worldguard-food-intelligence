"""Published FAO indicators via World Development Indicators (not GFVS inputs).

No imputation or risk scoring. Missing observations remain missing.
"""
from __future__ import annotations

import json
import math
from concurrent.futures import ThreadPoolExecutor
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

EVIDENCE = {
    "AG.PRD.FOOD.XD": {
        "label": "Food production index", "unit": "2014–2016 = 100",
        "description": "National food output relative to its own 2014–2016 base. An index of 120 is not a hunger-risk score or a comparison of absolute production volumes.",
    },
    "AG.YLD.CREL.KG": {
        "label": "Cereal yield", "unit": "kg/hectare",
        "description": "Average cereal output per harvested hectare. Crop mix, climate and farming systems differ, so yield is not a direct measure of household food access.",
    },
    "SN.ITK.DEFC.ZS": {
        "label": "Prevalence of undernourishment", "unit": "% of population",
        "description": "FAO model-based estimate of insufficient habitual dietary energy consumption. A published value of 2.5% may represent less than 2.5%; estimates can be revised.",
    },
    "SN.ITK.MSFI.ZS": {
        "label": "Moderate or severe food insecurity", "unit": "% of population",
        "description": "FAO estimate of the share of people experiencing moderate or severe food insecurity. Availability varies; missing is not zero.",
    },
}
SOURCE = "FAO via World Bank World Development Indicators"
API_ROOT = "https://api.worldbank.org/v2/country"


def parse_observations(payload: object, start_year: int, end_year: int) -> dict[int, float]:
    """Return finite observations only. Reject unexpected API errors, not missing values."""
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[0], dict):
        raise ValueError("Unexpected WDI response")
    if payload[1] is None:
        return {}
    if not isinstance(payload[1], list):
        raise ValueError("Malformed WDI observations")
    values: dict[int, float] = {}
    for row in payload[1]:
        if not isinstance(row, dict):
            raise ValueError("Malformed observation")
        raw = row.get("value")
        if raw is None or type(raw) not in (int, float):
            continue
        try:
            year = int(row.get("date", ""))
        except (ValueError, TypeError):
            continue
        value = float(raw)
        if not (start_year <= year <= end_year and math.isfinite(value)):
            continue
        if year in values and values[year] != value:
            raise ValueError("Conflicting values for an observation year")
        values[year] = value
    return dict(sorted(values.items()))


def source_url(iso3: str, indicator: str) -> str:
    return f"https://data.worldbank.org/indicator/{indicator}?locations={iso3}"


def fetch_series(iso3: str, indicator: str, start_year: int, end_year: int,
                 timeout: int = 12) -> dict[int, float]:
    if indicator not in EVIDENCE:
        raise ValueError("Unsupported food indicator")
    if len(iso3) != 3 or not iso3.isascii() or not iso3.isalpha():
        raise ValueError("Expected a three-letter country code")
    if not 1961 <= start_year <= end_year <= 2100:
        raise ValueError("Invalid year range")
    query = urlencode({"format": "json", "source": 2, "per_page": 100,
                       "date": f"{start_year}:{end_year}"})
    url = f"{API_ROOT}/{iso3.upper()}/indicator/{indicator}?{query}"
    with urlopen(Request(url, headers={"User-Agent": "WORLDGUARD-WDI/1.0"}), timeout=timeout) as response:
        payload = json.load(response)
    return parse_observations(payload, start_year, end_year)


def fetch_comparison(codes: tuple[str, ...], indicator: str, start_year: int,
                     end_year: int) -> dict[str, dict]:
    """Fetch each country independently; a failed country never hides the others."""
    if not 1 <= len(codes) <= 4 or len(set(codes)) != len(codes):
        raise ValueError("Choose one to four distinct countries")
    def single(code: str) -> tuple[str, dict]:
        try:
            return code, {"values": fetch_series(code, indicator, start_year, end_year), "error": None}
        except (URLError, TimeoutError, ValueError, OSError) as exc:
            return code, {"values": {}, "error": type(exc).__name__}
    with ThreadPoolExecutor(max_workers=len(codes)) as pool:
        return dict(pool.map(single, codes))


def latest_common_year(series: dict[str, dict[int, float]]) -> int | None:
    """Use only years actually reported by every selected country."""
    if not series:
        return None
    shared = set.intersection(*(set(years) for years in series.values()))
    return max(shared) if shared else None
