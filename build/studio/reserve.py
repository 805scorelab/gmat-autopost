"""Reserve and schedule for 805 Score Lab films (constitution V1.0 sections 35, 37, 39).

    python3 build/studio/reserve.py status      # reconcile catalog with posts.json; reserve size; free video slots
    python3 build/studio/reserve.py fill        # queue approved films into the free video slots of the next 3 days

Video slots (US Eastern, converted per date by schedule.py): 12:30, 18:00, 21:00, the channel's three established
Reel windows (the publisher's cron already covers them in EST and EDT). One film per slot, at most 3 a day; a slot is
filled only from films whose approval passed build/studio/gate.py. If the reserve is empty the slot stays empty:
nothing below the benchmark ever fills it. Films are spread so the same pillar does not run twice in one day when
another approved pillar is available.
"""
import json
import pathlib
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[2]
CAT = ROOT / "docs" / "studio" / "catalog.json"
EASTERN = ZoneInfo("America/New_York")
SLOTS = ["12:30", "18:00", "21:00"]
LEAD_H = 1.0                                         # never queue into a slot less than an hour away


def load():
    return json.loads(CAT.read_text()), json.loads((ROOT / "posts.json").read_text())


def reconcile(cat, man):
    by_id = {p["id"]: p for p in man["posts"]}
    for e in cat["entries"]:
        p = by_id.get(e.get("post_id") or "")
        if not p:
            continue
        e["scheduled_utc"] = p["scheduled_utc"]
        if p.get("published_id"):
            e.update(status="publication confirmed", published_id=p["published_id"],
                     published_at_utc=p.get("published_at_utc"))
        elif p.get("attempts", 0) >= 3:
            e["status"] = "publication failed"
        elif e.get("status") not in ("publication submitted",):
            e["status"] = "scheduled"
    return cat


def free_slots(man, now, days=3):
    taken = {p["scheduled_utc"] for p in man["posts"] if p["type"] == "reel" and not p.get("held")}
    out = []
    d0 = now.astimezone(EASTERN).date()
    for k in range(days + 1):
        for s in SLOTS:
            h, m = map(int, s.split(":"))
            local = datetime(d0.year, d0.month, d0.day, h, m, tzinfo=EASTERN) + timedelta(days=k)
            u = local.astimezone(timezone.utc)
            if u < now + timedelta(hours=LEAD_H):
                continue
            if u.strftime("%Y-%m-%dT%H:%M:%SZ") not in taken:
                out.append(local)
    return out


def approved(cat):
    out = []
    for e in cat["entries"]:
        if e.get("status") not in ("quality approved", "technically verified", "ready for publication") or not e.get("post_id"):
            continue
        ap = ROOT / "docs" / "studio" / "approvals" / f"{e['post_id']}.json"
        if ap.exists() and json.loads(ap.read_text()).get("gate") == "pass":
            out.append(e)
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    now = datetime.now(timezone.utc)
    cat, man = load()
    reconcile(cat, man)
    res, free = approved(cat), free_slots(man, now)
    if cmd == "fill":
        day_pillars = {}
        for p in man["posts"]:
            if p["type"] == "reel" and not p.get("held") and p.get("studio"):
                d = datetime.fromisoformat(p["scheduled_utc"].replace("Z", "+00:00")).astimezone(EASTERN).date()
                e = next((x for x in cat["entries"] if x.get("post_id") == p["id"]), {})
                day_pillars.setdefault(d, set()).add(e.get("pillar"))
        for local in free:
            if not res:
                break
            used = day_pillars.setdefault(local.date(), set())
            pick = next((e for e in res if e.get("pillar") not in used), res[0])
            res.remove(pick)
            subprocess.run([sys.executable, str(ROOT / "build" / "schedule.py"), pick["post_id"], "reel",
                            local.strftime("%Y-%m-%d %H:%M"), "--studio", pick["production"],
                            "--series", "805 Score Lab"], check=True, cwd=ROOT / "build")
            pick["status"] = "scheduled"
            used.add(pick.get("pillar"))
        cat, man = load()[0], load()[1]
        reconcile(cat, man)
        res, free = approved(cat), free_slots(man, now)
    CAT.write_text(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    queued = [e for e in cat["entries"] if e.get("status") == "scheduled"]
    print(f"approved reserve (not queued): {len(res)}  target 6-9")
    print(f"queued films: {len(queued)} " + ", ".join(f"{e['post_id']}@{e['scheduled_utc']}" for e in queued))
    print(f"free video slots next 3 days: {len(free)}" + (f" (first {free[0]:%a %d %b %H:%M} ET)" if free else ""))


if __name__ == "__main__":
    main()
