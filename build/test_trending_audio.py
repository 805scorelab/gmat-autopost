"""
Offline tests for the Trending Audio Engine and its place in publish.py. No network: Meta is a fake.

    python3 -I build/test_trending_audio.py
"""
import copy
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["IG_ACCESS_TOKEN"] = "SECRET-TOKEN-123"
os.environ.pop("TRENDING_AUDIO", None)
import publish as P            # noqa: E402
import trending_audio as T     # noqa: E402

NOW = datetime(2026, 12, 30, 17, 30, tzinfo=timezone.utc)
P.time.sleep = lambda s: None
P.delete_branch = lambda b: None
T.live_flag = lambda repo, token=None: None


def track(i, title=None, artist="A", ms=120000, kind="music"):
    return dict(audio_id=str(i), title=title or f"Track {i}", display_artist=f"{artist}{i}", duration_in_ms=ms,
                audio_type=kind, download_url="https://x.fbcdn.net/a")


class Fake:
    """A stand-in for the Graph API: a library, containers and media_publish, with faults to order."""

    def __init__(self, trending=(), search=None, fail=None, publish_error=None, live_after_error=False, copyright=False):
        self.trending, self.search, self.fail = list(trending), search or {}, fail or (lambda path, params: None)
        self.publish_error, self.live_after_error, self.copyright = publish_error, live_after_error, copyright
        self.containers, self.published, self.audio_calls = {}, [], 0

    def __call__(self, path, params, method="GET"):
        problem = self.fail(path, params)
        if problem:
            raise RuntimeError(problem)
        if path == "ig_audio":
            self.audio_calls += 1
            if "search_query" in params:
                return {"audio": self.search.get(params["search_query"], [])}
            return {"audio": self.trending if params["audio_type"] == "music" else [track(900, kind="original_sound")]}
        if path == "ig/media" and method == "POST":
            cid = f"c{len(self.containers) + 1}"
            self.containers[cid] = params
            return {"id": cid}
        if path == "ig/media":
            return {"data": [dict(id=f"m-{c}", caption=self.containers[c]["caption"],
                                  timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000"))
                             for c in self.published]}
        if path == "ig/media_publish":
            cid = params["creation_id"]
            if self.publish_error and "audio_configuration" in self.containers[cid]:
                if self.live_after_error:
                    self.published.append(cid)
                raise RuntimeError(self.publish_error)
            self.published.append(cid)
            return {"id": f"m-{cid}"}
        if path in self.containers:
            if "copyright" in params["fields"]:
                return {"copyright_check_status": {"status": "completed", "matches_found": self.copyright}}
            return {"status_code": "PUBLISHED" if path in self.published else "FINISHED"}
        raise AssertionError(path)


POST = dict(id="t1", type="reel", audio="voiced", media_branch="media/t1", video="t1.mp4", video_clean="t1-clean.mp4",
            caption="Mystery puzzle: how many?\n\nOriginal audio by 805 Score Lab.\nNarration: AI.")
SEARCH = {"clever": [track(3), track(50)], "curious": [track(3), track(51)]}


class Base(unittest.TestCase):
    def setUp(self):
        self.cfg = copy.deepcopy(T.load_config())
        self.cfg["enabled"] = True
        self.post = dict(POST)
        self.manifest = dict(account="805scorelab", media_base="https://x/", posts=[self.post])
        self.saved = (P.call_graph, T.load_config, T.listen, T.HISTORY, T.Library)
        T.load_config = lambda: self.cfg
        T.listen = lambda track, seconds: dict(lufs=-14.0, pace=2, brightness=900)
        self.tmp = tempfile.TemporaryDirectory()
        T.HISTORY = os.path.join(self.tmp.name, "h.json")
        os.environ["RUNNER_TEMP"] = self.tmp.name

    def tearDown(self):
        P.call_graph, T.load_config, T.listen, T.HISTORY, T.Library = self.saved
        os.environ.pop("TRENDING_AUDIO", None)
        self.tmp.cleanup()

    def choose(self, fake, post=None, **kw):
        kw = dict(dict(config=self.cfg, now=NOW, history={}, measure=lambda t, s: dict(lufs=-14.0, pace=2, brightness=900)), **kw)
        post = post or self.post
        return T.choose(post, post["caption"], 20, "805scorelab", fake, "ig", **kw)

    def publish(self, fake):
        P.call_graph = fake
        return P.publish_reel("ig", self.post, self.manifest)


class Selection(Base):
    def test_trending_and_matching_beats_trending_only_and_library(self):
        plans, _ = self.choose(Fake([track(1), track(2), track(3)], SEARCH))
        self.assertEqual((plans[0]["audio_id"], plans[0]["tier"], plans[0]["trend_rank"]), ("3", 1, 3))
        self.assertEqual(plans[1]["tier"], 4)

    def test_trending_only_needs_an_instrumental_under_a_narrator(self):
        plans, _ = self.choose(Fake([track(1), track(2, "Calm (Instrumental)")]))
        self.assertEqual([(p["audio_id"], p["tier"]) for p in plans], [("2", 2)])

    def test_original_sounds_only_when_the_channel_allows_them(self):
        self.assertEqual(self.choose(Fake())[0], [])
        self.cfg["channels"]["805scorelab"]["original_sounds"] = True
        self.assertEqual(self.choose(Fake())[0][0]["tier"], 3)

    def test_unsuitable_tracks(self):
        for bad in (track(3, ms=9000), track(3, "Halloween Waltz"), track(3, "Horror Night")):
            self.assertEqual(self.choose(Fake([bad], {"clever": [bad]}))[0], [])

    def test_silent_opening_is_skipped(self):
        fake = Fake([track(3), track(50)], SEARCH)
        plans, _ = self.choose(fake, measure=lambda t, s: dict(lufs=-60.0 if t["audio_id"] == "3" else -14.0, pace=1, brightness=1))
        self.assertNotIn("3", [p["audio_id"] for p in plans])

    def test_a_track_too_quiet_to_be_heard_is_skipped(self):
        self.assertTrue(T.too_quiet("voiceover", -22.8, self.cfg))
        self.assertFalse(T.too_quiet("voiceover", -17.5, self.cfg))
        self.assertFalse(T.too_quiet("cinematic", -17.0, self.cfg))

    def test_no_repeat_within_two_weeks(self):
        fake = Fake([track(3)], {"clever": [track(3)]})
        recent, old = ((NOW - timedelta(days=d)).isoformat() for d in (3, 40))
        self.assertEqual(self.choose(fake, used=[("3", "A3", recent)])[0], [])
        self.assertEqual(self.choose(fake, used=[("3", "A3", old)])[0][0]["audio_id"], "3")

    def test_missing_data_shares_its_weight(self):
        w = self.cfg["weights"]
        self.assertAlmostEqual(sum(w.values()), 1)
        self.assertAlmostEqual(T.weighted(dict(trend=1, relevance=None, emotion=None, performance=None, variety=1), w), 1)
        fake = Fake([], SEARCH, fail=lambda p, q: "Graph API 400" if p == "ig_audio" and "search_query" not in q else None)
        plans, _ = self.choose(fake)
        self.assertIsNone(plans[0]["parts"]["trend"])

    def test_performance_waits_for_evidence_then_counts_more(self):
        learn = self.cfg["learning"]
        rows = {str(i): dict(audio_id="3" if i < 9 else None, artist="A3", topic="puzzle", hours_live=48,
                             reach=2000 if i < 9 else 1000, watch_share=.9 if i < 9 else .6) for i in range(20)}
        res = T.outcomes(rows, learn)
        self.assertEqual(len(res), 9)
        topic = dict(name="puzzle")
        self.assertIsNone(T.performance_score(track(3), topic, res[:3], learn))
        self.assertGreater(T.performance_score(track(3), topic, res, learn), .5)
        w = T.weights_now(self.cfg, 30)
        self.assertAlmostEqual(w["performance"], .2)
        self.assertAlmostEqual(sum(w.values()), 1)

    def test_volume_stays_in_the_band_and_under_the_voice(self):
        for loud in (-40, -20, -14, -5, None):
            self.assertTrue(20 <= T.music_volume("voiceover", loud, self.cfg) <= 45)
            self.assertTrue(15 <= T.music_volume("tutorial", loud, self.cfg) <= 35)
            self.assertTrue(30 <= T.music_volume("text_only", loud, self.cfg) <= 60)
        self.assertLess(T.music_volume("voiceover", -9, self.cfg), T.music_volume("voiceover", -18, self.cfg))

    def test_no_second_track_over_our_own_score(self):
        del self.post["video_clean"]
        self.assertIn("own score", self.choose(Fake([track(3)], SEARCH))[1])

    def test_cache_saves_requests(self):
        fake = Fake([track(3)], SEARCH)
        self.choose(fake)
        n = fake.audio_calls
        self.choose(fake)
        self.assertEqual((n, fake.audio_calls), (9, 9))

    def test_energy_decides_between_trending_instrumentals(self):
        fake = Fake([track(i, f"T{i} (Instrumental)") for i in range(5)])
        sound = lambda t, s: dict(lufs=-14.0, pace=int(t["audio_id"]), brightness=100 * int(t["audio_id"]))
        for wanted, expected in ((0.0, "0"), (1.0, "4")):
            for topic in self.cfg["channels"]["805scorelab"]["topics"]:
                topic["energy"] = wanted
            self.cfg["weights"] = dict(trend=.05, relevance=.3, emotion=.5, performance=.1, variety=.05)
            self.assertEqual(self.choose(fake, measure=sound)[0][0]["audio_id"], expected)

    def test_pace_and_brightness(self):
        import array
        import math
        def clicks(per_second, hz):
            return array.array("h", [int(12000 * math.sin(2 * math.pi * hz * i / 8000) * math.exp(-((i % (8000 // per_second)) / 400)))
                                     for i in range(8000 * 4)]).tobytes()
        slow, fast = T.pace_and_brightness(clicks(1, 200)), T.pace_and_brightness(clicks(4, 1500))
        self.assertAlmostEqual(slow["pace"], 1, delta=.3)
        self.assertAlmostEqual(fast["pace"], 4, delta=.5)
        self.assertGreater(fast["brightness"], slow["brightness"])
        self.assertEqual(T.pace_and_brightness(b"")["pace"], 0)

    def test_trending_pages_are_followed(self):
        def graph(path, params):
            i = int(params.get("after", 0))
            return {"audio": [track(i), track(i + 1)], "paging": {"cursors": {"after": str(i + 2)}}}
        self.assertEqual([t["audio_id"] for t in T.Library(graph, "ig").fetch(limit=5)], list("012345"))

    def test_off_switches(self):
        os.environ["TRENDING_AUDIO"] = "off"
        fake = Fake([track(3)], SEARCH)
        self.assertEqual((self.choose(fake)[0], fake.audio_calls), ([], 0))
        os.environ.pop("TRENDING_AUDIO")
        self.cfg["enabled"] = False
        self.assertEqual((self.choose(fake)[0], fake.audio_calls), ([], 0))


class Publishing(Base):
    def test_reel_with_music(self):
        fake = Fake([track(3)], SEARCH)
        self.assertEqual(self.publish(fake), "m-c1")
        sent = fake.containers["c1"]
        self.assertTrue(sent["video_url"].endswith("t1-clean.mp4"))
        self.assertEqual(json.loads(sent["audio_configuration"])["audio_id"], "3")
        self.assertIn("Music: Track 3 by A3", sent["caption"])
        self.assertNotIn("Original audio", sent["caption"])
        self.assertTrue(self.post["music"]["attached"])

    def plain(self, fake):
        self.assertEqual(len(fake.published), 1)
        sent = fake.containers[fake.published[0]]
        self.assertNotIn("audio_configuration", sent)
        self.assertTrue(sent["video_url"].endswith("/t1.mp4"))
        self.assertIn("Original audio", sent["caption"])
        self.assertFalse(self.post["music"]["attached"])

    def test_every_music_fault_ends_in_the_normal_reel(self):
        def when(test, message):
            return Fake([track(3)], SEARCH, fail=lambda p, q: message if test(p, q) else None)
        faults = [when(lambda p, q: p == "ig_audio", "Graph API 400 permission SECRET"),
                  when(lambda p, q: p == "ig_audio", "Graph API 400: {\"code\":4,"),
                  when(lambda p, q: "audio_configuration" in q, "Graph API 400 audio not available"),
                  when(lambda p, q: "audio_configuration" in q, "Graph API 400: {\"code\":4,"),
                  Fake([track(3)], SEARCH, copyright=True), Fake()]
        for fake in faults:
            self.post.pop("music", None)
            os.environ["RUNNER_TEMP"] = tempfile.mkdtemp(dir=self.tmp.name)
            self.publish(fake)
            self.plain(fake)

    def test_broken_engine_or_settings(self):
        fake = Fake()
        T.load_config = lambda: (_ for _ in ()).throw(ValueError("bad json"))
        self.publish(fake)
        self.plain(fake)
        real, P.trending_audio = P.trending_audio, None
        try:
            fake = Fake()
            self.publish(fake)
            self.plain(fake)
        finally:
            P.trending_audio = real

    def test_second_track_after_a_refused_one(self):
        fake = Fake([track(3)], SEARCH, fail=lambda p, q: "Graph API 400 no" if '"3"' in q.get("audio_configuration", "") else None)
        self.publish(fake)
        self.assertTrue(self.post["music"]["attached"])
        self.assertNotEqual(self.post["music"]["audio_id"], "3")

    def test_lost_answer_is_not_published_twice(self):
        fake = Fake([track(3)], SEARCH, publish_error="Network error: timed out", live_after_error=True)
        self.assertEqual(self.publish(fake), "m-c1")
        self.assertEqual(fake.published, ["c1"])

    def test_refused_at_publishing_goes_out_plain_once(self):
        fake = Fake([track(3)], SEARCH, publish_error="Graph API 400 audio refused")
        self.publish(fake)
        self.plain(fake)

    def test_rate_limit_at_publishing_waits_for_the_next_run(self):
        fake = Fake([track(3)], SEARCH, publish_error="Graph API 400: {\"code\":4,")
        with self.assertRaises(RuntimeError):
            self.publish(fake)
        self.assertEqual(fake.published, [])

    def test_uncertain_container_is_never_retried(self):
        fake = Fake([track(3)], SEARCH, publish_error="Network error: timed out")
        ask = Fake.__call__
        fake.fail = lambda p, q: None
        P.call_graph = lambda p, q, method="GET": ({"status_code": "PUBLISHED"} if q.get("fields") == "status_code"
                                                   else ask(fake, p, q, method))
        with self.assertRaises(RuntimeError):
            P.publish_reel("ig", self.post, self.manifest)
        self.assertEqual(fake.published, [])

    def test_records_keep_the_music(self):
        self.assertIn("music", P.RECORD_KEYS)

    def test_history_joins_music_and_results(self):
        self.post.update(published_id="m1", published_at_utc=NOW.isoformat(), music=dict(attached=True, audio_id="3",
                         title="Track 3", artist="A3", topic="puzzle", audio_volume=10, video_volume=100))
        perf = dict(updated_utc="x", media=[dict(id="m1", kind="reel", reach=100, views=150, likes=1, comments=0, shares=0,
                                                 saved=2, ig_reels_avg_watch_time=10000, hours_live=30)])
        row = T.update_history([self.post], perf, {"t1": 20.0}, account="805scorelab")["m1"]
        self.assertEqual((row["watch_share"], row["audio_id"], row["saved"], row["attached"]), (.5, "3", 2, True))
        perf["media"] = []
        self.assertIn("m1", T.update_history([self.post], perf, {}))


if __name__ == "__main__":
    unittest.main()
