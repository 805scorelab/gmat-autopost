"""
Trending Audio Engine: picks a track from Instagram's own library for a Reel. Standard library only.

It uses Meta's Audio API (GET /ig_audio, Instagram API with Facebook Login) and nothing else: no downloads of songs from
other places, no paid service, no hand-kept song list. publish.py attaches the chosen track with audio_configuration.

    plans = choose(...)      a ranked list of tracks to try, best first; an empty list means "publish without music"

Rules this file keeps:
  - choose() never raises. Any problem ends in an empty list and a reason, and the Reel goes out as before.
  - Only facts Meta returned are used. Meta gives a trending ORDER, not a popularity number, so the "trend" part of the
    score is the position in that list. A part with no data has its weight shared among the others.
  - Meta has no parameter for the start of a track: it always plays from 0:00, so the opening is what gets measured.
"""
import array
import hashlib
import importlib
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(ROOT, "config", "music.json")
HISTORY = os.path.join(ROOT, "docs", "daily", "music-performance.json")
VOICE_LUFS = -14.0            # our masters (build/studio/gate.py: -16 to -14 LUFS)
SILENT_LUFS = -38.0           # an opening quieter than this is as good as no music


# ------------------------------------------------------------------------------------------------ settings
def load_config():
    with open(CONFIG, encoding="utf-8") as handle:
        return json.load(handle)


def live_flag(repo, token=None):
    """The off switch as it stands on main now, so that a run that started an hour ago obeys it too. None = unknown."""
    try:
        headers = {"Accept": "application/vnd.github.raw+json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        request = urllib.request.Request(f"https://api.github.com/repos/{repo}/contents/config/music.json?ref=main",
                                         headers=headers)
        with urllib.request.urlopen(request, timeout=15) as response:
            return bool(json.loads(response.read())["enabled"])
    except Exception:
        return None


def switched_off(config, repo=None):
    if os.environ.get("TRENDING_AUDIO", "").strip().lower() in ("off", "false", "0", "no"):
        return "switched off by the repository variable TRENDING_AUDIO"
    if not config.get("enabled"):
        return "switched off in config/music.json"
    if repo and live_flag(repo, os.environ.get("GITHUB_TOKEN")) is False:
        return "switched off in config/music.json on main"
    return None


# ------------------------------------------------------------------------------------------------ the video
def video_kind(post):
    if post.get("music_kind"):
        return post["music_kind"]
    return "text_only" if post.get("audio") == "silent" else "voiceover"


def topic_of(channel, text):
    """The channel topic whose words appear most in the caption and concept; the default topic when none does."""
    low = text.lower()
    best, hits = None, 0
    for topic in channel["topics"]:
        n = sum(len(re.findall(r"\b" + re.escape(w), low)) for w in topic["match"])
        if n > hits:
            best, hits = topic, n
    return best or next(t for t in channel["topics"] if t["name"] == channel["default_topic"])


# ------------------------------------------------------------------------------------------------ discovery
class Library:
    """GET /ig_audio with a small file cache, so that Reels published by the same run share the answers."""

    def __init__(self, graph, user_id, cache_hours=3, folder=None):
        self.graph, self.user_id, self.ttl = graph, user_id, cache_hours * 3600
        self.folder = folder or os.path.join(os.environ.get("RUNNER_TEMP") or tempfile.gettempdir(), "ig-audio-cache")
        self.calls, self.errors = 0, []

    def fetch(self, audio_type="music", query=None, limit=None):
        """The tracks in Meta's order, or None when the request failed. limit also sets how many pages are read: Meta
        returns fewer tracks a page than asked for (60 for 100, 30 Dec 2026)."""
        params = {"audio_type": audio_type, "user_id": self.user_id}
        if query:
            params["search_query"] = query
        if limit:
            params["limit"] = str(limit)
        path = os.path.join(self.folder, hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()[:24])
        try:
            if time.time() - os.path.getmtime(path) < self.ttl:
                with open(path, encoding="utf-8") as handle:
                    return json.load(handle)
        except (OSError, ValueError):
            pass
        rows, after = [], None
        while True:
            page = self.request(dict(params, after=after) if after else params)
            if page is None and not rows:
                return None
            have = {t["audio_id"] for t in rows}
            fresh = [t for t in (page or {}).get("audio", []) if t.get("audio_id") and t["audio_id"] not in have]
            rows += fresh
            after = (((page or {}).get("paging") or {}).get("cursors") or {}).get("after")
            if not limit or not fresh or not after or len(rows) >= limit:
                break
        try:
            os.makedirs(self.folder, exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(rows, handle)
        except OSError:
            pass
        return rows

    def request(self, params):
        for attempt in range(2):
            try:
                self.calls += 1
                return self.graph("ig_audio", params)
            except Exception as error:
                self.errors.append(str(error)[:200])
                if attempt or not re.search(r"Graph API 5\d\d|Network error", str(error)):
                    return None                     # a refusal or a rate limit is not repeated
                time.sleep(3)


def same_track(track):
    return (str(track.get("title", "")).lower().strip(), str(track.get("display_artist", "")).lower().strip())


def match_strength(lists):
    """track key -> 0..1, from the best position over several search answers. None when every search failed."""
    lists = [rows for rows in lists if rows is not None]
    if not lists:
        return None
    out = {}
    for rows in lists:
        for i, track in enumerate(rows):
            out[same_track(track)] = max(out.get(same_track(track), 0), 1 - 0.5 * i / max(len(rows), 1))
    return out


# ------------------------------------------------------------------------------------------------ history
def load_history(path=None):
    try:
        with open(path or HISTORY, encoding="utf-8") as handle:
            return json.load(handle)["reels"]
    except Exception:
        return {}


def outcomes(history, learning):
    """[(row, result)] for Reels that carried music and are old enough. result 1.0 = the channel's median Reel. It
    averages watch share and log reach against ALL recent Reels. It is a correlation: the topic matters more."""
    old = [r for r in history.values() if (r.get("hours_live") or 0) >= learning["min_hours_live"]
           and r.get("watch_share") and r.get("reach")]
    if len(old) < 4:
        return []
    watch = statistics.median(r["watch_share"] for r in old)
    reach = statistics.median(math.log(r["reach"] + 1) for r in old)
    return [(r, (r["watch_share"] / watch + math.log(r["reach"] + 1) / reach) / 2) for r in old if r.get("audio_id")]


def performance_score(track, topic, results, learning):
    """0..1 with 0.5 = usual, or None until enough Reels with music exist. Pulled towards 0.5 when evidence is thin."""
    if len(results) < learning["min_reels"]:
        return None
    total, weight = 3.0, 3.0                                    # three imaginary average Reels
    for row, result in results:
        w = (1.0 if row["audio_id"] == track["audio_id"] else
             0.5 if row.get("artist") and row["artist"] == track.get("display_artist") else
             0.1 if row.get("topic") == topic["name"] else 0)
        total, weight = total + w * result, weight + w
    return max(0.0, min(1.0, 0.5 + (total / weight - 1)))


def days_since(stamp, now):
    return (now - datetime.fromisoformat(stamp.replace("Z", "+00:00"))).total_seconds() / 86400


def variety_score(track, used, now, rules):
    """1 = fresh; lower when the track or its artist was used lately. used = [(audio_id, artist, published_utc)]"""
    score = 1.0
    for audio_id, artist, stamp in used:
        age = days_since(stamp, now)
        if audio_id == track["audio_id"]:
            score = min(score, min(1.0, age / 60))
        elif artist and artist == track.get("display_artist") and age < rules["artist_days"]:
            score = min(score, 0.4)
    return score


# ------------------------------------------------------------------------------------------------ scoring
def weights_now(config, n_results):
    """The owner's starting weights. The performance part grows (0.10 to 0.20) as real results come in."""
    w, learn = dict(config["weights"]), config["learning"]
    if n_results > learn["min_reels"]:
        grown = min(1.0, (n_results - learn["min_reels"]) / max(1, learn["full_reels"] - learn["min_reels"]))
        target = w["performance"] + (learn["max_performance_weight"] - w["performance"]) * grown
        scale = (1 - target) / (1 - w["performance"])
        w = {k: (target if k == "performance" else v * scale) for k, v in w.items()}
    return w


def weighted(parts, weights):
    """Weighted mean of the parts that have data; the weight of a missing part is shared among the others."""
    known = {k: v for k, v in parts.items() if v is not None}
    total = sum(weights[k] for k in known)
    return sum(weights[k] * v for k, v in known.items()) / total if total else 0.0


def unsuitable(track, seconds, config, now):
    title = f"{track.get('title', '')} {track.get('display_artist', '')}".lower()
    words = set(re.findall(r"[a-z]+", title))
    if (track.get("duration_in_ms") or 0) < seconds * 1000:
        return "shorter than the Reel"
    if words & set(config["blocked_words"]):
        return "blocked word"
    for word, months in config["seasonal_words"].items():
        if word in words and now.month not in months:
            return "out of season"
    return None


def instrumental(track):
    return "instrumental" in str(track.get("title", "")).lower()


def rank(trending, by_topic, by_mood, originals, topic, seconds, kind, config, results, used, now, spoken=True,
         fit=None):
    """Every usable track, best first, as dicts with tier, score and parts.
    Tiers (the owner's fallback order): 1 trending and matching, 2 trending, 3 original sounds, 4 other library music."""
    top = config["limits"]["tier1_top"]
    position = {same_track(t): i for i, t in reversed(list(enumerate(trending or [])))}
    topic_match, mood_match = match_strength(by_topic), match_strength(by_mood)
    pool = {}
    for rows in [trending or []] + [r or [] for r in by_topic + by_mood] + [originals or []]:
        for track in rows:
            key = (track["audio_id"],) if track.get("audio_type") == "original_sound" else same_track(track)
            pool.setdefault(key, track)
    weights, out = weights_now(config, len(results)), []
    for key, track in pool.items():
        if unsuitable(track, seconds, config, now):
            continue
        original = track.get("audio_type") == "original_sound"
        place = position.get(key)
        trend = None if trending is None or original else 0.0 if place is None else 1 - place / len(trending)
        relevance = None if topic_match is None else topic_match.get(key, 0.0)
        mood = None if mood_match is None else mood_match.get(key, 0.0)
        matching = bool(relevance or mood)
        measured = (fit or {}).get(track["audio_id"])
        if measured is not None:                     # what the track sounds like, when Meta's search does not list it
            mood = max(mood or 0.0, measured)
        emotion = mood
        if spoken and mood is not None:              # sung words compete with a narrator; only the title can tell us
            emotion = 0.7 * mood + 0.3 * (1.0 if instrumental(track) else 0.0 if "feat." in track.get("title", "") else 0.4)
        performance = performance_score(track, topic, results, config["learning"])
        recent = [days_since(s, now) for a, _, s in used if a == track["audio_id"]]
        if recent and min(recent) < config["variety"]["no_repeat_days"] \
                and (performance or 0) < config["variety"]["repeat_ok_performance"]:
            continue
        parts = dict(trend=trend, relevance=relevance, emotion=emotion, performance=performance,
                     variety=variety_score(track, used, now, config["variety"]))
        listed = place is not None and place < top
        tier = 3 if original else 1 if listed and matching else 2 if listed else 4
        if tier == 2 and spoken and not instrumental(track):
            continue                                 # nothing says it fits, and it may have vocals over the narrator
        if tier == 4 and not matching:
            continue
        out.append(dict(track=track, tier=tier, score=round(weighted(parts, weights), 4), parts=parts,
                        trend_rank=None if place is None else place + 1))
    return sorted(out, key=lambda c: (c["tier"], -c["score"], c["track"]["audio_id"]))


# ------------------------------------------------------------------------------------------------ volume
def find_ffmpeg():
    if shutil.which("ffmpeg"):
        return shutil.which("ffmpeg")
    for attempt in (1, 2):
        try:
            importlib.invalidate_caches()
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            # a run that started before the workflow installed the meter fetches it here (free, pinned by hash)
            if attempt == 2 or os.environ.get("GITHUB_ACTIONS") != "true":
                return None
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--only-binary=:all:",
                                "--require-hashes", "-r", os.path.join(ROOT, ".github", "scripts", "meter.txt")],
                               check=True, capture_output=True, timeout=90)
            except Exception:
                return None


def listen(track, seconds):
    """Measure the part that will play, from the preview Meta supplies for this purpose; the copy is deleted at once.
    dict(lufs, pace = attacks per second, brightness = zero crossings per second); None when it cannot be measured."""
    ffmpeg, url = find_ffmpeg(), track.get("download_url")
    if not ffmpeg or not url or not url.startswith("https://"):
        return None
    path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False) as handle:
            path = handle.name
            with urllib.request.urlopen(url, timeout=20) as response:
                handle.write(response.read(20_000_000))
        done = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-t", f"{seconds:.2f}", "-i", path, "-vn", "-af",
                               "ebur128", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, timeout=40)
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", done.stderr.decode(errors="replace"))[-1])
        return dict(lufs=lufs, **pace_and_brightness(done.stdout))
    except Exception:
        return None
    finally:
        if path:
            os.unlink(path)


def pace_and_brightness(pcm, rate=8000):
    x = array.array("h", pcm[:len(pcm) // 2 * 2])
    hop = rate // 40                                                    # 25 ms steps
    level = [math.log(1 + sum(v * v for v in x[i:i + hop]) / hop) for i in range(0, len(x) - hop, hop)]
    rise = [max(0.0, b - a) for a, b in zip(level, level[1:])]
    floor = max(0.35, 2 * sum(rise) / max(len(rise), 1))                # an attack stands out from the usual movement
    attacks, last = 0, -9
    for i, value in enumerate(rise):
        if value > floor and i - last >= 4:
            attacks, last = attacks + 1, i
    seconds = max(len(x) / rate, 0.1)
    return dict(pace=round(attacks / seconds, 2),
                brightness=round(sum((a < 0) != (b < 0) for a, b in zip(x, x[1:])) / seconds))


def energy_fit(heard, wanted):
    """audio_id -> 0..1: how close each measured track is to the energy this topic wants. Energy is the track's place
    among today's candidates in pace and brightness, so no outside scale is invented. Needs 4 measured tracks."""
    known = {k: v for k, v in heard.items() if v and v["lufs"] > SILENT_LUFS}
    if len(known) < 4:
        return {}
    def place(field):
        order = sorted(v[field] for v in known.values())
        return {k: (order.index(v[field]) + len(order) - 1 - order[::-1].index(v[field])) / 2 / (len(order) - 1)
                for k, v in known.items()}
    pace, bright = place("pace"), place("brightness")
    return {k: 1 - abs((pace[k] + bright[k]) / 2 - wanted) for k in known}


def music_volume(kind, loudness, config):
    """Meta's audio_volume (whole number, 1 to 100). Inside the band for this kind of video, set so that the track
    sits gap_lu below the narration when its loudness is known, otherwise the middle of the band. Meta does not document
    the curve behind the number; a linear gain is assumed, and the band is the safety limit."""
    rule = config["volumes"][kind]
    low, high = rule["music"]
    if loudness is None:
        value = (low + high) / 2
    else:
        value = 100 * 10 ** ((VOICE_LUFS - rule["gap_lu"] - loudness) / 20)
    return int(max(1, min(100, round(max(low, min(high, value))))))


# ------------------------------------------------------------------------------------------------ the decision
def choose(post, text, seconds, account, graph, user_id, used=(), history=None, config=None, now=None, repo=None,
           library=None, measure=None):
    """(plans, reason). plans: up to limits.max_attempts dicts, best first, each with what publish.py needs and what the
    log records. Never raises."""
    try:
        config = config or load_config()
        now = now or datetime.now(timezone.utc)
        measure = measure or listen
        started = time.monotonic()
        off = switched_off(config, repo)
        if off:
            return [], off
        channel = config["channels"].get(account)
        if not channel:
            return [], f"no music settings for {account}"
        if post.get("music_off"):
            return [], "this post asks for no music"
        kind = video_kind(post)
        if not post.get("video_clean") and post.get("audio") != "silent" and not post.get("no_score"):
            return [], "the film carries our own score and has no version without it"
        limits, topic = config["limits"], topic_of(channel, text)
        library = library or Library(graph, user_id, limits["cache_hours"])
        k = limits["queries_per_axis"]

        def search(query):
            return library.fetch(query=query) if time.monotonic() - started < limits["budget_seconds"] else None
        trending = library.fetch(limit=limits["trending_size"])
        by_topic = [search(q) for q in topic["topic_queries"][:k]]
        by_mood = [search(q) for q in topic["mood_queries"][:k]]
        originals = library.fetch("original_sound") if channel.get("original_sounds") else None
        results = outcomes(load_history() if history is None else history, config["learning"])
        spoken = kind in ("voiceover", "dialogue", "tutorial")

        def ranking(fit=None):
            return rank(trending, by_topic, by_mood, originals, topic, seconds + 0.5, kind, config, results, list(used),
                        now, spoken, fit)

        ranked, heard = ranking(), {}
        best = ranked[0]["tier"] if ranked else None
        for cand in [c for c in ranked if c["tier"] == best][:limits["listen_top"]]:
            if time.monotonic() - started < limits["budget_seconds"]:
                heard[cand["track"]["audio_id"]] = measure(cand["track"], seconds)
        ranked = ranking(energy_fit(heard, topic.get("energy", 0.5)))
        if not ranked:
            return [], "no eligible track" + (f" ({library.errors[-1]})" if library.errors else "")
        plans = []
        for cand in ranked:
            if len(plans) >= limits["max_attempts"]:
                break
            key = cand["track"]["audio_id"]
            if key not in heard and time.monotonic() - started < limits["budget_seconds"]:
                heard[key] = measure(cand["track"], seconds)
            sound = heard.get(key) or {}
            loudness = sound.get("lufs")
            if loudness is not None and too_quiet(kind, loudness, config):
                continue
            t = cand["track"]
            plans.append(dict(
                audio_id=str(t["audio_id"]), audio_type=t.get("audio_type") or "music", title=t.get("title"),
                artist=t.get("display_artist") or t.get("ig_username"), duration_ms=t.get("duration_in_ms"),
                ads_eligible=t.get("is_ads_eligible"), tier=cand["tier"], score=cand["score"],
                parts={a: None if b is None else round(b, 3) for a, b in cand["parts"].items()},
                trend_rank=cand["trend_rank"], trend_list=None if trending is None else len(trending),
                topic=topic["name"], category=channel["category"], kind=kind, opening_lufs=loudness,
                pace=sound.get("pace"), brightness=sound.get("brightness"),
                audio_volume=music_volume(kind, loudness, config), video_volume=config["volumes"][kind]["video"],
                chosen_utc=now.isoformat(timespec="seconds")))
        return plans, "" if plans else "every candidate opens too quietly"
    except Exception as error:
        return [], f"music engine error: {type(error).__name__}: {str(error)[:160]}"


def too_quiet(kind, loudness, config):
    """True when even the top of the allowed volume leaves the track more than 4 LU under its target: the viewer would
    hear no music (30 Dec 2026: "Plays" opened at -22.8 LUFS and sat 25 LU under the narrator)."""
    rule = config["volumes"][kind]
    reached = loudness + 20 * math.log10(rule["music"][1] / 100)
    return loudness < SILENT_LUFS or reached < VOICE_LUFS - rule["gap_lu"] - 4


def audio_configuration(plan):
    return json.dumps({"audio_id": plan["audio_id"], "audio_volume": plan["audio_volume"],
                       "video_volume": plan["video_volume"]})


OWN_AUDIO_LINE = "Original audio by 805 Score Lab."


def credit(caption, plan):
    """A Reel with a library track must not claim "Original audio": the line becomes the music credit."""
    clean = re.sub(r"\s+", " ", re.sub("[\u2012-\u2015]", "-", f"{plan['title']} by {plan['artist']}")).strip()
    line = f"Music: {clean}, from Instagram's audio library. Sound effects by 805 Score Lab."
    return caption.replace(OWN_AUDIO_LINE, line)


# ------------------------------------------------------------------------------------------------ results
def update_history(posts, performance, durations, path=None, account=None):
    """Join what was published (posts.json) with how it did (performance.json). One row per Reel, kept for good: the
    insights refresh only reads the newest posts. Reels without music are kept too, as the comparison."""
    path = path or HISTORY
    rows, by_id = load_history(path), {p["published_id"]: p for p in posts if p.get("published_id")}
    for m in performance.get("media", []):
        post = by_id.get(m["id"])
        if m.get("kind") != "reel" or not post or m.get("reach") is None:
            continue
        music, seconds = post.get("music") or {}, durations.get(post["id"])
        watch = m.get("ig_reels_avg_watch_time")
        attached = bool(music.get("attached"))
        row = dict(account=account, post=post["id"], published_utc=post.get("published_at_utc"), attached=attached,
                   reason=None if attached else music.get("reason") or "published before the music engine",
                   duration_s=seconds, avg_watch_ms=watch,
                   watch_share=round(watch / 1000 / seconds, 3) if watch and seconds else None,
                   hours_live=m.get("hours_live"), updated_utc=performance.get("updated_utc"))
        row.update({k: m.get(k) for k in ("views", "reach", "likes", "comments", "shares", "saved")})
        if attached:
            row.update({k: music.get(k) for k in ("audio_id", "audio_type", "title", "artist", "category", "topic",
                                                  "tier", "score", "trend_rank", "trend_list", "audio_volume",
                                                  "video_volume")})
        rows[m["id"]] = row
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(dict(doc="Written by publish.py (insights). Reels with and without library music. Differences are "
                           "correlations: topic, slot and film quality change too.", reels=rows), handle, indent=1,
                  ensure_ascii=False)
        handle.write("\n")
    return rows
