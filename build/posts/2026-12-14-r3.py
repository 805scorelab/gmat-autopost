"""Reel 2026-12-14-r3, EXPERIMENT Reel (18:00, no grid position; owner 10 Dec), series GMAT Trick: how many perfect
squares from 1 to 200? Quant (number properties). Voiced af_heart (speed 0.9), score v1, v2 style, 10 s timer,
4 Dec retention rules.
Experiment (docs/daily/experiments.md): hook type, visual-first. Frame 0 is a dot square filling up layer by layer
with no words on screen for the first 1.5 s; the question text arrives after it. Control: 14 Dec r1 (question-first
text hook with the "5-second trick" chip). Everything else follows the same standard.

Original question for 805 Score Lab: how many perfect squares are there from 1 to 200, inclusive?
(A) 10 (B) 13 (C) 14 (D) 15 (E) 20.
Answer C, verified in build/items/2026-12-14-r3.py (brute force over 1 to 200).
Trick: find the biggest square that fits: 14 x 14 = 196, 15 x 15 = 225 is too big, so 1 x 1 up to 14 x 14: 14.
Trap: D (15), taking 15 x 15 = 225, which is past 200.
Difficulty: our estimate, easy. Built by the 3-day buffer run 11 Dec.
Usage: python3 posts/2026-12-14-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-14-r3"
CHOICES = [("A", "10"), ("B", "13"), ("C", "14"), ("D", "15"), ("E", "20")]
GOLD = "#ffd166"
SQ = [n * n for n in range(1, 15)]
assert SQ[-1] == 196 <= 200 < 225 == 15 * 15 and len(SQ) == 14
assert sum(1 for n in range(1, 201) if round(n ** 0.5) ** 2 == n) == 14


def dot_square(n, size, delay=0.0, step=0.1):
    cell = size / n
    dots = []
    for r in range(n):
        for c in range(n):
            k = max(r, c)
            x, y = c * cell + cell / 2, r * cell + cell / 2
            dots.append(f'<circle class=a cx="{x:.1f}" cy="{y:.1f}" r="{cell * 0.38:.1f}" fill="{MINT if k % 2 else GOLD}" '
                        f'style="transform-origin:{x:.1f}px {y:.1f}px;animation:pop .25s {delay + k * step:.2f}s both"/>')
    return f'<svg width="{size:.0f}" height="{size:.0f}" viewBox="0 0 {size:.0f} {size:.0f}">' + "".join(dots) + '</svg>'


# visual first: the square fills for 1.4 s with no words, then the counter and question fade in
HOOK = ('<div style="display:flex;justify-content:center;margin-top:10px">' + dot_square(14, 700, -0.45, 0.1) + '</div>'
        '<div class="big a" style="font-size:90px;margin-top:40px;animation:in .3s 1.5s both">14 × 14 = <span class=mint>196</span></div>'
        '<div class="mid a" style="margin-top:20px;animation:in .3s 1.9s both">How many squares from 1&nbsp;to&nbsp;200?</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many perfect squares are there from 1 to 200, inclusive?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Perfect squares, 1&nbsp;to&nbsp;200</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">14</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')


def chip(text, colour, delay):
    return (f'<div class=a style="padding:10px 0;border-radius:18px;background:{colour};color:#06142B;text-align:center;'
            f'font:800 58px Montserrat;animation:pop .3s {delay:.2f}s both">{text}</div>')


STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Find the biggest square that fits</div>'
         '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:40px;width:840px">'
         + "".join(chip(str(s), MINT, 0.2 + 0.14 * i) for i, s in enumerate(SQ))
         + chip("225", RED, 0.2 + 0.14 * 14) + '</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.6s both">196 fits. <span style="color:' + RED + '">225 is past 200.</span></div>')

STEP2 = ('<div class="big a" style="font-size:110px;animation:pop .3s .2s both">1 × 1</div>'
         '<div class="big a" style="font-size:90px;margin-top:10px;animation:in .3s .6s both">up to</div>'
         '<div class="big a" style="font-size:110px;margin-top:10px;animation:pop .3s 1.0s both">14 × 14</div>'
         '<div class="big a" style="font-size:150px;margin-top:40px;color:#BFFBD1;animation:pop .3s 1.6s both">= 14 squares</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">One square too many</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">15'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">15 × 15 = 225, past 200</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("How many perfect squares fit between one and two hundred?", HOOK, sfx=[("pop", 0.0), ("ding", 1.5)],
         min_len=2.6),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, fourteen.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("Find the biggest square that fits. Fourteen squared fits under two hundred. Fifteen squared does not.", STEP1,
         sfx=[("pop", 0.2 + 0.14 * i) for i in range(0, 15, 2)] + [("ding", 2.6)], min_len=3.0),
    Beat("So it runs from one squared to fourteen squared. Fourteen of them.", STEP2,
         sfx=[("pop", 0.2), ("pop", 1.0), ("ding", 1.6)], min_len=2.4),
    Beat("Fifteen is the trap. Fifteen squared is already past two hundred.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "Perfect squares<br>from 1 to 200:<br>how many?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=347)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
