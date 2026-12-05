"""Reel 2026-12-07-r1, series GMAT Trick: 65 x 65 in your head. Quant. Voiced af_heart (rebuilt 5 Dec), score v1, v2 style with the
4 Dec retention rules (25 to 40 s; question and promise at frame 0; answer right after the timer, then the trick in
quick beats; the trap in one line).

Original question for 805 Score Lab: what is 65 x 65?  (A) 3,625 (B) 4,025 (C) 4,225 (D) 4,250 (E) 4,325.
Answer C, verified in build/items/2026-12-07-r1.py (repeated addition).
Trick for a square ending in 5: multiply the tens digit by the next number (6 x 7 = 42), then write 25: 4,225.
Why: (10a + 5)^2 = 100 a(a + 1) + 25.  Trap: A (3,625), 6 x 6 instead of 6 x 7.
Difficulty: our estimate, easy.
Quality-log next step applied (6 Dec r1: hook graphic popped in from 0.2 s): every hook element is on screen at
frame 0. Early follow line in the solving note (VP, 2 Dec test).
Usage: python3 posts/2026-12-07-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-07-r1"
CHOICES = [("A", "3,625"), ("B", "4,025"), ("C", "4,225"), ("D", "4,250"), ("E", "4,325")]
GOLD = "#ffd166"
assert 65 * 65 == 4225 == 100 * 6 * 7 + 25 and 100 * 6 * 6 + 25 == 3625
for a in range(1, 10):
    assert (10 * a + 5) ** 2 == 100 * a * (a + 1) + 25


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both">{text}</div>')


HOOK = ('<span class=chip style="font-size:44px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:190px;margin-top:40px">65 × 65</div>'
        '<div class=big style="font-size:120px;margin-top:10px">= <span class=mint>?</span></div>'
        '<div class=mid style="margin-top:50px">No calculator.<br>No long multiplication.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 65 × 65?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">65 × 65</div>'
          '<div class="big a" style="font-size:210px;color:#BFFBD1;margin-top:10px;animation:pop .45s .5s both">4,225</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.6s both">{bubbles("C")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Step 1</div>'
         '<div style="display:flex;align-items:center;gap:26px;margin-top:40px">'
         '<div class="big a" style="font-size:200px;animation:pop .35s .1s both">6<span style="opacity:.35">5</span></div>'
         '<div class="big a" style="font-size:110px;animation:in .3s .9s both">→</div>'
         + chip("6", MINT, 1.2, 110) + '<div class="big a" style="font-size:100px;animation:in .3s 1.5s both">×</div>'
         + chip("7", GOLD, 1.8, 110) + '</div>'
         '<div class="big a" style="font-size:200px;margin-top:50px;animation:pop .4s 3.0s both">= <span class=mint>42</span></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Step 2</div>'
         '<div style="display:flex;align-items:center;gap:10px;margin-top:60px">'
         '<div class="big a" style="font-size:220px;animation:pop .35s .1s both">42</div>'
         '<div class="big a" style="font-size:220px;color:' + GOLD + ';animation:pop .4s 1.0s both">25</div></div>'
         '<div class="mid a" style="margin-top:50px;animation:in .4s 2.0s both">Every square ending in 5<br>ends in 25.</div>')

TRAP = ('<div style="display:flex;align-items:center;gap:40px">'
        '<div class="big a" style="font-size:130px;animation:in .3s both"><span style="position:relative">3,625'
        + strike(0.8, 14) + '</span></div></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s .6s both">6 × 6 is the trap.</div>'
        '<div class="mid a" style="margin-top:30px;animation:in .3s 1.6s both">Always the <span class=mint>next</span> number: 6 × 7.</div>'
        '<div style="display:flex;gap:20px;margin-top:50px">' + chip("35² = 1,225", MINT, 2.4, 58)
        + chip("85² = 7,225", GOLD, 3.0, 58) + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Sixty five times sixty five, in your head. There is a five second trick.", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, four thousand two hundred twenty five.", ANSWER, sfx=[("ding", 0.5), ("pop", 1.6)],
         min_len=2.6),
    Beat("First, multiply six by the next number up, seven. You get forty two.", STEP1,
         sfx=[("pop", 1.2), ("pop", 1.8), ("ding", 3.0)], min_len=3.6),
    Beat("Then write twenty five on the end.", STEP2, sfx=[("pop", 0.1), ("ding", 1.0)], min_len=2.6),
    Beat("Six times six is the trap. It works for every square ending in five.", TRAP,
         sfx=[("thump", 0.8), ("pop", 2.4), ("pop", 3.0)], min_len=3.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "65 × 65<br>in 5 seconds?", 130)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=223)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
