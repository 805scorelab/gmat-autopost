"""
Offline test for the follower-count recording in publish.py (no network: the Graph call is mocked, urlopen is
disabled, and every file is written to a temporary folder).

    python3 -I build/test_followers.py
"""

import csv
import json
import os
import sys
import tempfile
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["IG_ACCESS_TOKEN"] = "SECRET-TOKEN-123"
import publish  # noqa: E402


def no_network(*args, **kwargs):
    raise AssertionError("network used in an offline test")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.reader(handle))


def run(stamp, answer, fail=False):
    """One insights run at a fixed UTC time with a mocked account answer; returns perf and captured stderr."""
    calls = []

    def fake_graph(path, params, method="GET"):
        calls.append((path, params, method))
        if fail:
            raise RuntimeError(f"Graph API 400 on {path}: token SECRET-TOKEN-123 rejected")
        return answer

    publish.call_graph = fake_graph
    real_now = publish.datetime

    class Fixed(real_now):
        @classmethod
        def now(cls, tz=None):
            return real_now.fromisoformat(stamp).astimezone(tz)

    publish.datetime = Fixed
    err = tempfile.TemporaryFile("w+")
    old_err, sys.stderr = sys.stderr, err
    try:
        perf = publish.with_account("17841462777814941", {"updated_utc": stamp, "media": []})
    finally:
        sys.stderr, publish.datetime = old_err, real_now
    err.seek(0)
    return perf, err.read(), calls


def main():
    urllib.request.urlopen = no_network
    tmp = tempfile.mkdtemp()
    publish.PERF_JSON = os.path.join(tmp, "performance.json")
    publish.PERF_MD = os.path.join(tmp, "performance.md")
    publish.FOLLOWERS_CSV = os.path.join(tmp, "followers.csv")

    # 1. first run: one GET on the account, account object stored, CSV created with header and one row
    perf, err, calls = run("2026-11-30T15:00:00+00:00", {"followers_count": 120, "media_count": 41, "id": "x"})
    assert calls == [("17841462777814941", {"fields": "followers_count,media_count"}, "GET")], calls
    assert perf["account"] == {"followers_count": 120, "media_count": 41,
                               "updated_utc": "2026-11-30T15:00:00+00:00"}, perf["account"]
    assert not err, err
    assert read_csv(publish.FOLLOWERS_CSV) == [["date_et", "followers_count", "media_count"],
                                               ["2026-11-30", "120", "41"]]
    publish.write_performance(perf)
    assert json.load(open(publish.PERF_JSON))["account"]["followers_count"] == 120

    # 2. same ET day (03:30 UTC on 1 Dec is still 30 Nov in New York): the row is updated, not appended
    perf, err, _ = run("2026-12-01T03:30:00+00:00", {"followers_count": 125, "media_count": 43})
    assert read_csv(publish.FOLLOWERS_CSV)[1:] == [["2026-11-30", "125", "43"]]

    # 3. next ET day: a second row
    perf, err, _ = run("2026-12-01T15:00:00+00:00", {"followers_count": 131, "media_count": 45})
    assert read_csv(publish.FOLLOWERS_CSV)[1:] == [["2026-11-30", "125", "43"], ["2026-12-01", "131", "45"]]
    publish.write_performance(perf)

    # 4. API failure: no exception, token scrubbed from the log, CSV untouched, last known account kept
    before = open(publish.FOLLOWERS_CSV).read()
    perf, err, _ = run("2026-12-02T15:00:00+00:00", None, fail=True)
    assert "follower count not recorded" in err, err
    assert "SECRET-TOKEN-123" not in err, err
    assert open(publish.FOLLOWERS_CSV).read() == before
    assert perf["account"]["followers_count"] == 131, perf.get("account")

    # 5. malformed answer (no followers_count): treated as a failure, nothing written
    perf, err, _ = run("2026-12-02T16:00:00+00:00", {"error": {"message": "nope"}})
    assert "followers_count missing" in err, err
    assert open(publish.FOLLOWERS_CSV).read() == before

    print("PASS - follower count: 1 call, account object, one CSV row per ET day, failures logged and ignored")
    return 0


if __name__ == "__main__":
    sys.exit(main())
