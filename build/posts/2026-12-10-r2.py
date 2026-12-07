"""Reel 2026-12-10-r2, series Grad School: guess the share of UCLA Anderson's Full-Time MBA Class of 2028 listed as
"Students Switching Careers". Voiced af_heart (speed 0.9), score v1, v2 style.
Weekly plan: Thursday 21:00 Reel = grad school. Weekly review 7 Dec (from 10 Dec): grad school Reels 25 to 32 s, the
guess on screen at frame 0 as lettered answer tiles with the question, no intro line; then the 10 s timer, the reveal
with the source, at most one extra fact, the follow card.

Facts read on 7 Dec 2026 from the primary source,
https://www.anderson.ucla.edu/degrees/full-time-mba/admissions/class-profile , heading "Class of 2028" (page last
modified 17 Sep 2026): "90% Students Switching Careers", "287 Class Size". We repeat the label as the school writes it
and do not interpret it. No ranking, no admissions promise, no logo. Guess options 30%, 50% and 70% are labelled as
guesses. Spoken lines avoid the school name (on screen "UCLA Anderson").
Built by the 3-day buffer run 7 Dec.
Usage: python3 posts/2026-12-10-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, cover, follow_card, think_scene

ID = "2026-12-10-r2"
GOLD = "#ffd166"
GUESS = [("A", "30%"), ("B", "50%"), ("C", "70%"), ("D", "90%")]
SWITCH, SIZE = 90, 287
assert GUESS[3][1] == f"{SWITCH}%"

CSS = '<style>@keyframes ring{from{stroke-dasharray:0 1257}}</style>'


def ring(pct, delay=0.4, size=440):
    arc = 1257 * pct / 100
    return (CSS + f'<svg width="{size}" height="{size}" viewBox="0 0 440 440">'
            '<circle cx="220" cy="220" r="200" stroke="#262626" stroke-width="40" fill="none"/>'
            f'<circle class=a cx="220" cy="220" r="200" stroke="{MINT}" stroke-width="40" fill="none" '
            f'stroke-dasharray="{arc:.0f} 1257" stroke-linecap="round" transform="rotate(-90 220 220)" '
            f'style="animation:ring 1.2s {delay:.2f}s cubic-bezier(.2,.8,.2,1) both"/>'
            f'<text x="220" y="250" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="120" '
            f'fill="#BFFBD1">{pct}%</text></svg>')


def tiles(font=96, anim=False):
    return ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:50px">'
            + "".join(f'<div class=a style="display:flex;align-items:center;gap:22px;background:#1b1b1b;border:4px solid #333;'
                      f'border-radius:28px;padding:22px 30px;{"animation:pop .3s " + str(0.15 * i) + "s both" if anim else ""}">'
                      f'<div style="font:800 64px Montserrat;color:{MINT}">{k}</div>'
                      f'<div style="font:800 {font}px Montserrat">{v}</div></div>' for i, (k, v) in enumerate(GUESS))
            + '</div>')


SRC = ('<div style="font:600 34px Inter;color:#999;margin-bottom:24px">'
       'Source: UCLA Anderson, Full-Time MBA Class of 2028 profile</div>')

HOOK = ('<span class=chip style="font-size:40px;width:fit-content">Grad school · guess first</span>'
        '<div class=big style="font-size:84px;margin-top:30px">UCLA Anderson MBA.<br>What share is<br>'
        '<span class=mint>switching careers</span>?</div>' + tiles())

QUESTION = ('<div style="font:700 56px/1.3 Inter">UCLA Anderson, Full-Time MBA Class of 2028.<br><b>What share is '
            'listed as switching careers?</b></div>' + tiles(80))

beats = [
    Beat("What share of this business school class is switching careers? Guess.", HOOK, sfx=[("pop", 0.0)]),
    Beat("You have ten seconds.", think_scene(QUESTION, 10, delay=1.2, note="Lock in your guess."), think=10),
    Beat("Ninety percent. So it is answer D.",
         SRC + '<div class="mid a" style="animation:in .4s both">Students switching careers</div>'
         '<div class=a style="margin-top:30px;display:flex;justify-content:center;animation:in .3s .2s both">'
         + ring(SWITCH, 0.3) + '</div>'
         f'<div class=a style="margin-top:30px;animation:in .4s 1.6s both">{bubbles("D", "ABCD")}</div>',
         sfx=[("pop", 0.3), ("ding", 1.6)], min_len=3.0),
    Beat("In a class of two hundred eighty seven. Nearly the whole class is changing paths.",
         SRC + f'<div class="big a" style="font-size:200px;color:{GOLD};animation:pop .4s .2s both">{SIZE}</div>'
         '<div class="mid a" style="animation:in .3s .6s both">students in the class</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .4s 2.0s both">A career switch is <span class=mint>normal</span>.</div>',
         sfx=[("pop", 0.2), ("ding", 2.0)], min_len=3.4),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Grad School", "UCLA Anderson MBA.<br>How many are<br>switching careers?", 100)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=277)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
