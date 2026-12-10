"""Reel 2026-12-13-r2, series Meme: "POV: you read the argument 3 times and still don't know what they're asking".
Voiced af_heart (speed 0.9), score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Sunday 21:00 Reel = meme. Original "POV:" format drawn by us (a paragraph
of grey bars, a read counter, simple shape faces, question-type tags). No meme images, no real people, no characters,
no logos. Nobody is mocked for a score.
Takeaway (advice, no statistic): on Critical Reasoning, read the question line first (weaken, assumption, must be
true), then read the argument looking for that one thing. Critical Reasoning sits in Verbal (docs/exam-facts.md).
Quality-log next steps applied: hook fully on screen at frame 0 (no entry animation); short lines.\nFirst cut ran 20.1 s; added the "each line, a different job" beat.
Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-13-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, follow_card

ID = "2026-12-13-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"

CSS = ('<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}'
       '@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}'
       '@keyframes scan{0%{transform:translateY(0)}100%{transform:translateY(300px)}}</style>')


def face(mood, size=260, delay=0.0):
    col = {"dizzy": GOLD, "calm": MINT}[mood]
    if mood == "dizzy":
        eyes = ('<g style="transform-origin:70px 85px;animation:spin 1.2s linear infinite"><path d="M70 85 m-14 0 a14 14 0 1 1 28 0 a10 10 0 1 1 -20 0" stroke="#111" stroke-width="7" fill="none"/></g>'
                '<g style="transform-origin:130px 85px;animation:spin 1.2s linear infinite"><path d="M130 85 m-14 0 a14 14 0 1 1 28 0 a10 10 0 1 1 -20 0" stroke="#111" stroke-width="7" fill="none"/></g>')
        mouth = '<path d="M70 140 h60" stroke="#111" stroke-width="10" stroke-linecap="round"/>'
    else:
        eyes = '<circle cx="70" cy="85" r="10" fill="#111"/><circle cx="130" cy="85" r="10" fill="#111"/>'
        mouth = '<path d="M60 125 q40 40 80 0" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round"/>'
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" style="animation:bob 2s {delay:.2f}s ease-in-out infinite both">'
            f'<circle cx="100" cy="100" r="90" fill="{col}"/>{eyes}{mouth}</svg>')


def paragraph(width=520, scan=False):
    bars = "".join(f'<div style="height:22px;border-radius:11px;background:#3a3a3a;margin-top:18px;width:{w}%"></div>'
                   for w in (100, 92, 97, 85, 95, 70, 88, 60))
    line = (f'<div style="position:absolute;left:-10px;right:-10px;top:10px;height:8px;background:{GOLD};border-radius:4px;'
            'animation:scan 1.2s linear infinite"></div>') if scan else ""
    return f'<div style="position:relative;width:{width}px">{bars}{line}</div>'


def card(text, col, delay=0.0, size=72):
    return (f'<div class=a style="border:5px solid {col};border-radius:30px;padding:24px 32px;margin-top:28px;'
            f'font:800 {size}px/1.2 Montserrat;animation:pop .4s {delay:.2f}s both">{text}</div>')


def tag(text, col, delay):
    return (f'<div class=a style="padding:14px 28px;border-radius:24px;background:{col};color:#06142B;'
            f'font:800 52px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = (CSS + '<span class=chip style="font-size:40px;display:inline-block;width:fit-content">Meme · GMAT Verbal</span>'
        '<div style="font:800 70px/1.25 Montserrat;margin-top:30px">POV: you read the<br>argument <span style="color:'
        + GOLD + '">3 times</span>.</div>'
        '<div style="display:flex;gap:40px;align-items:center;margin-top:50px">' + paragraph(460, scan=True)
        + '<div style="text-align:center">' + face("dizzy", 260)
        + f'<div style="font:800 60px Montserrat;color:{GOLD};margin-top:10px">Read #3</div></div></div>'
        '<div class=mid style="margin-top:40px">Still no idea what they want.</div>')

STEM = (CSS + '<div class="mid mint a" style="animation:in .4s both">The fix: read this line first</div>'
        + card('"Which of the following<br><span class=mint>most weakens</span> the<br>argument?"', MINT, 0.5, 60)
        + '<div style="display:flex;flex-wrap:wrap;gap:16px;margin-top:40px">'
        + tag("Weaken", MINT, 1.6) + tag("Assumption", GOLD, 2.0) + tag("Must be true", BLUE, 2.4) + '</div>')

HUNT = (CSS + '<div class="mid mint a" style="animation:in .4s both">Then read the argument once</div>'
        '<div style="display:flex;gap:40px;align-items:center;margin-top:40px">' + paragraph(460, scan=True)
        + face("calm", 240, 0.4) + '</div>'
        + card('Hunt for <span class=mint>one thing</span>:<br>the gap you were<br>asked about.', "#fff", 1.4, 64))

JOBS = (CSS + '<div class="mid mint a" style="animation:in .4s both">Each line, a different job</div>'
        + card('<span class=mint>Weaken</span>: break the link', MINT, 0.6, 60)
        + card('<span style="color:' + GOLD + '">Assumption</span>: find the missing piece', GOLD, 2.0, 60)
        + card('<span style="color:' + BLUE + '">Must be true</span>: stay inside the facts', BLUE, 3.4, 60))

WHY = (CSS + '<div class="mid mint a" style="animation:in .4s both">Why it works</div>'
       + card('You know the job<br><span class=mint>before</span> you read.', MINT, 0.5, 72)
       + card('One read,<br>not three.', GOLD, 1.6, 72))

beats = [
    Beat("You read the argument three times. You still do not know what they are asking.", HOOK,
         sfx=[("pop", 0.0), ("thump", 1.4)], min_len=3.4),
    Beat("The fix. Read the question line first. Weaken, assumption, or must be true.", STEM,
         sfx=[("pop", 0.5), ("pop", 1.6), ("pop", 2.0), ("pop", 2.4)], min_len=4.0),
    Beat("Each one is a different job. Weaken breaks the link. Assumption finds the missing piece. Must be true stays inside the facts.",
         JOBS, sfx=[("pop", 0.6), ("pop", 2.0), ("pop", 3.4)], min_len=5.0),
    Beat("Then read the argument once, hunting for that one thing.", HUNT,
         sfx=[("pop", 0.4), ("ding", 1.4)], min_len=3.4),
    Beat("You know the job before you read. One read, not three.", WHY,
         sfx=[("pop", 0.5), ("ding", 1.6)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Meme", "POV: you read<br>it 3 times", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=337)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
