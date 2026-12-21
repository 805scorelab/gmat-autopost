"""One runner for every studio production or motion test: narrate (word-checked), render with per-frame text
collision checks and numeric display checks, mix, measure loudness, check effect sync, find still intervals,
and write qc.json plus contact and phone-size sheets."""
import json
import pathlib
import sys

from . import integrity
from . import av, typo
from .gfx import FPS

BUILD = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BUILD))


def produce(ID, beats, times, frame, events, dips=lambda T: (), lead=0.0, gap=0.25, tail=0.6, stills=lambda T, end: [],
            display=None, end_at=None, music=True, seed=7101, tests=None, tests_only=False, allow=()):
    """frame(t, T, tl, end) -> RGB array. times(tl) -> dict of named times. display(t, T) -> [(what, shown, expected)]"""
    import reel3 as R
    out = BUILD / "out" / ID
    out.mkdir(parents=True, exist_ok=True)
    R.BEAT_GAP = gap
    tl, parts = R.narrate(beats, out, lead_in=lead, cta=None)
    T = times(tl)
    end = end_at(T, tl) if end_at else tl[-1]["end"] + tail
    T["end"] = end
    if tests:                                          # opening and signature motion tests before the full render
        av.test_render(frame, T, tl, end, tests(T), out / f"{ID}-motion-test.mp4")
        if tests_only:
            return out / f"{ID}-motion-test.mp4", None, tl, T
    silent = out / "video.mp4"
    enc = av.Encoder(silent)
    collisions, mismatches, texts = [], [], []
    for i in range(int(round(end * FPS))):
        t = i / FPS
        typo.REG.clear()
        typo.TEXT.clear()
        img = frame(t, T, tl, end)
        texts.append((t, list(typo.TEXT)))
        collisions += [(round(t, 2), a, b) for a, b in typo.collisions()]
        if display:
            mismatches += [(round(t, 2), w, s, e) for w, s, e in display(t, T) if s != e]
        enc.write(img)
    enc.close()
    ev = events(T)
    mp4, rep = av.finish(out, ID, silent, parts, tl, ev, end, seed=seed, dips=dips(T), music=music)
    rep.update(duration_s=round(end, 2), words=[dict(say=b["say"], heard=b["heard"], take=b["take"]) for b in tl],
               text_collision_frames=len({c[0] for c in collisions}), text_collisions=collisions[:20],
               numeric_mismatches=mismatches[:20], times={k: round(v, 3) for k, v in T.items() if isinstance(v, (int, float))},
               static_intervals=av.static_intervals(mp4), sync=av.onsets(mp4, ev),
               numeric_integrity=integrity.audit(texts, FPS, allow=allow)[:30])
    (out / "qc.json").write_text(json.dumps(rep, indent=1, default=float))
    ts = stills(T, end)
    if ts:
        av.sheet([av.grab(mp4, t) for t in ts], out / "sheet.jpg", [f"{t:.2f} s" for t in ts], cols=6, wd=300)
        av.phone_sheet(mp4, ts[:10], out / "phone.jpg")
    return mp4, rep, tl, T


def word_t(tl, i, prefix, nth=0):
    """time of the nth displayed word of beat i starting with prefix (case-insensitive, punctuation ignored)"""
    hits = [t for w, t in tl[i]["words"] if w.replace("*", "").lower().strip(".,?!:;").startswith(prefix.lower())]
    return hits[nth]
