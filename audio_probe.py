"""Read-only probe of Meta's Audio API with the publisher's own token. Publishes nothing. Prints titles and ids only."""
import json
import publish as P

uid = P.resolve_ig_user_id()
for v in ("v21.0", "v22.0", "v24.0"):
    P.GRAPH_ROOT = f"https://graph.facebook.com/{v}"
    for params in ({"audio_type": "music"}, {"audio_type": "original_sound"},
                   {"audio_type": "music", "search_query": "cinematic"},
                   {"audio_type": "music", "search_query": "Billie Eilish"}):
        try:
            r = P.call_graph("ig_audio", dict(params, user_id=uid))
            rows = r.get("audio") or r.get("data") or []
            print(f"{v} {params}: top-level {sorted(r)} n={len(rows)} fields={sorted({k for x in rows for k in x})}")
            for x in rows[:40 if v == "v22.0" else 3]:
                print("   ", json.dumps({k: w for k, w in x.items() if "ur" not in k.split("_")[-1][:2]
                                         and "link" not in k}, ensure_ascii=False))
        except Exception as e:
            print(f"{v} {params}: {P._scrub(str(e))[:600]}")
P.GRAPH_ROOT = "https://graph.facebook.com/v22.0"
try:
    d = P.call_graph("debug_token", {"input_token": P._token()}).get("data", {})
    print("token:", {k: d.get(k) for k in ("type", "is_valid", "expires_at", "data_access_expires_at", "scopes")})
except Exception as e:
    print("debug_token:", P._scrub(str(e))[:300])
