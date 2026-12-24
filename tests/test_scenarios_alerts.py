from worldguard.scenarios import scenario_comparison, apply_scenario
from worldguard.alerts import build_alert


def test_scenario_change_is_clipped():
    row={"country":"Example","price":95,"economic":30,"agricultural":40,"production":30}
    result=apply_scenario(row,{"price":30,"economic":-50})
    assert result["price"]==100
    assert result["economic"]==0
    assert row["price"]==95


def test_zero_delta_is_no_change():
    row={"country":"Example","price":55,"economic":45,"agricultural":60,"production":30}
    result=scenario_comparison(row,{})
    assert result["before"]==result["after"]
    assert result["difference"]==0


def test_alert_requires_multiple_drivers_or_high_total():
    row={"country":"Example","price":75,"economic":72,"agricultural":50,"production":40}
    result=build_alert(row)
    assert result is not None
    assert len(result["drivers"])==2


def test_no_alert_for_low_pressure():
    row={"country":"Example","price":30,"economic":40,"agricultural":20,"production":25}
    assert build_alert(row) is None


def test_no_alert_if_insufficient_data():
    row={"country":"Example","price":90,"economic":90,"agricultural":None,"production":None}
    assert build_alert(row) is None
