"""
Publish scheduled Instagram posts for @805scorelab through Meta's Content Publishing API.

Run by GitHub Actions on a cron. Reads posts.json, finds entries whose scheduled time has passed and that have no
published_id, publishes them (carousel, reel or story), and writes the media id back into the manifest. Ported from
pietrocappellaro31-art/ib-autopost (the sister page), with every trap that page hit kept as a guard.

Environment (repository secrets):
    IG_ACCESS_TOKEN   system-user token with instagram_content_publish (never printed)
    IG_USER_ID        optional; otherwise discovered from the token's Pages

Modes:
    python publish.py                  publish anything due (cron default)
    python publish.py --selftest       create one image container, publish nothing, print PASS
    python publish.py --reel-selftest <branch> <file>   upload a Reel container, publish nothing
    python publish.py --audio-test     choose library music for the queued Reels and let Meta process one container with it,
                                       publish nothing
    python publish.py --insights       record recent post performance into docs/daily/performance.*, plus the
                                       follower count into docs/daily/followers.csv

Invariants:
    - A post with a published_id is never touched again (the only guard against a double publish).
    - Containers are created at publish time only; they expire after 24 hours.
    - At most 2 carousels, 2 reels and 1 story per Eastern day; at most 1 overdue post per format per run.
    - The token is stripped from every error body before printing (the repo and its logs are public).
"""

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, time as clock, timedelta, timezone
from zoneinfo import ZoneInfo

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))      # also found under python3 -I
    import trending_audio
except Exception as _error:           # the music engine is optional: a fault in it never stops publishing
    trending_audio = None
    print(f"music engine not loaded: {_error}", file=sys.stderr)

EASTERN = ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(ROOT, "posts.json")
REPO = os.environ.get("GITHUB_REPOSITORY", "805scorelab/gmat-autopost")

DAILY_CAP = {"carousel": 2, "reel": 3, "story": 1}   # 4 Dec: 3 Reels + 1 carousel a day (cap kept at 2 carousels)          # per Eastern day, all from the manifest
MAX_ATTEMPTS = 3                                              # a post that failed 3 times waits for a person
LATE_HOURS = 6                                                # later than this, a post moves to its slot's next turn
PROBE_HOURS = 6                                               # while Meta blocks the app, probe once every 6 hours
BLOCK_MARKERS = ("API access blocked", "2207042", "temporarily blocked", "unusual activity", "\"code\":368",
                 "\"code\":4,", "\"code\":17,", "\"code\":32,", "\"code\":613")

GRAPH_VERSION = "v21.0"
GRAPH_ROOT = f"https://graph.facebook.com/{GRAPH_VERSION}"
POLL_SECONDS = 10
POLL_ATTEMPTS = 30            # images: 5 minutes
VIDEO_POLL_ATTEMPTS = 60      # video transcoding: 10 minutes
COPYRIGHT_POLL_ATTEMPTS = 9    # Meta's copyright check is waited for up to 90 seconds
MUSIC_POLL_ATTEMPTS = 30      # with library music: 5 minutes, then the Reel goes out without it


# --------------------------------------------------------------------------------------------------- Graph API
def _token():
    return os.environ["IG_ACCESS_TOKEN"]


def _scrub(text):
    token = os.environ.get("IG_ACCESS_TOKEN", "")
    return text.replace(token, "<token>") if token else text


def call_graph(path, params, method="GET"):
    """Send one request to the Graph API and return the decoded JSON."""
    params = dict(params, access_token=_token())
    url = f"{GRAPH_ROOT}/{path}"
    data = urllib.parse.urlencode(params).encode()
    request = (urllib.request.Request(f"{url}?{data.decode()}") if method == "GET"
               else urllib.request.Request(url, data=data, method="POST"))
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        body = _scrub(error.read().decode(errors="replace"))
        raise RuntimeError(f"Graph API {error.code} on {path}: {body}") from None
    except urllib.error.URLError as error:
        raise RuntimeError(_scrub(f"Network error on {path}: {error}")) from None


def wait_until_ready(container_id, attempts=POLL_ATTEMPTS):
    for _ in range(attempts):
        status = call_graph(container_id, {"fields": "status_code,status"})
        code = status.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container {container_id} ended as {code}: {status}")
        time.sleep(POLL_SECONDS)
    raise RuntimeError(f"Container {container_id} never finished processing")


def publish_container(ig_user_id, container_id):
    return call_graph(f"{ig_user_id}/media_publish", {"creation_id": container_id}, method="POST")["id"]


def remaining_quota(ig_user_id):
    """Trust the live number: Meta's docs disagree on the cap (50 vs 100 per 24h)."""
    result = call_graph(f"{ig_user_id}/content_publishing_limit", {"fields": "quota_usage,config"})
    entry = (result.get("data") or [{}])[0]
    return entry.get("config", {}).get("quota_total", 50) - entry.get("quota_usage", 0)


def is_block_error(error):
    return any(marker in str(error) for marker in BLOCK_MARKERS)


def resolve_ig_user_id():
    explicit = os.environ.get("IG_USER_ID", "").strip()
    if explicit:
        return explicit
    result = call_graph("me/accounts", {"fields": "name,instagram_business_account{id,username}"})
    found = [(p.get("name"), p["instagram_business_account"]["id"], p["instagram_business_account"].get("username"))
             for p in result.get("data", []) if p.get("instagram_business_account")]
    if not found:
        raise RuntimeError("No Instagram professional account is reachable from this token. Check that the Page is "
                           "assigned to the system user and that the Instagram account is connected to that Page.")
    if len(found) > 1:
        raise RuntimeError("Several Instagram accounts reachable: "
                           + ", ".join(f"{u} ({i})" for _, i, u in found) + ". Set IG_USER_ID.")
    page, ig_id, username = found[0]
    print(f"Resolved @{username} ({ig_id}) via Page '{page}'")
    return ig_id


# --------------------------------------------------------------------------------------------------- media URLs
def media_url(manifest, name):
    return name if name.startswith("http") else manifest["media_base"] + urllib.parse.quote(name)


def branch_url(branch, name):
    """Reels wait on a temporary media/<slug> branch so MP4s never enter main's history."""
    return (f"https://raw.githubusercontent.com/{REPO}/refs/heads/{urllib.parse.quote(branch)}/"
            f"{urllib.parse.quote(name)}")


def video_location(manifest, post, key):
    name = post.get(key)
    if not name:
        return None
    return branch_url(post["media_branch"], name) if post.get("media_branch") else media_url(manifest, name)


def caption_of(post):
    if post.get("caption") is not None:
        return post["caption"]
    with open(os.path.join(ROOT, post["caption_file"]), encoding="utf-8") as handle:
        return handle.read().strip()


# --------------------------------------------------------------------------------------------------- publishers
CHILD_GAP_S = 8        # seconds between carousel item containers (owner OK, 24 Nov)
PUBLISH_GAP_S = 20     # seconds between the finished carousel container and media_publish
RATE_SUBCODE = "2207051"


def publish_carousel(ig_user_id, post, manifest):
    """Paced (24 Nov): every carousel since 23 Nov drew "Application request limit reached" (code 4, subcode 2207051)
    on media_publish while still going live, because ~11 requests went out within a few seconds. The item containers
    are now spaced CHILD_GAP_S apart and the publish call waits PUBLISH_GAP_S, so a carousel takes about 2 minutes."""
    children = []
    for i, name in enumerate(post["media"]):
        if i:
            time.sleep(CHILD_GAP_S)
        params = {"image_url": media_url(manifest, name), "is_carousel_item": "true"}
        children.append(call_graph(f"{ig_user_id}/media", params, method="POST")["id"])
    print(f"  {len(children)} item containers")
    time.sleep(CHILD_GAP_S)
    parent = call_graph(f"{ig_user_id}/media", {"media_type": "CAROUSEL", "children": ",".join(children),
                                                 "caption": caption_of(post)}, method="POST")["id"]
    wait_until_ready(parent)
    time.sleep(PUBLISH_GAP_S)
    try:
        return publish_container(ig_user_id, parent)
    except RuntimeError as error:
        if RATE_SUBCODE not in str(error):
            raise
        # Meta has flagged the burst, but so far the post has still gone live each time. Look before doing anything.
        print("  rate-limit answer on media_publish; checking whether the post went live anyway")
        time.sleep(60)
        live = already_on_instagram(ig_user_id, post, manifest)
        if live:
            post["note"] = "media_publish answered 2207051 but the post went live; recorded"
            return live
        raise


def reel_container(ig_user_id, post, manifest, music=None):
    """Meta fetches video_url itself. On the sister page the resumable binary upload refused every Reel of 40 s or
    more (ProcessingFailedError) while video_url from the branch worked, so video_url is the default."""
    params = {"media_type": "REELS", "video_url": video_location(manifest, post, "video"),
              "caption": caption_of(post), "share_to_feed": "true"}
    if music:                                      # Instagram library track; the film without our own score, if it has one
        params["video_url"] = video_location(manifest, post, "video_clean" if post.get("video_clean") else "video")
        params["caption"] = trending_audio.credit(caption_of(post), music)
        params["audio_configuration"] = trending_audio.audio_configuration(music)
    if post.get("ai_generated"):
        params["is_ai_generated"] = "true"        # only accepted at container creation
    if post.get("trial"):                          # trial Reel: shown to non-followers first (Meta changelog, Dec 2025)
        params["trial_params"] = json.dumps({"graduation_strategy": post["trial"]})
    cover = video_location(manifest, post, "cover")
    if cover:
        params["cover_url"] = cover
    elif post.get("thumb_offset_ms") is not None:
        params["thumb_offset"] = str(int(post["thumb_offset_ms"]))
    return call_graph(f"{ig_user_id}/media", params, method="POST")["id"]


def prepare_reel(ig_user_id, post, manifest, music=None, attempts=VIDEO_POLL_ATTEMPTS):
    """Create the container and wait until Meta has processed it. Nothing is public at this point."""
    try:
        container = reel_container(ig_user_id, post, manifest, music)
    except RuntimeError as error:
        text = str(error).lower()
        # Meta localises error_user_msg (Italian on this account), so match the subcode too: 2207081 = account not
        # eligible for trial Reels (7 Dec 2026, run 47930189999)
        if not post.get("trial") or not any(k in text for k in ("trial", "2207081")):
            raise
        # Meta refused the trial setting (e.g. account not eligible yet): nothing was created, so post it as a normal Reel
        print(f"  trial Reel refused ({str(error)[:160]}); publishing as a normal Reel")
        post["note"] = "trial refused by Meta; published as a normal Reel"
        post["trial_refused"] = post.pop("trial")
        container = reel_container(ig_user_id, post, manifest, music)
    print(f"  reel container {container}")
    wait_until_ready(container, attempts=attempts)
    return container


def reel_seconds(post):
    """Length of the film, as measured by the quality gate."""
    try:
        with open(os.path.join(APPROVALS, f"{post['id']}.json"), encoding="utf-8") as handle:
            return float(json.load(handle)["measured"]["duration_s"])
    except Exception:
        return None


def music_plans(ig_user_id, post, manifest):
    """Library tracks to try for this Reel, best first (trending_audio.py). An empty list = publish as always."""
    if trending_audio is None:
        return [], "music engine not loaded"
    try:
        used = [(p["music"]["audio_id"], p["music"].get("artist"), p["published_at_utc"]) for p in manifest["posts"]
                if (p.get("music") or {}).get("attached") and p.get("published_id") and p.get("published_at_utc")]
        text = caption_of(post)
        try:
            with open(os.path.join(ROOT, "docs", "studio", "catalog.json"), encoding="utf-8") as handle:
                film = next((e for e in json.load(handle)["entries"] if e.get("post_id") == post["id"]), {})
            text += " " + " ".join(str(film.get(k) or "") for k in ("pillar", "hook"))
        except Exception:
            pass
        return trending_audio.choose(post, text, reel_seconds(post) or 60, manifest["account"], call_graph, ig_user_id,
                                     used=used, repo=REPO)
    except Exception as error:
        return [], f"music step failed: {_scrub(str(error))[:160]}"


def copyright_matches(container_id):
    """Meta's own copyright check on the container: True = a match was found, None = no answer."""
    try:
        for _ in range(COPYRIGHT_POLL_ATTEMPTS):
            status = call_graph(container_id, {"fields": "copyright_check_status"}).get("copyright_check_status") or {}
            if status.get("status") != "in_progress":
                break
            time.sleep(POLL_SECONDS)
        print(f"  copyright check: {json.dumps(status)[:200]}")
        return bool(status.get("matches_found")) if "matches_found" in status else None
    except Exception as error:
        print(f"  copyright check not available: {_scrub(str(error))[:160]}")
        return None


def music_container(ig_user_id, post, manifest):
    """(container, plan) with a library track attached and processed, or (None, None). Never raises: any music problem
    ends in the normal Reel. post["music"] records what happened."""
    plans, reason = music_plans(ig_user_id, post, manifest)
    for plan in plans:
        print(f"  music: {plan['title']} by {plan['artist']} (tier {plan['tier']}, score {plan['score']}, "
              f"volume {plan['audio_volume']})")
        try:
            container = prepare_reel(ig_user_id, post, manifest, plan, attempts=MUSIC_POLL_ATTEMPTS)
            if copyright_matches(container):
                reason = "Meta's copyright check found a match"
                continue
            post["music"] = dict(plan, attached=True)
            return container, plan
        except Exception as error:
            reason = _scrub(str(error))[:200]
            print(f"  music attempt failed: {reason}", file=sys.stderr)
            if is_block_error(error):
                break                              # do not add requests to a rate limit
    post["music"] = dict(attached=False, reason=reason)
    print(f"  no library music: {reason}")
    return None, None


class NotPublished(RuntimeError):
    """media_publish failed and Meta still shows the container as unpublished."""


def publish_reel_container(ig_user_id, container, post, manifest):
    """media_publish, once. After an error, look before anyone may try again: a lost answer is not a failed post."""
    try:
        return publish_container(ig_user_id, container)
    except RuntimeError as error:
        print(f"  unclear answer on media_publish ({_scrub(str(error))[:160]}); checking the profile")
        time.sleep(60)
        live = already_on_instagram(ig_user_id, post, manifest)
        if live:
            post["note"] = "media_publish answered with an error but the Reel is live; recorded"
            return live
        if call_graph(container, {"fields": "status_code"}).get("status_code") == "FINISHED" and not is_block_error(error):
            raise NotPublished(str(error)) from None
        raise


def publish_reel(ig_user_id, post, manifest, publish=True):
    media_id = None
    if publish:
        container, plan = music_container(ig_user_id, post, manifest)
        if container:
            try:
                media_id = publish_reel_container(ig_user_id, container, post, manifest)
            except NotPublished as error:
                post["music"] = dict(attached=False, reason=f"not accepted at publishing: {str(error)[:160]}")
                print("  Meta did not publish the Reel with music; publishing it without")
    if media_id is None:
        container = prepare_reel(ig_user_id, post, manifest)
        if not publish:
            return container
        media_id = publish_reel_container(ig_user_id, container, post, manifest)
    if post.get("media_branch"):
        delete_branch(post["media_branch"])
    return media_id


def publish_story(ig_user_id, post, manifest):
    """Stories take no caption, and the API cannot add stickers (polls, quizzes, links)."""
    name = post["media"][0]
    params = {"media_type": "STORIES"}
    if name.lower().endswith(".mp4"):
        params["video_url"] = video_location(manifest, {**post, "v": name}, "v")
    else:
        params["image_url"] = media_url(manifest, name)
    if post.get("ai_generated"):
        params["is_ai_generated"] = "true"
    container = call_graph(f"{ig_user_id}/media", params, method="POST")["id"]
    wait_until_ready(container, attempts=VIDEO_POLL_ATTEMPTS if "video_url" in params else POLL_ATTEMPTS)
    return publish_container(ig_user_id, container)


def caption_head(caption):
    """How a caption starts, for the duplicate guard. The audio line differs when library music is attached, so the
    comparison stops before it."""
    return (caption or "").split("\nOriginal audio by")[0].split("\nMusic: ")[0].strip()[:90]


def already_on_instagram(ig_user_id, post, manifest):
    """Last guard against a double publish (21 Nov: a queued run started from a stale checkout and posted the same
    carousel twice). Before publishing, look at the account's recent media: a feed post or Reel whose caption starts
    the same way, posted in the last 48 hours, means this entry is already live. Stories carry no caption and expire,
    so they are matched by the time window only through the manifest."""
    if post["type"] == "story":
        return None
    head = caption_head(caption_of(post))
    res = call_graph(f"{ig_user_id}/media", {"fields": "id,caption,timestamp", "limit": "25"})
    for m in res.get("data", []):
        age_h = (datetime.now(timezone.utc) - utc(m["timestamp"].replace("+0000", "+00:00"))).total_seconds() / 3600
        if age_h <= 48 and caption_head(m.get("caption")) == head:
            return m["id"]
    return None


PUBLISHERS = {"carousel": publish_carousel, "reel": publish_reel, "story": publish_story}


def delete_branch(branch):
    token = os.environ.get("GITHUB_TOKEN")
    if not token or not branch.startswith("media/"):
        return
    request = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/git/refs/heads/{urllib.parse.quote(branch)}", method="DELETE",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(request, timeout=30)
        print(f"  deleted branch {branch}")
    except Exception as error:
        print(f"  branch {branch} not deleted: {error}", file=sys.stderr)


# --------------------------------------------------------------------------------------------------- scheduling
def utc(stamp):
    parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def load_manifest():
    with open(MANIFEST, encoding="utf-8") as handle:
        return json.load(handle)


def save_manifest(manifest):
    with open(MANIFEST, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def next_slot_time(post, now):
    """The next time this post's Eastern wall-clock slot comes round, converted per date (DST-safe)."""
    slot_et = utc(post["scheduled_utc"]).astimezone(EASTERN).time()
    day = now.astimezone(EASTERN).date()
    candidate = datetime.combine(day, clock(slot_et.hour, slot_et.minute), EASTERN)
    if candidate.astimezone(timezone.utc) <= now:
        candidate = datetime.combine(day + timedelta(days=1), clock(slot_et.hour, slot_et.minute), EASTERN)
    return candidate.astimezone(timezone.utc)


APPROVALS = os.path.join(ROOT, "docs", "studio", "approvals")


def benchmark_approved(post):
    """(ok, reason). The quality floor in code: the approval file must exist, name this post and this video, and record
    a passed gate (every hard check true, independent review >= 80, no hard failure)."""
    path = os.path.join(APPROVALS, f"{post['id']}.json")
    if not os.path.exists(path):
        return False, "no benchmark approval (constitution 22 Dec: nothing below V10.3 is published)"
    try:
        with open(path, encoding="utf-8") as handle:
            ap = json.load(handle)
    except Exception as error:
        return False, f"unreadable approval ({_scrub(str(error))[:60]})"
    if ap.get("id") != post["id"] or ap.get("video") != post.get("video"):
        return False, "approval does not match this post and video"
    if ap.get("gate") != "pass" or ap.get("hard_failures") or not all((ap.get("checks") or {"x": False}).values()):
        return False, "benchmark gate not passed"
    review = ap.get("review") or {}
    if (review.get("total") or 0) < 80 or not review.get("independent"):      # owner, 23 Dec 2026: floor 80, aim 90
        return False, "no independent review at 80/100 or above"
    return True, ""


def select_due(manifest, now):
    """Pick what to publish this run.

    Rules: unpublished and scheduled in the past; fewer than MAX_ATTEMPTS failures; a post more than LATE_HOURS late
    moves to its slot's next turn instead of going out at an odd hour; per format, at most the day's remaining cap
    and at most ONE post per run, so a recovered account never dumps a backlog in one scroll.
    """
    today = now.astimezone(EASTERN).date()
    published_today = {kind: 0 for kind in DAILY_CAP}
    for post in manifest["posts"]:
        if post.get("published_id") and post.get("published_at_utc"):
            if utc(post["published_at_utc"]).astimezone(EASTERN).date() == today:
                published_today[post["type"]] = published_today.get(post["type"], 0) + 1

    chosen, seen = [], set()
    for post in sorted(manifest["posts"], key=lambda p: p["scheduled_utc"]):
        if post.get("published_id"):
            continue
        kind = post["type"]
        if post.get("attempts", 0) >= MAX_ATTEMPTS:
            print(f"Skipping {post['id']}: failed {post['attempts']} times ({(post.get('last_error') or '')[:120]})")
            continue
        scheduled = utc(post["scheduled_utc"])
        if scheduled > now:
            continue
        if kind == "reel":
            # owner, 22 Dec 2026 (805 Score Lab constitution V1.0): no video below The Penny That Doubles V10.3 may be
            # published. A Reel goes out only with a passed benchmark-gate approval (build/studio/gate.py) on main.
            ok, why = benchmark_approved(post)
            if not ok:
                print(f"Holding {post['id']}: {why}")
                continue
        if (now - scheduled).total_seconds() > LATE_HOURS * 3600:
            moved = next_slot_time(post, now)
            post["scheduled_utc"] = moved.strftime("%Y-%m-%dT%H:%M:%SZ")
            post.setdefault("moved_log", []).append(f"{now:%Y-%m-%d %H:%M}Z missed slot, moved to {post['scheduled_utc']}")
            print(f"{post['id']} missed its slot by more than {LATE_HOURS} h; moved to {post['scheduled_utc']}")
            continue
        if kind in seen:
            continue
        if published_today.get(kind, 0) >= DAILY_CAP.get(kind, 0):
            print(f"Daily cap reached for {kind} ({DAILY_CAP.get(kind)}); holding {post['id']}")
            continue
        seen.add(kind)
        chosen.append(post)
    return chosen


# --------------------------------------------------------------------------------------------------- modes
def selftest(ig_user_id, manifest):
    image_url = media_url(manifest, manifest.get("selftest_image", "selftest.jpg"))
    print(f"Self-test against {image_url}")
    print(f"  remaining quota in this 24h window: {remaining_quota(ig_user_id)}")
    container = call_graph(f"{ig_user_id}/media", {"image_url": image_url, "is_carousel_item": "true"},
                           method="POST")["id"]
    wait_until_ready(container)
    print(f"  container {container} reached FINISHED")
    story = next((p for p in manifest["posts"] if p["type"] == "story" and not p.get("published_id")), None)
    if story:                                   # the Story path too: a STORIES container, never published
        sc = call_graph(f"{ig_user_id}/media", {"media_type": "STORIES",
                                                 "image_url": media_url(manifest, story["media"][0])}, method="POST")["id"]
        wait_until_ready(sc)
        print(f"  story container {sc} for {story['id']} reached FINISHED")
    print("PASS - credentials, media hosting and the publishing API all work. Nothing was posted.")
    return 0


def reel_selftest(ig_user_id, manifest, branch, name):
    post = dict(caption="Self-test, not published.", media_branch=branch, video=name, ai_generated=True)
    container = publish_reel(ig_user_id, post, manifest, publish=False)
    print(f"  container {container} FINISHED (nothing published)")
    print("PASS - the Reel upload path works. Nothing was posted.")
    return 0


def audio_test(ig_user_id, manifest):
    """Trending Audio Engine against the real API, publishing nothing: choose for every queued Reel, let Meta process
    one container with the chosen track, then prove that a bad track falls back to the normal Reel."""
    queued = [p for p in manifest["posts"] if p["type"] == "reel" and not p.get("published_id") and not p.get("held")]
    if not queued:
        print("No queued Reel to test with.")
        return 0
    chosen = []
    for post in queued:
        plans, reason = music_plans(ig_user_id, post, manifest)
        print(f"{post['id']}: " + (json.dumps(plans, ensure_ascii=False, indent=1) if plans else f"no music ({reason})"))
        chosen += [(post, plans)] if plans else []
    if not chosen:
        print("FAIL - no queued Reel got a track.", file=sys.stderr)
        return 1
    post = dict(chosen[0][0])
    container, plan = music_container(ig_user_id, post, manifest)
    if not container:
        print("FAIL - Meta did not process a container with music.", file=sys.stderr)
        return 1
    print(f"  container {container} FINISHED with '{plan['title']}' (nothing published)")
    print("  " + trending_audio.credit(caption_of(post), plan).splitlines()[-2])
    try:
        prepare_reel(ig_user_id, dict(post), manifest, dict(plan, audio_id="1"), attempts=MUSIC_POLL_ATTEMPTS)
        print("  note: Meta accepted a made-up audio id at container creation")
    except RuntimeError as error:
        print(f"  a made-up audio id is refused, as expected: {str(error)[:260]}")
    container = prepare_reel(ig_user_id, dict(post), manifest)
    print(f"  fallback container {container} without music FINISHED (nothing published)")
    print("PASS - discovery, selection, container with music and fallback all work. Nothing was posted.")
    return 0


PERF_JSON = os.path.join(ROOT, "docs", "daily", "performance.json")
PERF_MD = os.path.join(ROOT, "docs", "daily", "performance.md")
METRICS = {"reel": ("reach", "views", "saved", "shares", "total_interactions", "likes", "comments",
                    "ig_reels_avg_watch_time", "follows"),
           "feed": ("reach", "views", "saved", "shares", "total_interactions", "likes", "comments", "follows")}


def collect_insights(ig_user_id, limit=20):
    """Cheap by design (24 Nov): the old version made one call per metric per post (up to 360 calls) right after a
    publish, which is the likely cause of Meta's "Application request limit reached" on the next carousel. Now one
    call per post with all metrics; metrics Meta refuses are found once on the first post and remembered."""
    res = call_graph(f"{ig_user_id}/media", {"fields": "id,caption,media_product_type,media_type,timestamp,permalink",
                                              "limit": str(limit)})
    try:
        known = json.load(open(PERF_JSON)).get("accepted", {})
    except Exception:
        known = {}
    rows, unavailable = [], set()
    for media in res.get("data", []):
        kind = "reel" if media.get("media_product_type") == "REELS" else "feed"
        if kind not in known:
            ok = []
            for name in METRICS[kind]:
                try:
                    call_graph(f"{media['id']}/insights", {"metric": name})
                    ok.append(name)
                except Exception:
                    unavailable.add(f"{kind} {name}")
            known[kind] = ok
        got = {}
        if known[kind]:
            try:
                for m in call_graph(f"{media['id']}/insights", {"metric": ",".join(known[kind])}).get("data", []):
                    got[m["name"]] = (m.get("values") or [{}])[0].get("value", m.get("total_value", {}).get("value"))
            except Exception as error:
                got["error"] = _scrub(str(error))[:80]
        when = utc(media["timestamp"].replace("+0000", "+00:00"))
        rows.append(dict(id=media["id"], kind=kind if kind == "reel" else media.get("media_type", "").lower(),
                         permalink=media.get("permalink"),
                         posted_et=when.astimezone(EASTERN).strftime("%Y-%m-%d %a %H:%M"),
                         hours_live=round((datetime.now(timezone.utc) - when).total_seconds() / 3600, 1),
                         caption=(media.get("caption") or "").split("\n")[0][:90], **got))
    return dict(updated_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), media=rows,
                unavailable=sorted(unavailable), accepted=known)


def write_performance(perf):
    os.makedirs(os.path.dirname(PERF_JSON), exist_ok=True)
    with open(PERF_JSON, "w", encoding="utf-8") as handle:
        json.dump(perf, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    rows = sorted([r for r in perf["media"] if r["hours_live"] >= 24], key=lambda r: -(r.get("reach") or 0))
    lines = ["# Performance (written by publish.py; do not edit by hand)", "",
             f"Updated {perf['updated_utc']} UTC. Posts live 24 hours or more, best reach first.", "",
             "| Posted (ET) | Kind | Reach | Views | Saves | Shares | Comments | Follows | Avg watch ms | Line 1 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['posted_et']} | {r['kind']} | {r.get('reach', '')} | {r.get('views', '')} | "
                     f"{r.get('saved', '')} | {r.get('shares', '')} | {r.get('comments', '')} | {r.get('follows', '')} | "
                     f"{r.get('ig_reels_avg_watch_time', '')} | {r['caption'].replace('|', '/')} |")
    if perf.get("unavailable"):
        lines += ["", "Not readable with the current token: " + ", ".join(perf["unavailable"])]
    with open(PERF_MD, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


FOLLOWERS_CSV = os.path.join(ROOT, "docs", "daily", "followers.csv")
FOLLOWERS_HEADER = ("date_et", "followers_count", "media_count")


def collect_account(ig_user_id):
    """One extra call per insights run (30 Nov): the account's follower and media counts."""
    res = call_graph(ig_user_id, {"fields": "followers_count,media_count"})
    if not isinstance(res.get("followers_count"), int):
        raise RuntimeError("followers_count missing from the account answer")
    return dict(followers_count=res["followers_count"], media_count=res.get("media_count"),
                updated_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))


def record_followers(account, path=None):
    """One row per Eastern day in followers.csv; a later run on the same day updates that day's row."""
    path = path or FOLLOWERS_CSV
    day = utc(account["updated_utc"]).astimezone(EASTERN).strftime("%Y-%m-%d")
    media = account.get("media_count")
    row = [day, str(account["followers_count"]), "" if media is None else str(media)]
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            rows = [r for r in csv.reader(handle) if r][1:]
    except FileNotFoundError:
        rows = []
    rows = sorted([r for r in rows if r[0] != day] + [row], key=lambda r: r[0])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(FOLLOWERS_HEADER)
        writer.writerows(rows)


def with_account(ig_user_id, perf):
    """Add perf["account"] and the day's followers.csv row. Never raises: a failure is logged and the last known
    account object is kept, so the insights refresh and publishing are unaffected."""
    try:
        account = collect_account(ig_user_id)
        record_followers(account)
        perf["account"] = account
        print(f"  account: {account['followers_count']} followers, {account['media_count']} media")
    except Exception as error:
        print(f"  follower count not recorded: {_scrub(str(error))[:200]}", file=sys.stderr)
        try:
            with open(PERF_JSON, encoding="utf-8") as handle:
                previous = json.load(handle).get("account")
            if previous:
                perf["account"] = previous
        except Exception:
            pass
    return perf


def collect_weekly_views(ig_user_id):
    """Account-wide views and reach for the last 7 complete Eastern days and the 7 before (owner's weekly email,
    30 Dec 2026). Four read-only calls. Meta says these numbers can lag by up to 48 hours."""
    today = datetime.now(timezone.utc).astimezone(EASTERN).replace(hour=0, minute=0, second=0, microsecond=0)
    out = {}
    for name, back in (("last_7_days", 0), ("previous_7_days", 7)):
        # timedelta on an aware local time keeps midnight across a clock change
        end, start = today - timedelta(days=back), today - timedelta(days=back + 7)
        week = dict(first_day_et=start.strftime("%Y-%m-%d"), last_day_et=(end - timedelta(days=1)).strftime("%Y-%m-%d"))
        for metric in ("views", "reach"):
            data = call_graph(f"{ig_user_id}/insights", {
                "metric": metric, "period": "day", "metric_type": "total_value",
                "since": int(start.timestamp()), "until": int(end.timestamp()) - 1}).get("data", [])
            # an empty answer means "not available", which is not the same as zero
            week[metric] = data[0].get("total_value", {}).get("value") if data else None
        out[name] = week
    out["updated_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return out


def with_weekly_views(ig_user_id, perf):
    """Add perf["account_week"]. Never raises: on failure the key holds only an error, never an old number."""
    try:
        perf["account_week"] = collect_weekly_views(ig_user_id)
        print(f"  account views, last 7 days: {perf['account_week']['last_7_days']['views']}")
    except Exception as error:
        perf["account_week"] = {"error": _scrub(str(error))[:300]}
        print(f"  weekly views not recorded: {_scrub(str(error))[:200]}", file=sys.stderr)
    return perf


def record_music_results(manifest, perf):
    """docs/daily/music-performance.json: which track each Reel carried and how it did. Never raises."""
    try:
        seconds = {p["id"]: reel_seconds(p) for p in manifest["posts"] if p["type"] == "reel" and p.get("published_id")}
        rows = trending_audio.update_history(manifest["posts"], perf, seconds, account=manifest["account"])
        print(f"  music results: {len(rows)} Reels, {sum(bool(r.get('attached')) for r in rows.values())} with library music")
    except Exception as error:
        print(f"  music results not recorded: {_scrub(str(error))[:200]}", file=sys.stderr)


def insights_if_stale(ig_user_id, manifest, max_age_hours=20):
    try:
        with open(PERF_JSON, encoding="utf-8") as handle:
            age = (datetime.now(timezone.utc) - utc(json.load(handle)["updated_utc"])).total_seconds() / 3600
    except Exception:
        age = 1e9
    if age >= max_age_hours:
        perf = with_weekly_views(ig_user_id, with_account(ig_user_id, collect_insights(ig_user_id)))
        write_performance(perf)
        record_music_results(manifest, perf)
        print("  performance recorded")


RECORD_KEYS = ("published_id", "published_at_utc", "attempts", "last_error", "note", "moved_log", "scheduled_utc", "music")


def export_records(path):
    """Write this run's publish records (by post id) so they can be re-applied onto a newer main."""
    m = load_manifest()
    records = {p["id"]: {k: p[k] for k in RECORD_KEYS if k in p} for p in m["posts"]}
    with open(path, "w") as handle:
        json.dump(dict(records=records, api_block=m.get("api_block")), handle)


def apply_records(path):
    """Merge exported records into the current posts.json. A published_id is never removed or replaced."""
    data = json.load(open(path))
    m = load_manifest()
    for p in m["posts"]:
        rec = data["records"].get(p["id"])
        if not rec:
            continue
        if p.get("published_id") and rec.get("published_id") and p["published_id"] != rec["published_id"]:
            p.setdefault("duplicate_published_ids", []).append(rec["published_id"])
            continue
        for k, v in rec.items():
            if k == "published_id" and p.get("published_id"):
                continue
            p[k] = v
    if data.get("api_block"):
        m["api_block"] = data["api_block"]
    save_manifest(m)


def main():
    now = datetime.now(timezone.utc)
    if "--export-records" in sys.argv:
        export_records(sys.argv[sys.argv.index("--export-records") + 1])
        return 0
    if "--apply-records" in sys.argv:
        apply_records(sys.argv[sys.argv.index("--apply-records") + 1])
        return 0
    manifest = load_manifest()

    if "{{" in manifest["media_base"] or "OWNER" in manifest["media_base"]:
        print("media_base still contains a placeholder. Nothing was called.", file=sys.stderr)
        return 1

    if "--selftest" in sys.argv:
        return selftest(resolve_ig_user_id(), manifest)
    if "--audio-test" in sys.argv:
        return audio_test(resolve_ig_user_id(), manifest)
    if "--reel-selftest" in sys.argv:
        i = sys.argv.index("--reel-selftest")
        return reel_selftest(resolve_ig_user_id(), manifest, sys.argv[i + 1], sys.argv[i + 2])
    if "--insights" in sys.argv:
        ig_user_id = resolve_ig_user_id()
        perf = with_weekly_views(ig_user_id, with_account(ig_user_id, collect_insights(ig_user_id)))
        write_performance(perf)
        record_music_results(manifest, perf)
        print("performance recorded")
        return 0

    if "--wait" in sys.argv:
        # GitHub drops many cron runs on quiet repos (21 Nov: the */10 window around 23:30 UTC never fired and the
        # 18:30 ET carousel went out 12 minutes late by hand). The hourly run is the one that does fire, so it waits
        # here for the next post due within the hour and publishes it on time.
        limit = float(sys.argv[sys.argv.index("--wait") + 1]) * 60
        upcoming = sorted(utc(p["scheduled_utc"]) for p in manifest["posts"]
                          if not p.get("published_id") and not p.get("held")
                          and 0 < (utc(p["scheduled_utc"]) - now).total_seconds() <= limit)
        if upcoming:
            pause = (upcoming[0] - now).total_seconds() + 5
            print(f"Next post due at {upcoming[0]:%H:%M} UTC; waiting {pause / 60:.1f} min")
            time.sleep(pause)
            now = datetime.now(timezone.utc)

    before = json.dumps(manifest, sort_keys=True)
    due = select_due(manifest, now)
    if json.dumps(manifest, sort_keys=True) != before:
        save_manifest(manifest)                      # moved slots are recorded even when nothing is due

    block = manifest.get("api_block")
    if due and block:
        last = utc(block.get("last_probe_utc") or block["since_utc"])
        if (now - last).total_seconds() < PROBE_HOURS * 3600:
            print(f"API BLOCKED since {block['since_utc']} ({block.get('error', '')[:120]}). {len(due)} post(s) "
                  f"waiting; next probe after {PROBE_HOURS} h. The owner must clear Meta's checkpoint.",
                  file=sys.stderr)
            return 1

    if not due:
        print("Nothing due.")                         # no network call has been made
        return 0

    try:
        ig_user_id = resolve_ig_user_id()
        quota = remaining_quota(ig_user_id)
    except Exception as error:
        if is_block_error(error):
            manifest["api_block"] = dict(since_utc=(block or {}).get("since_utc") or now.isoformat(timespec="seconds"),
                                         last_probe_utc=now.isoformat(timespec="seconds"), error=str(error)[:300])
            save_manifest(manifest)
            print(f"API BLOCKED: {error}. Recorded; no more calls for {PROBE_HOURS} h.", file=sys.stderr)
            return 1
        raise
    if block:
        manifest.pop("api_block", None)
        save_manifest(manifest)
        print(f"API access is back (blocked since {block['since_utc']}).")

    print(f"{len(due)} post(s) due, {quota} remaining in the 24h window")
    if quota <= len(due) + 2:                          # keep a margin under the live cap
        due = due[:max(quota - 2, 0)]
        print(f"Quota close to the cap; publishing {len(due)}.")

    failures = 0
    for post in due:
        print(f"Publishing {post['id']} ({post['type']}, scheduled {post['scheduled_utc']})")
        try:
            live = already_on_instagram(ig_user_id, post, manifest)
            if live:
                post["published_id"] = live
                post["published_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
                post["note"] = "found already live on Instagram; not published again"
                post["last_error"] = None
                save_manifest(manifest)
                print(f"  already live as {live}; recorded, NOT published again")
                continue
            post["published_id"] = PUBLISHERS[post["type"]](ig_user_id, post, manifest)
            post["published_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            post["last_error"] = None
            save_manifest(manifest)                    # written immediately; the workflow commits it
            print(f"  published as {post['published_id']}")
        except Exception as error:
            failures += 1
            post["last_error"] = _scrub(str(error))[:300]
            post["attempts"] = post.get("attempts", 0) + 1
            save_manifest(manifest)
            print(f"  FAILED: {post['last_error']}", file=sys.stderr)
            if is_block_error(error):
                if "access blocked" in str(error).lower():
                    manifest["api_block"] = dict(since_utc=now.isoformat(timespec="seconds"),
                                                 last_probe_utc=now.isoformat(timespec="seconds"),
                                                 error=str(error)[:300])
                    save_manifest(manifest)
                print("STOPPING: the error looks like a block or a rate limit.", file=sys.stderr)
                break

    try:
        # only in a quiet window: no unpublished post due within the next 3 hours (keeps API calls away from publishes)
        # held posts never publish: they must not block the refresh (27 Dec: three held v3 Reels kept it stale 2 days)
        soon = [p for p in manifest["posts"] if not p.get("published_id") and not p.get("held")
                and (utc(p["scheduled_utc"]) - datetime.now(timezone.utc)).total_seconds() < 3 * 3600]
        if not soon:
            insights_if_stale(ig_user_id, manifest)
    except Exception as error:
        print(f"  insights not refreshed: {_scrub(str(error))[:200]}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
