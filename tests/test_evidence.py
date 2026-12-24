"""Offline tests for real-indicator parsing, missing-data and provenance."""
import unittest
from unittest.mock import patch, Mock
from worldguard.evidence import parse_observations, latest_common_year, fetch_series, fetch_comparison, source_url


class EvidenceTests(unittest.TestCase):
    def test_missing_is_not_zero_and_order_is_numeric(self):
        payload = [{"pages": 1}, [{"date": "2024", "value": 10.5},
                   {"date": "2023", "value": None}, {"date": "2019", "value": 0},
                   {"date": "2018", "value": float("nan")}, {"date": "2010", "value": 9}]]
        self.assertEqual(parse_observations(payload, 2015, 2026), {2019: 0.0, 2024: 10.5})

    def test_no_data_and_malformed_response(self):
        self.assertEqual(parse_observations([{}, None], 2015, 2026), {})
        with self.assertRaises(ValueError):
            parse_observations({"message": "error"}, 2015, 2026)

    def test_same_year_comparison(self):
        self.assertEqual(latest_common_year({"IND": {2022: 12, 2023: 11}, "BGD": {2022: 20}}), 2022)
        self.assertIsNone(latest_common_year({"IND": {2023: 10}, "BGD": {}}))
        self.assertIsNone(latest_common_year({}))

    def test_url_allowlist(self):
        with self.assertRaises(ValueError):
            fetch_series("IND", "not-an-indicator", 2015, 2026)
        with self.assertRaises(ValueError):
            fetch_series("../", "AG.PRD.FOOD.XD", 2015, 2026)
        self.assertEqual(source_url("IND", "AG.PRD.FOOD.XD"),
                         "https://data.worldbank.org/indicator/AG.PRD.FOOD.XD?locations=IND")

    def test_partial_failure_retains_other_country(self):
        def fake(code, indicator, start_year, end_year):
            if code == "BGD":
                raise TimeoutError("test failure")
            return {2024: 100}
        with patch("worldguard.evidence.fetch_series", side_effect=fake):
            result = fetch_comparison(("IND", "BGD"), "AG.PRD.FOOD.XD", 2015, 2026)
        self.assertEqual(result["IND"]["values"], {2024: 100})
        self.assertEqual(result["BGD"]["error"], "TimeoutError")
        self.assertEqual(result["BGD"]["values"], {})

    def test_conflicting_observation_rejected(self):
        with self.assertRaises(ValueError):
            parse_observations([{}, [{"date": "2024", "value": 1},
                                    {"date": "2024", "value": 2}]], 2015, 2026)


if __name__ == "__main__":
    unittest.main()
