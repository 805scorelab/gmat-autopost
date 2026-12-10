"""Reel 2026-12-12-r1, series GMAT Trick: how many zeros does 25! end with? Quant (number properties, factorials;
weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules
(25 to 40 s; question and promise at frame 0; answer right after the timer, then the trick in quick beats; the trap
in one line).

Original question for 805 Score Lab: how many zeros does 25! (25 x 24 x ... x 1) end with?
(A) 2 (B) 5 (C) 6 (D) 10 (E) 25.
Answer C, verified in build/items/2026-12-12-r1.py (exact 25! with Python integers).
Trick: every trailing zero is a 10 = 2 x 5, and there are more 2s than 5s, so count the 5s: 5, 10, 15, 20, 25 give
five, and 25 = 5 x 5 gives one more: 6.
Trap: B (5), counting multiples of 5 and missing the second 5 in 25.
Difficulty: our estimate, medium.
Quality-log next steps applied: everything in the hook is on screen at frame 0 with no animation (11 Dec r1); SVG
and rows kept to 840 px or less (11 Dec r3); a moving element in every solve beat (11 Dec r2).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-12-r1.py
"""
import json
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-12-r1"
CHOICES = [("A", "2"), ("B", "5"), ("C", "6"), ("D", "10"), ("E", "25")]
GOLD = "#ffd166"
F = str(math.factorial(25))
assert len(F) - len(F.rstrip("0")) == 6 and 25 // 5 + 25 // 25 == 6
HEAD = f"{int(F[:11]):,}"  # leading digits only, so the zeros stay hidden in the hook


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:14px 30px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:200px;margin-top:40px"><span class=mint>25!</span></div>'
        '<div class=mid style="margin-top:10px">25 × 24 × 23 × ... × 1</div>'
        f'<div style="font:800 54px Montserrat;color:#999;margin-top:30px">= {HEAD}...?</div>'
        '<div class=big style="font-size:90px;margin-top:40px">How many zeros<br>at the end?</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many zeros does 25! end with?<br>'
            '<span style="font-size:48px;color:#999">25! = 25 × 24 × ... × 1</span></div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Zeros at the end of 25!</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">6</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Every zero = 10 = 2 × 5</div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:60px">'
         + chip("10", GOLD, 0.2, 120) + '<div class="big a" style="font-size:110px;animation:in .3s .5s both">=</div>'
         + chip("2", "#ccc", 0.8, 120) + '<div class="big a" style="font-size:110px;animation:in .3s 1.0s both">×</div>'
         + chip("5", MINT, 1.2, 120) + '</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .3s 1.8s both">2s are easy to find.<br>'
         '<span class=mint>Count the 5s.</span></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Multiples of 5 up to 25</div>'
         '<div style="display:flex;gap:20px;margin-top:50px">'
         + "".join(chip(str(n), MINT, 0.2 + 0.25 * i, 84) for i, n in enumerate((5, 10, 15, 20, 25))) + '</div>'
         '<div class="big a" style="font-size:110px;margin-top:40px;animation:pop .3s 1.6s both">5 fives</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.2s both">25 = 5 × 5: <span class=mint>one more</span></div>'
         '<div class="big a" style="font-size:150px;margin-top:30px;animation:pop .4s 2.8s both">5 + 1 = <span class=mint>6</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Only counting multiples of 5</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">5'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">25 hides two 5s</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Twenty five factorial ends in zero, zero, zero. How many in a row? Five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C. Six of them.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("Each zero is a ten, two times five. So count each five.", STEP1,
         sfx=[("pop", 0.2), ("pop", 0.8), ("pop", 1.2), ("ding", 1.8)], min_len=3.0),
    Beat("Five, ten, fifteen, twenty and twenty five. Twenty five has a second five. Five plus one is six.", STEP2,
         sfx=[("pop", 0.2 + 0.25 * i) for i in range(5)] + [("pop", 2.2), ("ding", 2.8)], min_len=3.4),
    Beat("Five is the trap. It misses that extra five.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "25! ends in<br>how many zeros?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=311)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
