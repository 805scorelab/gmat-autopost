"""Reel 2026-12-09-r1, series GMAT Trick: 97 x 97 in your head. Quant. Voiced af_heart (speed 0.9), score v1, v2 style
with the 4 Dec retention rules (25 to 40 s; question and promise at frame 0; answer right after the timer, then the
trick in quick beats; the trap in one line).

Original question for 805 Score Lab: what is 97 x 97?  (A) 9,091 (B) 9,409 (C) 9,419 (D) 9,709 (E) 9,991.
Answer B, verified in build/items/2026-12-09-r1.py (repeated addition).
Trick for squaring a number just below 100: 97 is 3 below 100; take 3 off again (94) for the first two digits, and the
gap squared (3^2 = 09) for the last two: 9,409. Why: (100 - d)^2 = 100(100 - 2d) + d^2.
Trap: E (9,991), 10,000 - 9, squaring only the gap.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (8 Dec r1: 40.0 s on the upper edge): each trick beat says one short sentence.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 6 Dec.
Usage: python3 posts/2026-12-09-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-09-r1"
CHOICES = [("A", "9,091"), ("B", "9,409"), ("C", "9,419"), ("D", "9,709"), ("E", "9,991")]
GOLD = "#ffd166"
assert 97 * 97 == 9409 == 100 * 94 + 9 and 96 * 96 == 9216 and 10000 - 9 == 9991
for d in range(1, 10):
    assert (100 - d) ** 2 == 100 * (100 - 2 * d) + d * d


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:170px;margin-top:50px">97 × 97</div>'
        '<div class=big style="font-size:120px;margin-top:10px">= <span class=mint>?</span></div>'
        '<div class=mid style="margin-top:50px">No calculator.<br>No long multiplication.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 97 × 97?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">97 × 97</div>'
          '<div class="big a" style="font-size:210px;color:#BFFBD1;margin-top:10px;animation:pop .45s .5s both">9,409</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.6s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Step 1: 3 below 100</div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:50px">'
         + chip("97", MINT, 0.2, 120) + '<div class="mid a" style="animation:in .3s .6s both">→</div>'
         + chip("100", "#fff", 0.8, 120) + '</div>'
         '<div class="mid a" style="margin-top:30px;animation:in .3s 1.2s both">Gap = <span style="color:'
         + GOLD + '">3</span></div>'
         '<div class="big a" style="font-size:150px;margin-top:40px;animation:pop .4s 2.0s both">97 − 3 = '
         '<span class=mint>94</span></div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Step 2: square the gap</div>'
         '<div class="big a" style="font-size:130px;margin-top:40px;animation:pop .35s .3s both">3² = '
         f'<span style="color:{GOLD}">09</span></div>'
         '<div style="display:flex;align-items:center;gap:20px;margin-top:50px">'
         + chip("94", MINT, 1.0, 130) + chip("09", GOLD, 1.4, 130) + '</div>'
         '<div class="big a" style="font-size:180px;margin-top:40px;animation:pop .4s 2.0s both">= <span class=mint>9,409</span></div>')

TRAP = ('<div class="big a" style="font-size:150px;animation:in .3s both"><span style="position:relative">9,991'
        + strike(0.8, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s .6s both">10,000 − 9 is the trap.</div>'
        '<div class="mid a" style="margin-top:40px;animation:in .3s 1.2s both">Same trick:</div>'
        '<div style="display:flex;flex-direction:column;gap:20px;margin-top:30px;width:fit-content">'
        + chip("96 × 96 = 92 | 16", MINT, 1.6, 64) + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Ninety seven times ninety seven, in your head. There is a five second trick.", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, nine thousand four hundred nine.", ANSWER, sfx=[("ding", 0.5), ("pop", 1.6)], min_len=2.6),
    Beat("Ninety seven is three below one hundred. Take three off again. Ninety four.", STEP1,
         sfx=[("pop", 0.2), ("pop", 0.8), ("ding", 2.0)], min_len=3.2),
    Beat("Then square the three. Zero nine goes last.", STEP2,
         sfx=[("pop", 0.3), ("pop", 1.0), ("pop", 1.4), ("ding", 2.0)], min_len=3.0),
    Beat("Ten thousand minus nine is the trap.", TRAP,
         sfx=[("thump", 0.8), ("pop", 1.6)], min_len=3.8),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "97 × 97<br>in 5 seconds?", 130)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=251)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
