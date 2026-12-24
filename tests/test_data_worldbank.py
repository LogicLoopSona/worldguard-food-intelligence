from worldguard.data import load_countries, load_india, illustrative_trend
from worldguard.worldbank import latest_observation
from unittest.mock import Mock, patch


def test_demo_data_loads():
    countries=load_countries()
    india=load_india()
    assert len(countries)>=20
    assert len(india)>=8
    assert countries.gfvs.between(0,100).all()
    assert india.gfvs.between(0,100).all()
    assert (countries.source_type == "Synthetic demonstration").all()


def test_trends_are_deterministic():
    record=load_countries().iloc[0].to_dict()
    assert illustrative_trend(record).equals(illustrative_trend(record))


def test_worldbank_response_selects_latest_nonmissing_year():
    fake=Mock()
    fake.url="https://api.worldbank.org/example"
    fake.json.return_value=[{"page":1},[
        {"date":"2025","value":None},
        {"date":"2024","value":3.8},
        {"date":"2023","value":4.9}]]
    with patch("worldguard.worldbank.requests.get",return_value=fake) as req:
        result=latest_observation("IND","FP.CPI.TOTL.ZG")
    assert result["year"]=="2024"
    assert result["value"]==3.8
    assert req.call_args.kwargs["timeout"]==8
