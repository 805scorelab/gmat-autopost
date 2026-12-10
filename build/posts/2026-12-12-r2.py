"""Reel 2026-12-12-r2, series Grad School: guess the median GMAT Focus score of the Berkeley Haas Full-time MBA
Class of 2028. Voiced af_heart (speed 0.9), score v1, v2 style.
Weekly plan: Saturday 21:00 Reel = grad school. Weekly review 7 Dec: 25 to 32 s, the guess on screen at frame 0 as
lettered answer tiles with the question, no intro line; then the 10 s timer, the reveal with the source, at most one
extra fact, the follow card.

Facts read on 10 Dec 2026 from the primary source, https://mba.haas.berkeley.edu/admissions/class-profile , heading
"Berkeley Haas Full-time MBA Class of 2028", read twice: GMAT Focus Scores, Median 685, Middle 80% Score Range 645-722.
Guess options 625, 655 and 715 are labelled as guesses. No ranking, no admissions promise, no logo, no percentile
claim. Spoken lines avoid the school name (on screen "Berkeley Haas").
Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-12-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, cover, follow_card, think_scene

ID = "2026-12-12-r2"
GOLD = "#ffd166"
GUESS = [("A", "625"), ("B", "655"), ("C", "685"), ("D", "715")]
MEDIAN, LO, HI = 685, 645, 722
assert GUESS[2][1] == str(MEDIAN) and LO < MEDIAN < HI


def tiles(font=96, anim=False):
    return ('<div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:50px">'
            + "".join(f'<div class=a style="display:flex;align-items:center;gap:22px;background:#1b1b1b;border:4px solid #333;'
                      f'border-radius:28px;padding:22px 30px;{"animation:pop .3s " + str(0.15 * i) + "s both" if anim else ""}">'
                      f'<div style="font:800 64px Montserrat;color:{MINT}">{k}</div>'
                      f'<div style="font:800 {font}px Montserrat">{v}</div></div>' for i, (k, v) in enumerate(GUESS))
            + '</div>')


def range_bar(delay=0.4, width=820):
    # scale 600 to 760 across the width
    x = lambda v: (v - 600) / 160 * width
    return (f'<svg width="{width}" height="230" viewBox="0 0 {width} 230">'
            f'<rect x="0" y="100" width="{width}" height="16" rx="8" fill="#262626"/>'
            f'<rect class=a x="{x(LO):.0f}" y="92" width="{x(HI) - x(LO):.0f}" height="32" rx="16" fill="{MINT}" '
            f'style="transform-origin:{x(LO):.0f}px 108px;animation:grow .8s {delay:.2f}s both"/>'
            f'<circle class=a cx="{x(MEDIAN):.0f}" cy="108" r="30" fill="{GOLD}" style="animation:pop .4s {delay + 0.9:.2f}s both"/>'
            f'<text x="{x(LO):.0f}" y="190" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" fill="#fff">{LO}</text>'
            f'<text x="{x(HI):.0f}" y="190" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="52" fill="#fff">{HI}</text>'
            f'<text x="{x(MEDIAN):.0f}" y="56" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="56" fill="{GOLD}">{MEDIAN}</text>'
            '</svg>')


CSS = '<style>@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}</style>'
SRC = ('<div style="font:600 34px Inter;color:#999;margin-bottom:24px">'
       'Source: Berkeley Haas, Full-time MBA Class of 2028 profile</div>')

HOOK = ('<span class=chip style="font-size:40px;width:fit-content">Grad school · guess first</span>'
        '<div class=big style="font-size:84px;margin-top:30px">Berkeley Haas MBA.<br>Guess the median<br>'
        '<span class=mint>GMAT Focus</span> score.</div>' + tiles())

QUESTION = ('<div style="font:700 56px/1.3 Inter">Berkeley Haas, Full-time MBA Class of 2028.<br><b>What is the median '
            'GMAT Focus score?</b></div>' + tiles(80))

beats = [
    Beat("What is the median GMAT Focus score in this business school class? Guess.", HOOK, sfx=[("pop", 0.0)]),
    Beat("You have ten seconds.", think_scene(QUESTION, 10, delay=1.2, note="Lock in your guess."), think=10),
    Beat("Six hundred eighty five. So it is answer C.",
         SRC + '<div class="mid a" style="animation:in .4s both">Median GMAT Focus score</div>'
         f'<div class="big a" style="font-size:220px;color:{GOLD};animation:pop .4s .3s both">{MEDIAN}</div>'
         f'<div class=a style="margin-top:30px;animation:in .4s 1.6s both">{bubbles("C", "ABCD")}</div>',
         sfx=[("pop", 0.3), ("ding", 1.6)], min_len=3.0),
    Beat("The middle eighty percent scored from six hundred forty five to seven hundred twenty two.",
         CSS + SRC + '<div class="mid a" style="animation:in .3s both">Middle 80% of the class</div>'
         '<div class=a style="margin-top:40px;display:flex;justify-content:center;animation:in .3s .2s both">'
         + range_bar(0.4) + '</div>'
         '<div class="mid a" style="margin-top:50px;animation:in .4s 2.2s both">Know the range, <span class=mint>not just the middle</span>.</div>',
         sfx=[("pop", 0.4), ("pop", 1.3), ("ding", 2.2)], min_len=3.6),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Grad School", "Berkeley Haas MBA.<br>Guess the median<br>GMAT Focus score.", 100)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=307)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
