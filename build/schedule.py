"""Queue a built post into posts.json. Times are given in US Eastern and converted to UTC per date (DST-safe).

    cd build
    python3 schedule.py 2026-11-23-c1 carousel "2026-11-23 08:00" --series "Problem of the Day" --ground mint --pos 6
        since 1 Jan 2027 a carousel also needs --promo <kind>:<product>, as `products.py plan <date>` prints it
    python3 schedule.py 2026-11-23-r1 reel "2026-11-23 12:30" --series Shortcut --ground forest --pos 7
    python3 schedule.py 2026-11-23-s1 story "2026-11-23 07:30" --answer D

carousel: copies build/out/<id>/*.jpg to media/<id>/.  story: copies build/out/<id>/<id>.jpg.
reel: pushes build/out/<id>/<id>.mp4 and <id>-cover.jpg to the temporary branch media/<id> (never to main).
The caption must be build/captions/<id>.clean.txt with a PASS lint (stories have none). An entry with the same id is
replaced only if it has not been published. The manifest stays sorted.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import products

ROOT = pathlib.Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
EASTERN = ZoneInfo("America/New_York")


def git(*args, **kw):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True, **kw).stdout.strip()


def push_reel_branch(post_id):
    out = BUILD / "out" / post_id
    blobs = []
    names = [f"{post_id}.mp4", f"{post_id}-cover.jpg"]
    if (out / f"{post_id}-clean.mp4").exists():          # without our score: used when Instagram library music is attached
        names.append(f"{post_id}-clean.mp4")
    for name in sorted(names):                            # git mktree wants its entries in order
        blobs.append((git("hash-object", "-w", str(out / name)), name))
    tree = git("mktree", input="".join(f"100644 blob {b}\t{n}\n" for b, n in blobs))
    commit = git("-c", "user.name=805scorelab", "-c", "user.email=805scorelab@users.noreply.github.com",
                 "commit-tree", tree, "-m", f"Reel media {post_id} (temporary branch, deleted once posted)")
    git("push", "-q", "-f", "origin", f"{commit}:refs/heads/media/{post_id}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("type", choices=["carousel", "reel", "story"])
    ap.add_argument("eastern", help='"YYYY-MM-DD HH:MM" US Eastern')
    ap.add_argument("--series", default="")
    ap.add_argument("--ground", default=None)
    ap.add_argument("--pos", type=int, default=None, help="grid position (feed posts)")
    ap.add_argument("--answer", default=None, help="the correct letter (stories: shown in the next story)")
    ap.add_argument("--experiment", action="store_true", help="the day's experiment Reel (18:00, r3): no grid position; see docs/daily/experiments.md")
    ap.add_argument("--trial", action="store_true", help="trial Reel (non-followers first, auto-graduates on performance); takes no grid position")
    ap.add_argument("--silent", action="store_true", help="reel without narration (retired 21 Nov; voiced is standard)")
    ap.add_argument("--promo", default=None, help="carousels: product:<id> or university:<id> (build/products.py plan <date>)")
    ap.add_argument("--studio", default=None, help="studio production id: a Reel that passed build/studio/gate.py "
                    "(constitution 22 Dec 2026: the only kind of video that may be queued)")
    a = ap.parse_args()

    local = datetime.strptime(a.eastern, "%Y-%m-%d %H:%M").replace(tzinfo=EASTERN)
    when = local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = dict(id=a.id, type=a.type, series=a.series, scheduled_utc=when)
    if a.answer:
        entry["answer"] = a.answer
    out = BUILD / "out" / a.id
    if a.type == "carousel":
        files = sorted(out.glob(f"{a.id}-*.jpg"))
        assert files, f"no slides in {out}"
        assert len(files) <= 10, f"{len(files)} slides (Instagram's API takes 10)"
        kind, _, product = (a.promo or ":").partition(":")
        bad = products.problems_with(local.date(), kind, product, (BUILD / "captions" / f"{a.id}.clean.txt").read_text())
        if products.plan(local.date()):
            bad += products.check()                  # prices and facts against the website, every time
        assert not bad, "; ".join(bad)
        if a.promo:
            entry["promo"] = a.promo
        dest = ROOT / "media" / a.id
        dest.mkdir(parents=True, exist_ok=True)
        for f in files:
            shutil.copy(f, dest / f.name)
        entry["media"] = [f"{a.id}/{f.name}" for f in files]
    elif a.type == "story":
        dest = ROOT / "media" / a.id
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy(out / f"{a.id}.jpg", dest / f"{a.id}.jpg")
        entry["media"] = [f"{a.id}/{a.id}.jpg"]
    else:
        # constitution V1.0 (owner, 22 Dec 2026): no video below The Penny That Doubles V10.3. Only a Reel with a passed
        # benchmark-gate approval is queued; the v3 quiz engine is retired for publication.
        assert a.studio, f"{a.id}: Reels are queued only as studio productions that passed build/studio/gate.py (--studio)"
        appr = ROOT / "docs" / "studio" / "approvals" / f"{a.id}.json"
        assert appr.exists(), f"{a.id}: no benchmark approval"
        rep = json.loads(appr.read_text())
        assert rep["gate"] == "pass" and rep["production"] == a.studio and rep["video"] == f"{a.id}.mp4", f"{a.id}: approval mismatch"
        assert (out / f"{a.id}.mp4").exists() and (out / f"{a.id}-cover.jpg").exists(), f"{a.id}: gate output missing"
        sys.path.insert(0, str(BUILD / "studio"))
        from film_cover import is_standard
        assert is_standard(out / f"{a.id}-cover.jpg"), (f"{a.id}: the cover was not made by build/studio/film_cover.py "
                                                        "(clean cover standard, owner 31 Dec 2026)")
        a.ground = a.ground or json.loads((out / f"{a.id}-cover.jpg.json").read_text())["ground"]
        entry.update(studio=a.studio, approval=f"docs/studio/approvals/{a.id}.json")
        push_reel_branch(a.id)
        entry.update(media_branch=f"media/{a.id}", video=f"{a.id}.mp4", cover=f"{a.id}-cover.jpg",
                     audio="silent" if a.silent else "voiced")
        if (out / f"{a.id}-clean.mp4").exists():
            entry["video_clean"] = f"{a.id}-clean.mp4"
    if a.type != "story":
        cap = BUILD / "captions" / f"{a.id}.clean.txt"
        lint = BUILD / "captions" / f"{a.id}.lint.txt"
        assert cap.exists() and lint.exists() and lint.read_text().startswith("PASS"), f"caption for {a.id} not PASS"
        entry["caption_file"] = f"build/captions/{a.id}.clean.txt"
        entry.update(ground=a.ground, grid_position=None if (a.trial or a.experiment) else a.pos)
        if a.experiment:
            entry["experiment"] = True
        if a.trial:
            assert a.type == "reel", "--trial is for Reels only"
            entry["trial"] = "SS_PERFORMANCE"
    entry.update(ai_generated=(a.type == "reel" and not a.silent), published_id=None, attempts=0, last_error=None)

    manifest = json.loads((ROOT / "posts.json").read_text())
    for p in manifest["posts"]:
        if p["id"] == a.id and p.get("published_id"):
            raise SystemExit(f"{a.id} is already published ({p['published_id']}); refusing to replace it")
    manifest["posts"] = [p for p in manifest["posts"] if p["id"] != a.id] + [entry]
    manifest["posts"].sort(key=lambda p: p["scheduled_utc"])
    (ROOT / "posts.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"queued {a.id} {a.type} at {local:%a %d %b %H:%M} ET = {when}")


if __name__ == "__main__":
    main()
