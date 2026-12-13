"""Re-render queued Reels when RENDER_VERSION changes (v3 standard, owner approved 13 Dec 2026).

Every unpublished Reel in posts.json whose render_version differs from build/brand.json "render_version", whose
script build/posts/<id>.py uses reel3, and that is due more than 90 minutes from now, is rendered again under the
same id, slot and grid position. Its media branch is replaced only if the new render passes QC.

    python3 rerender.py            # do it
    python3 rerender.py --dry-run  # list what would be re-rendered
"""
import argparse
import json
import pathlib
import subprocess
import sys
from datetime import datetime, timedelta, timezone

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from schedule import push_reel_branch  # noqa: E402

CURRENT = json.loads((HERE / "brand.json").read_text())["render_version"]


def stale(manifest):
    soon = datetime.now(timezone.utc) + timedelta(minutes=90)
    for p in manifest["posts"]:
        if p["type"] != "reel" or p.get("published_id") or p.get("render_version") == CURRENT:
            continue
        script = HERE / "posts" / f"{p['id']}.py"
        when = datetime.strptime(p["scheduled_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        if when <= soon:
            print(f"skip {p['id']}: due {p['scheduled_utc']}, too close to re-render safely")
        elif not script.exists() or "reel3" not in script.read_text():
            print(f"skip {p['id']}: no v3 script (rebuild it by hand with reel3)")
        else:
            yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    path = ROOT / "posts.json"
    todo = list(stale(json.loads(path.read_text())))
    for p in todo:
        print(f"{'would re-render' if a.dry_run else 're-rendering'} {p['id']} ({p.get('render_version', 'none')} -> {CURRENT})")
        if a.dry_run:
            continue
        r = subprocess.run([sys.executable, str(HERE / "posts" / f"{p['id']}.py")], cwd=HERE)
        if r.returncode:
            print(f"FAILED {p['id']}: kept the queued version")
            continue
        rep = json.loads((HERE / "out" / p["id"] / "qc.json").read_text())
        push_reel_branch(p["id"])
        manifest = json.loads(path.read_text())          # re-read: never write over another change
        for q in manifest["posts"]:
            if q["id"] == p["id"] and not q.get("published_id"):
                q["render_version"] = rep["render_version"]
        path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(todo)} stale Reel(s); render_version {CURRENT}")


if __name__ == "__main__":
    main()
