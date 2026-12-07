"""Grader for 101.05. Each test is named test_<exercise> or test_<exercise>__<detail>."""

from pyclass import data


def test_count_by(ex):
    assert ex.count_by(["web", "store", "web"]) == {"web": 2, "store": 1}
    assert ex.count_by([]) == {}


def test_count_by__real_data(ex):
    channels = data.load("orders")["channel"].tolist()
    result = ex.count_by(channels)
    assert sum(result.values()) == len(channels)
    assert result["web"] == channels.count("web")


def test_group_orders_by_channel(ex):
    rows = [
        {"order_id": "O1", "channel": "web"},
        {"order_id": "O2", "channel": "store"},
        {"order_id": "O3", "channel": "web"},
    ]
    assert ex.group_orders_by_channel(rows) == {"web": ["O1", "O3"], "store": ["O2"]}
    assert ex.group_orders_by_channel([]) == {}


def test_merge_prices(ex):
    assert ex.merge_prices({"mug": 14.0, "kettle": 49.0}, {"mug": 12.0, "lid": 5.0}) == {
        "mug": 12.0,
        "kettle": 49.0,
        "lid": 5.0,
    }


def test_merge_prices__does_not_mutate(ex):
    base = {"mug": 14.0}
    overrides = {"mug": 12.0, "lid": 5.0}
    ex.merge_prices(base, overrides)
    assert base == {"mug": 14.0}, "base dict must not be mutated"
    assert overrides == {"mug": 12.0, "lid": 5.0}, "overrides dict must not be mutated"


def test_invert(ex):
    assert ex.invert({"S001": "Boston", "S002": "Seattle"}) == {
        "Boston": "S001",
        "Seattle": "S002",
    }
    assert ex.invert({}) == {}


def test_get_nested(ex):
    doc = {"a": {"b": {"c": 42}}}
    assert ex.get_nested(doc, ["a", "b", "c"]) == 42
    assert ex.get_nested(doc, []) == doc


def test_get_nested__missing_or_non_dict(ex):
    doc = {"a": {"b": 1}}
    assert ex.get_nested(doc, ["a", "x", "c"], default=-1) == -1
    assert ex.get_nested(doc, ["a", "b", "c"], default="missing") == "missing"
