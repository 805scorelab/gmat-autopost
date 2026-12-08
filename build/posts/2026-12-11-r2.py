"""Reel 2026-12-11-r2, series GMAT Trick: if x + 1/x = 3, find x^2 + 1/x^2. Quant (short algebra; weekly review
7 Dec: Fri 21:00 is a GMAT trick). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules.

Original question for 805 Score Lab: if x + 1/x = 3, what is x^2 + 1/x^2?  (A) 5 (B) 7 (C) 9 (D) 11 (E) 6.
Answer B, verified in build/items/2026-12-11-r2.py (both real roots of x^2 - 3x + 1 = 0).
Trick: square both sides. (x + 1/x)^2 = x^2 + 2 + 1/x^2 = 9, so x^2 + 1/x^2 = 9 - 2 = 7. No need to find x.
Trap: C (9), squaring the 3 and forgetting the middle term 2 (x times 1/x, twice).
Difficulty: our estimate, medium.
Quality-log next step applied (10 Dec r1): the answer number shows at 0 s of the answer beat.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 8 Dec.
Usage: python3 posts/2026-12-11-r2.py
"""
import json
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-11-r2"
CHOICES = [("A", "5"), ("B", "7"), ("C", "9"), ("D", "11"), ("E", "6")]
GOLD = "#ffd166"
for _x in ((3 + math.sqrt(5)) / 2, (3 - math.sqrt(5)) / 2):
    assert abs(_x + 1 / _x - 3) < 1e-12 and abs(_x ** 2 + _x ** -2 - 7) < 1e-9
X = '<i style="font-family:Georgia,serif">x</i>'
FRAC = f'<span style="display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;font-size:.6em;line-height:1.05"><span>1</span><span style="border-top:5px solid currentColor;padding:0 6px">{X}</span></span>'
FRAC2 = f'<span style="display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;font-size:.6em;line-height:1.05"><span>1</span><span style="border-top:5px solid currentColor;padding:0 6px">{X}²</span></span>'


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        'Don\'t solve for x</span>'
        f'<div class=big style="font-size:120px;margin-top:60px">{X} + {FRAC} = 3</div>'
        f'<div class=big style="font-size:120px;margin-top:40px"><span class=mint>{X}² + {FRAC2}</span> = ?</div>'
        '<div class=mid style="margin-top:60px">One move. 5 seconds.</div>')

QUESTION = (f'<div style="font:700 64px/1.3 Inter">If {X} + 1/{X} = 3, what is {X}² + 1/{X}²?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = (f'<div class="mid a" style="animation:in .3s both">{X}² + 1/{X}²</div>'
          '<div class="big a" style="font-size:260px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">7</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Square both sides</div>'
         f'<div class="big a" style="font-size:110px;margin-top:60px;animation:pop .35s .3s both">({X} + {FRAC})² = 3²</div>'
         f'<div class="big a" style="font-size:96px;margin-top:60px;animation:pop .35s 1.2s both">{X}² + '
         f'<span style="color:{GOLD}">2</span> + {FRAC2} = 9</div>')

STEP2 = (f'<div class="mid mint a" style="animation:in .3s both">The middle term: {X} · 1/{X}, twice</div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:60px">'
         + chip("9", MINT, 0.3, 140) + '<div class="big a" style="font-size:130px;animation:in .3s .6s both">−</div>'
         + chip("2", GOLD, 0.9, 140) + '</div>'
         '<div class="big a" style="font-size:200px;margin-top:50px;animation:pop .4s 1.5s both">= <span class=mint>7</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Just square the 3?</div>'
        '<div class="big a" style="font-size:240px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">9'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">Forgets the middle 2</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("X plus one over x is three. Find x squared plus one over x squared. One move does it.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, seven.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("Square both sides. Three squared is nine.", STEP1,
         sfx=[("pop", 0.3), ("pop", 1.2)], min_len=2.8),
    Beat("The middle term is always two. Nine minus two is seven.", STEP2,
         sfx=[("pop", 0.3), ("pop", 0.9), ("ding", 1.5)], min_len=2.8),
    Beat("Nine is the trap. It forgets the middle two.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.8),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "GMAT Trick", "x + 1/x = 3.<br>Now square it.", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=293)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
