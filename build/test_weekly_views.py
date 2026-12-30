"""
Offline test for the weekly account views in publish.py (no network: the Graph call is mocked).

    python3 -I build/test_weekly_views.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["IG_ACCESS_TOKEN"] = "SECRET-TOKEN-123"
import publish  # noqa: E402


def run(stamp, answer):
    calls = []

    def fake_graph(path, params, method="GET"):
        assert (path, method) == ("17841462777814941/insights", "GET"), (path, method)
        calls.append(params)
        return answer(params)

    real = publish.datetime

    class Fixed(real):
        @classmethod
        def now(cls, tz=None):
            return real.fromisoformat(stamp).astimezone(tz)

    publish.call_graph, publish.datetime = fake_graph, Fixed
    try:
        return publish.with_weekly_views("17841462777814941", {"media": []})["account_week"], calls
    finally:
        publish.datetime = real


def refuse(params):
    raise RuntimeError("Graph API 400: token SECRET-TOKEN-123 rejected")


def main():
    value = {"views": 9000, "reach": 7000}
    week, calls = run("2027-01-03T12:40:00+00:00",
                      lambda p: {"data": [{"name": p["metric"], "total_value": {"value": value[p["metric"]]}}]})
    assert len(calls) == 4
    assert {(c["period"], c["metric_type"]) for c in calls} == {("day", "total_value")}
    last, before = week["last_7_days"], week["previous_7_days"]
    assert last == dict(first_day_et="2026-12-27", last_day_et="2027-01-02", views=9000, reach=7000), last
    assert (before["first_day_et"], before["last_day_et"]) == ("2026-12-20", "2026-12-26"), before
    assert calls[0]["since"] == 1798347600 and calls[0]["until"] == 1798952399, calls[0]  # midnight ET, one second short
    assert calls[2]["until"] + 1 == calls[0]["since"], calls

    # clock change (14 Mar 2027): that week is 167 hours long, still midnight to midnight
    _, calls = run("2027-03-21T11:40:00+00:00", lambda p: {"data": []})
    assert calls[0]["until"] + 1 - calls[0]["since"] == 7 * 86400 - 3600
    assert calls[2]["until"] + 1 - calls[2]["since"] == 7 * 86400
    week, _ = run("2027-03-15T11:40:00+00:00", lambda p: {"data": []})
    assert week["last_7_days"]["views"] is None, "no data must not become zero"

    week, _ = run("2027-01-03T12:40:00+00:00", refuse)
    assert set(week) == {"error"} and "SECRET" not in week["error"], week
    print("PASS - weekly views: 4 read-only calls, whole Eastern days, no data is not zero, failures ignored")
    return 0


if __name__ == "__main__":
    sys.exit(main())
