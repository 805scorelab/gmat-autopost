"""Reel 2026-12-10-r1, series GMAT Trick: count the multiples of 7 between 100 and 200. Quant (counting, number
properties; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec
retention rules (25 to 40 s; question and promise at frame 0; answer right after the timer, then the trick in quick
beats; the trap in one line).

Original question for 805 Score Lab: how many multiples of 7 are between 100 and 200?
(A) 13 (B) 14 (C) 15 (D) 16 (E) 28.
Answer B, verified in build/items/2026-12-10-r1.py (brute force count 101 to 199).
Trick: count up to 200 (200 / 7 = 28 rem 4, so 28), count up to 99 (99 / 7 = 14 rem 1, so 14), subtract: 14.
Trap: A (13), (196 - 105) / 7 = 13, forgetting to count both ends.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (9 Dec r1: match the spoken number to the on-screen chip): every spoken number appears
on screen as the same number at that moment. Early follow line in the solving note (VP, 2 Dec test).
Built by the 3-day buffer run 7 Dec.
Usage: python3 posts/2026-12-10-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-10-r1"
CHOICES = [("A", "13"), ("B", "14"), ("C", "15"), ("D", "16"), ("E", "28")]
GOLD = "#ffd166"
assert 200 // 7 == 28 and 99 // 7 == 14 and 28 - 14 == 14
assert sum(1 for n in range(101, 200) if n % 7 == 0) == 14 and (196 - 105) // 7 == 13


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:112px;margin-top:50px">Multiples of <span class=mint>7</span></div>'
        '<div class=big style="font-size:112px;margin-top:10px">between<br>100 and 200?</div>'
        '<div class=mid style="margin-top:50px">How many? No listing.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many multiples of 7 are between 100 and 200?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Multiples of 7, 100 to 200</div>'
          '<div class="big a" style="font-size:260px;color:#BFFBD1;margin-top:30px;animation:pop .45s .4s both">14</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.4s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Step 1: count up to 200</div>'
         '<div class="big a" style="font-size:150px;margin-top:50px;animation:pop .4s .4s both">200 ÷ 7</div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:40px">'
         '<div class="mid a" style="animation:in .3s 1.0s both">=</div>'
         + chip("28", MINT, 1.2, 130) + '<div class="mid a" style="color:#999;animation:in .3s 1.6s both">r 4</div></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Step 2: drop the ones below 100</div>'
         '<div class="big a" style="font-size:130px;margin-top:40px;animation:pop .35s .3s both">99 ÷ 7 = '
         f'<span style="color:{GOLD}">14</span></div>'
         '<div style="display:flex;align-items:center;gap:20px;margin-top:60px">'
         + chip("28", MINT, 1.2, 130) + '<div class="big a" style="font-size:130px;animation:in .3s 1.5s both">−</div>'
         + chip("14", GOLD, 1.7, 130) + '</div>'
         '<div class="big a" style="font-size:180px;margin-top:40px;animation:pop .4s 2.3s both">= <span class=mint>14</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">105, 112, ... 196</div>'
        '<div class="big a" style="font-size:110px;margin-top:40px;animation:in .3s .3s both">(196 − 105) ÷ 7</div>'
        '<div class="big a" style="font-size:170px;margin-top:20px;animation:in .3s .6s both"><span style="position:relative">= 13'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s 1.4s both">Count both ends: + 1</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Count every multiple of seven between one hundred and two hundred. There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, fourteen.", ANSWER, sfx=[("ding", 0.4), ("pop", 1.4)], min_len=2.4),
    Beat("Two hundred divided by seven is twenty eight.", STEP1,
         sfx=[("pop", 0.4), ("pop", 1.2)], min_len=2.6),
    Beat("Ninety nine divided by seven is fourteen. Subtract. Fourteen.", STEP2,
         sfx=[("pop", 0.3), ("pop", 1.2), ("pop", 1.7), ("ding", 2.3)], min_len=3.2),
    Beat("Thirteen is the trap. Count both ends.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.4)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "Multiples of 7<br>in 5 seconds?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=269)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
