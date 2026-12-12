"""Reel 2026-12-15-r2, series GMAT Trick: if 2^x = 10, what is 2^(x + 2)? Quant (short algebra, exponent rules;
weekly review 7 Dec favours short algebra). Tuesday 21:00 GMAT trick (weekly review 7 Dec: tests whether 21:00 is weak
by slot or by topic). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules.

Original question for 805 Score Lab: if 2^x = 10, what is the value of 2^(x + 2)?
(A) 12 (B) 20 (C) 30 (D) 40 (E) 100.
Answer D, verified in build/items/2026-12-15-r2.py (x = log2 10, computed).
Trick: never solve for x. 2^(x + 2) = 2^x times 2^2 = 10 x 4 = 40.
Trap: A (12), adding 2 to 10. B (20) uses 2^1; E (100) squares 10.
Difficulty: our estimate, easy to medium.
Quality-log next step applied: one equation per line (14 Dec r1).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.
Usage: python3 posts/2026-12-15-r2.py
"""
import json
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-15-r2"
CHOICES = [("A", "12"), ("B", "20"), ("C", "30"), ("D", "40"), ("E", "100")]
GOLD = "#ffd166"
X = math.log2(10)
assert abs(2 ** (X + 2) - 40) < 1e-9 and abs(2 ** X * 2 ** 2 - 40) < 1e-9

P2X = '2<sup style="font-size:.55em">x</sup>'
P2X2 = '2<sup style="font-size:.55em">x+2</sup>'

HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        f'<div class=big style="font-size:150px;margin-top:50px;white-space:nowrap">{P2X} = 10</div>'
        f'<div class=big style="font-size:150px;margin-top:20px;white-space:nowrap">{P2X2} = <span class=mint>?</span></div>'
        '<div class=mid style="margin-top:50px">Don\'t solve for&nbsp;x.</div>')

QUESTION = (f'<div style="font:700 66px/1.3 Inter">If {P2X} = 10, what is the value of {P2X2}?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = (f'<div class="mid a" style="animation:in .3s both">{P2X2}</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">40</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("D")}</div>')


def chip(text, colour, delay, size=96):
    return (f'<div class=a style="padding:14px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


STEP1 = (f'<div class="big a" style="font-size:130px;white-space:nowrap;animation:in .3s both">{P2X2}</div>'
         '<div style="display:flex;align-items:center;gap:30px;margin-top:40px">'
         + chip(P2X, MINT, 0.6, 110)
         + '<div class="big a" style="font-size:110px;animation:pop .3s 1.1s both">×</div>'
         + chip('2<sup style="font-size:.55em">2</sup>', GOLD, 1.5, 110) + '</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.0s both">Plus 2 up top means times 4.</div>')

STEP2 = ('<div style="display:flex;align-items:center;gap:30px">'
         + chip("10", MINT, 0.1, 130)
         + '<div class="big a" style="font-size:130px;animation:pop .3s .5s both">×</div>'
         + chip("4", GOLD, 0.9, 130) + '</div>'
         '<div class="big a" style="font-size:200px;color:#BFFBD1;margin-top:50px;animation:pop .4s 1.4s both">= 40</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.0s both">x never needed.</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">10 + 2 adds, it should multiply</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">12'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">Exponents add, numbers multiply</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Two to the x is ten. What is two to the x plus two? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is D, forty.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.2),
    Beat("Split it. Two to the x, times two squared.", STEP1,
         sfx=[("pop", 0.6), ("pop", 1.1), ("pop", 1.5), ("ding", 2.0)], min_len=2.6),
    Beat("That is ten times four. Forty. You never find x.", STEP2,
         sfx=[("pop", 0.1), ("pop", 0.5), ("pop", 0.9), ("ding", 1.4)], min_len=2.6),
    Beat("Twelve is the trap. It adds two instead of multiplying by four.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.4),
    Beat("Follow for a new question every day.", follow_card("D"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "GMAT Trick", f"{P2X} = 10.<br>{P2X2} = ?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=373)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
