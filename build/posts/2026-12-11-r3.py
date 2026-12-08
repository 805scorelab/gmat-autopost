"""Reel 2026-12-11-r3, series GMAT Trick, TRIAL Reel (18:00, no grid position): the average of 2, 4, 6, ..., 100.
Quant (averages; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec
retention rules.
Hook test for the trial slot (Fri: "new hook test"): a challenge sticker "Bet it's not 50." on a drawn number line at
frame 0, after the "5-second trick" chip, the command "Don't multiply this." (7 Dec r3), the calculator split
(9 Dec r3) and the short spoken hook (10 Dec r3). Compare 3-second hold.

Original question for 805 Score Lab: what is the average of the even numbers 2, 4, 6, ..., 100?
(A) 49 (B) 50 (C) 51 (D) 52 (E) 2,550.
Answer C, verified in build/items/2026-12-11-r3.py (exact average of the list).
Trick: evenly spaced list, so average = (first + last) / 2 = (2 + 100) / 2 = 51.
Trap: B (50), half of 100.
Difficulty: our estimate, easy.
Quality-log next step applied (10 Dec r1): the answer number shows at 0 s of the answer beat.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 8 Dec.
Usage: python3 posts/2026-12-11-r3.py
"""
import json
import sys
import pathlib
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-11-r3"
CHOICES = [("A", "49"), ("B", "50"), ("C", "51"), ("D", "52"), ("E", "2,550")]
GOLD = "#ffd166"
XS = list(range(2, 101, 2))
assert Fraction(sum(XS), len(XS)) == 51 == (2 + 100) // 2 and sum(XS) == 2550 and len(XS) == 50


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


def line(points, delay=0.0, mid=None):
    w = 840
    ticks = "".join(f'<line x1="{20 + i * (w - 40) / 49:.1f}" y1="70" x2="{20 + i * (w - 40) / 49:.1f}" y2="96" '
                    f'stroke="#888" stroke-width="3"/>' for i in range(50))
    labels = "".join(f'<text x="{20 + (v / 2 - 1) * (w - 40) / 49:.1f}" y="150" fill="#fff" font-size="40" '
                     f'font-weight="800" text-anchor="{'start' if v == 2 else 'end' if v == 100 else 'middle'}" font-family="Montserrat">{v}</text>'
                     for v in points)
    m = ""
    if mid is not None:
        x = 20 + (mid / 2 - 1) * (w - 40) / 49 + (w - 40) / 98
        m = (f'<circle cx="{x:.1f}" cy="83" r="20" fill="{MINT}"/><text x="{x:.1f}" y="40" fill="{MINT}" '
             f'font-size="48" font-weight="800" text-anchor="middle" font-family="Montserrat">51</text>')
    return (f'<svg class=a width="{w}" height="170" style="animation:in .3s {delay:.2f}s both">'
            f'<line x1="10" y1="83" x2="{w - 10}" y2="83" stroke="#fff" stroke-width="5"/>{ticks}{labels}{m}</svg>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + RED + ';color:#fff;'
        'transform:rotate(-3deg)">Bet it\'s not 50.</span>'
        '<div class=big style="font-size:96px;margin-top:40px">2, 4, 6, ... 100</div>'
        '<div class=big style="font-size:96px;margin-top:10px">The <span class=mint>average</span>?</div>'
        '<div style="margin-top:50px">' + line([2, 100]) + '</div>'
        '<div class=mid style="margin-top:30px">No adding. 5 seconds.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is the average of the even numbers 2, 4, 6, ..., 100?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Average of 2, 4, 6, ... 100</div>'
          '<div class="big a" style="font-size:260px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">51</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Evenly spaced: first + last</div>'
         '<div style="display:flex;align-items:center;gap:20px;margin-top:60px">'
         + chip("2", MINT, 0.3, 130) + '<div class="big a" style="font-size:110px;animation:in .3s .6s both">+</div>'
         + chip("100", MINT, 0.9, 130) + '</div>'
         '<div class="big a" style="font-size:150px;margin-top:50px;animation:pop .4s 1.6s both">÷ 2 = <span class=mint>51</span></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Pair them up</div>'
         '<div class="big a" style="font-size:100px;margin-top:50px;animation:pop .3s .3s both">2 + 100 = 102</div>'
         '<div class="big a" style="font-size:100px;margin-top:20px;animation:pop .3s .9s both">4 + 98 = 102</div>'
         '<div class="big a" style="font-size:100px;margin-top:20px;animation:pop .3s 1.5s both">6 + 96 = 102</div>'
         '<div style="margin-top:40px">' + line([2, 100], 2.0, mid=50) + '</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Half of 100?</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">50'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">The list starts at 2, not 0</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("The average of every even number up to one hundred? Bet it is not fifty.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, fifty one.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("The numbers are evenly spaced. Add the first and the last, then divide by two.", STEP1,
         sfx=[("pop", 0.3), ("pop", 0.9), ("ding", 1.6)], min_len=2.8),
    Beat("Every pair adds to one hundred two. Half of that is fifty one.", STEP2,
         sfx=[("pop", 0.3), ("pop", 0.9), ("pop", 1.5), ("ding", 2.0)], min_len=3.0),
    Beat("Fifty is the trap. The list starts at two.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.8),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "2, 4, 6 ... 100:<br>the average?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=283)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
