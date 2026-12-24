import math
from worldguard.scoring import calculate_gfvs, component_coverage, contributions, screening_band


def test_weighted_score():
    row = {"price": 80, "economic": 40, "agricultural": 60, "production": 30}
    assert calculate_gfvs(row) == 55.0
    assert round(sum(x["contribution"] for x in contributions(row)), 2) == 55.0


def test_missing_not_zero():
    row = {"price": 80, "economic": 40, "agricultural": 60, "production": None}
    assert calculate_gfvs(row) == round((.30*80+.25*40+.25*60)/.80, 2)
    assert component_coverage(row) == (3,4)


def test_less_than_three_suppresses_score():
    assert calculate_gfvs({"price":80,"economic":40}) is None
    assert screening_band(None) == "Insufficient evidence"


def test_out_of_range_and_nan_do_not_count():
    row = {"price": 150, "economic": 10, "agricultural": math.nan, "production": 30}
    assert calculate_gfvs(row) is None


def test_band_edges():
    assert screening_band(0)=="Lower"
    assert screening_band(25)=="Moderate"
    assert screening_band(50)=="Elevated"
    assert screening_band(75)=="High"
    assert screening_band(101)=="Insufficient evidence"
