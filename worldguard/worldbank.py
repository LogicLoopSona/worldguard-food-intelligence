"""Optional published context from World Bank Indicators API.

Important: live World Bank values are displayed SEPARATELY from synthetic GFVS.
These are general economic indicators, not verified food-price metrics.
"""
from __future__ import annotations
import requests

INDICATORS = {
    "FP.CPI.TOTL.ZG": ("Consumer price inflation (annual %)", "%"),
    "NY.GDP.PCAP.CD": ("GDP per capita (current US$)", "USD"),
}
API_ROOT = "https://api.worldbank.org/v2/country"


def latest_observation(country_iso3: str, indicator: str, timeout: int = 8) -> dict | None:
    if indicator not in INDICATORS:
        raise ValueError("Unsupported World Bank indicator")
    if len(country_iso3) != 3 or not country_iso3.isalpha():
        raise ValueError("Expected a three-letter ISO country code")
    url = f"{API_ROOT}/{country_iso3.upper()}/indicator/{indicator}"
    response = requests.get(url, params={"format": "json", "per_page": 100, "date": "2015:2030"}, timeout=timeout)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError("Unexpected World Bank API response")
    entries = [p for p in payload[1] if p.get("value") is not None]
    if not entries:
        return None
    entries.sort(key=lambda e: str(e.get("date", "")), reverse=True)
    latest = entries[0]
    title, unit = INDICATORS[indicator]
    return {"indicator": indicator, "label": title, "unit": unit,
            "value": float(latest["value"]), "year": latest["date"],
            "source": "World Bank Indicators API",
            "source_url": f"https://data.worldbank.org/indicator/{indicator}?locations={country_iso3.upper()}",
            "api_url": response.url}
