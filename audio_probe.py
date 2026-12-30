"""Read-only probe 2: does Meta's search understand mood phrases, how long is the preview, is ffmpeg there, paging."""
import json, shutil, urllib.request, urllib.parse, os
import publish as P
print("ffmpeg", shutil.which("ffmpeg"))
uid = P.resolve_ig_user_id(); P.GRAPH_ROOT = "https://graph.facebook.com/v22.0"
r = P.call_graph("ig_audio", {"audio_type": "music", "user_id": uid})
print("paging keys", {k: (sorted(v) if isinstance(v, dict) else "url") for k, v in r["paging"].items()})
seen = [x["audio_id"] for x in r["audio"]]
cur = (r["paging"].get("cursors") or {}).get("after")
if cur:
    for extra in ({"after": cur}, {"limit": 50}):
        q = P.call_graph("ig_audio", dict({"audio_type": "music", "user_id": uid}, **extra))
        print(list(extra), len(q["audio"]), "new:", sum(x["audio_id"] not in seen for x in q["audio"]), [x["title"] for x in q["audio"]][:50])
x = r["audio"][0]
u = x["download_url"]; print("host", urllib.parse.urlparse(u).netloc.split(".")[-2:])
with urllib.request.urlopen(u, timeout=30) as h: d = h.read()
print("bytes", len(d), h.headers.get("content-type"), x["duration_in_ms"], d[:12])
open("/tmp/a.bin", "wb").write(d); os.system("ffprobe -hide_banner /tmp/a.bin 2>&1 | grep -i 'duration\\|audio'")
for q in ("ambient cinematic", "atmospheric space", "electronic technology", "mystery suspense", "playful quirky", "curious", "futuristic electronic instrumental", "minimal piano", "asdkjhqwe", "Taylor Swift", "Blinding Lights"):
    try:
        z = P.call_graph("ig_audio", {"audio_type": "music", "user_id": uid, "search_query": q}).get("audio", [])
        print(q, "->", len(z), [f"{a['title']} / {a.get('display_artist')} {a['duration_in_ms']//1000}s" for a in z[:8]])
    except Exception as e: print(q, P._scrub(str(e))[:300])
print("cdn", x.get("is_ads_eligible"), P.call_graph(x["audio_id"], {"user_id": uid}).keys())
