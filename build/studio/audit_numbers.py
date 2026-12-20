"""Audit every completed studio production for numerical-integrity defects (V8.6 directive, section 3).
Re-renders each film's frames at 15 fps from its source (no encoding), using the narration already synthesised for
that film (no new synthesis), and runs kit.integrity.audit on every string drawn. Usage: python3 audit_numbers.py [ids]"""
import importlib
import json
import pathlib
import re
import sys
import time

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import integrity, typo  # noqa: E402
import reel3 as R  # noqa: E402

BUILD = pathlib.Path(__file__).resolve().parents[1]
FILMS = ["percent_v7", "rope_v77", "rope_v81", "birthday_v77", "birthday_v81", "averages_v77", "averages_v81",
         "pizza_v84", "monty_v84", "averages_alt_v84", "potato_v84",
         "pizza_v85", "monty_v85", "potato_v85", "averages_alt_v85"]


def arg(src, name, default):
    m = re.search(rf"\b{name}=([0-9.]+)", src)
    return float(m.group(1)) if m else default


def timeline(mod, out, lead, gap):
    tl, t = [], lead
    for i, b in enumerate(mod.beats):
        path = out / f"v3line{i:02d}.wav"
        sr, x = wavfile.read(path)
        dur = len(x) / sr
        heard, asr = R.asr_words(str(path))
        show = b.show or R.digits_for_screen(b.say)
        sw = show.split()
        rel, exact = R.align(sw, asr)
        tl.append(dict(i=i, start=t, dur=dur, end=t + dur, think=b.think, words=[(w, t + r) for w, r in zip(sw, rel)],
                       aligned=exact, heard=heard, say=b.say, show=show, take=None))
        t = t + dur + b.think + (gap if i < len(mod.beats) - 1 else 0)
    return tl


def run_percent(fps=15):
    """07B uses the older PIL engine: its own text calls (percent_v4.ttext) and a saved timeline"""
    argv = sys.argv
    sys.argv = ["x", "full", "B"]
    try:
        import percent_v4 as P4
        import percent_v7 as P7
        from percent_sample import Captions
        from percent_v2 import meaning_phrases
    finally:
        sys.argv = argv
    orig = P4.ttext

    def ttext(d, xy, s, *a, **k):
        if k.get("alpha", 255) > 20:
            typo.TEXT.append((k.get("tag") or s, s))
        return orig(d, xy, s, *a, **k)
    P4.ttext = ttext
    out = BUILD / "out" / P7.ID
    tl = json.loads((out / "timeline.json").read_text())
    for b in tl:
        b["words"] = [tuple(w) for w in b["words"]]
    T = P7.times(tl)
    end = tl[-1]["end"] + P7.PACE["tail"]
    caps = Captions(tl, end)
    caps.phrases = meaning_phrases(tl)
    frames = []
    for i in range(int(end * fps)):
        typo.TEXT.clear()
        P7.frame(i / fps, tl, caps, T)
        frames.append((i / fps, list(typo.TEXT)))
    P4.ttext = orig
    return integrity.audit(frames, fps)


def run(name, fps=15):
    if name == "percent_v7":
        return run_percent(fps)
    src = (pathlib.Path(__file__).parent / f"{name}.py").read_text()
    mod = importlib.import_module(name)
    out = BUILD / "out" / mod.ID
    lead, gap, tail = arg(src, "lead", 0.0), arg(src, "gap", .25), arg(src, "tail", .6)
    tl = timeline(mod, out, lead, gap)
    T = mod.times(tl)
    end = tl[-1]["end"] + tail
    T["end"] = end
    frames = []
    for i in range(int(end * fps)):
        t = i / fps
        typo.TEXT.clear()
        typo.REG.clear()
        mod.frame(t, T, tl, end)
        frames.append((t, list(typo.TEXT)))
    return integrity.audit(frames, fps)


if __name__ == "__main__":
    names = sys.argv[1:] or FILMS
    res = {}
    for n in names:
        t0 = time.time()
        try:
            f = run(n)
            res[n] = f
            print(n, f"{time.time() - t0:.0f}s", len(f), *integrity.summary(f)[:8], sep="\n  ")
        except Exception as e:  # noqa: BLE001
            res[n] = f"not audited: {type(e).__name__}: {e}"
            print(n, res[n])
    p = BUILD / "out" / "numeric-audit.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    old.update(res)
    p.write_text(json.dumps(old, indent=1, default=float))
