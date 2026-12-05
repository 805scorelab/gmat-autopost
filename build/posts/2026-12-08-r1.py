"""Reel 2026-12-08-r1, series GMAT Trick: 11 x 47 in your head. Quant. Voiced af_heart (speed 0.9), score v1, v2 style
with the 4 Dec retention rules (25 to 40 s; question and promise at frame 0; answer right after the timer, then the
trick in quick beats; the trap in one line).

Original question for 805 Score Lab: what is 11 x 47?  (A) 417 (B) 447 (C) 507 (D) 517 (E) 4,117.
Answer D, verified in build/items/2026-12-08-r1.py (repeated addition).
Trick for 11 x a two-digit number: split the digits (4 _ 7) and put their sum in the middle. 4 + 7 = 11, so write
1 and carry 1 onto the 4: 517. Why: 11 x (10a + b) = 100a + 10(a + b) + b.
Trap: E (4,117), writing 11 in the middle without carrying.
Difficulty: our estimate, easy.
Quality-log next step applied (7 Dec r1: hook "65 x 65" at 190 px nearly filled the width): hook number at 170 px,
promise chip at 56 px. Trap example chips stacked, nowrap (first render wrapped them). Early follow line in the solving note (VP, 2 Dec test).
Built by the 3-day buffer run 5 Dec.
Usage: python3 posts/2026-12-08-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-08-r1"
CHOICES = [("A", "417"), ("B", "447"), ("C", "507"), ("D", "517"), ("E", "4,117")]
GOLD = "#ffd166"
assert 11 * 47 == 517 == 100 * 4 + 10 * (4 + 7) + 7 and 11 * 36 == 396 and 11 * 72 == 792
for a in range(1, 10):
    for b in range(10):
        assert 11 * (10 * a + b) == 100 * a + 10 * (a + b) + b


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:170px;margin-top:50px">11 × 47</div>'
        '<div class=big style="font-size:120px;margin-top:10px">= <span class=mint>?</span></div>'
        '<div class=mid style="margin-top:50px">No calculator.<br>No long multiplication.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 11 × 47?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">11 × 47</div>'
          '<div class="big a" style="font-size:210px;color:#BFFBD1;margin-top:10px;animation:pop .45s .5s both">517</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.6s both">{bubbles("D")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Step 1: split</div>'
         '<div style="display:flex;align-items:center;gap:30px;margin-top:50px">'
         + chip("4", MINT, 0.2, 150) + '<div class="big a" style="font-size:150px;opacity:.5;animation:in .3s .9s both">_</div>'
         + chip("7", MINT, 0.5, 150) + '</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .3s 1.6s both">Middle = 4 + 7 = '
         f'<span style="color:{GOLD}">11</span></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Step 2: carry the 1</div>'
         '<div style="display:flex;align-items:center;gap:20px;margin-top:50px">'
         + chip("4 + 1", GOLD, 0.3, 110) + chip("1", GOLD, 0.8, 110) + chip("7", MINT, 1.1, 110) + '</div>'
         '<div class="big a" style="font-size:200px;margin-top:60px;animation:pop .4s 2.2s both">= <span class=mint>517</span></div>')

TRAP = ('<div class="big a" style="font-size:150px;animation:in .3s both"><span style="position:relative">4,117'
        + strike(0.8, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s .6s both">Forgot to carry.</div>'
        '<div class="mid a" style="margin-top:30px;animation:in .3s 1.6s both">Sum under 10? Just drop it in:</div>'
        '<div style="display:flex;flex-direction:column;gap:20px;margin-top:40px;width:fit-content;white-space:nowrap">'
        + chip("11 × 36 = 396", MINT, 2.4, 64) + chip("11 × 72 = 792", GOLD, 3.0, 64) + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Eleven times forty seven, in your head. There is a five second trick.", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is D, five hundred seventeen.", ANSWER, sfx=[("ding", 0.5), ("pop", 1.6)], min_len=2.6),
    Beat("Split the four and the seven. Their sum goes in the middle. Four plus seven is eleven.", STEP1,
         sfx=[("pop", 0.2), ("pop", 0.5), ("ding", 1.6)], min_len=3.4),
    Beat("Keep the one, and carry the other one onto the four. Five, one, seven.", STEP2,
         sfx=[("pop", 0.3), ("pop", 0.8), ("pop", 1.1), ("ding", 2.2)], min_len=3.2),
    Beat("Forgetting to carry is the trap. If the sum is under ten, just drop it in.", TRAP,
         sfx=[("thump", 0.8), ("pop", 2.4), ("pop", 3.0)], min_len=3.6),
    Beat("Follow for a new question every day.", follow_card("D"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "11 × 47<br>in 5 seconds?", 130)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=233)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
