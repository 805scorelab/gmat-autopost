"""Reel 2026-12-14-r1, series GMAT Trick: the sum of the first 20 odd numbers. Quant (number patterns; weekly review
7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules. Control for
the 14 Dec experiment (r3): question-first text hook with the "5-second trick" chip.

Original question for 805 Score Lab: what is 1 + 3 + 5 + ... + 39, the sum of the first 20 positive odd integers?
(A) 200 (B) 380 (C) 400 (D) 420 (E) 800.
Answer C, verified in build/items/2026-12-14-r1.py (direct sum).
Trick: the first n odd numbers add up to n squared (each odd number adds an L-shaped layer to a square of dots):
20 x 20 = 400.
Trap: D (420) = 20 x 21, the sum of the first 20 EVEN numbers.
Difficulty: our estimate, easy to medium.
Quality-log next steps applied: no spoken digit strings (13 Dec r1); equation lines at 86 px or less (12 Dec r3);
join the hook's last words with &nbsp; (13 Dec r3).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 11 Dec.
Usage: python3 posts/2026-12-14-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-14-r1"
CHOICES = [("A", "200"), ("B", "380"), ("C", "400"), ("D", "420"), ("E", "800")]
GOLD = "#ffd166"
assert sum(range(1, 40, 2)) == 400 == 20 ** 2 and len(range(1, 40, 2)) == 20
assert sum(range(2, 41, 2)) == 420 == 20 * 21
assert all(sum(range(1, 2 * n, 2)) == n * n for n in range(1, 30))


def dot_square(n, cell=90, delay=0.2, step=0.45):
    """n x n dots; layer k (the L that turns a (k-1) square into a k square) pops in at delay + k*step."""
    cols = [MINT, GOLD]
    dots = []
    for r in range(n):
        for c in range(n):
            k = max(r, c)
            dots.append(f'<circle class=a cx="{c * cell + cell / 2:.0f}" cy="{r * cell + cell / 2:.0f}" r="{cell * 0.36:.0f}" '
                        f'fill="{cols[k % 2]}" style="transform-origin:{c * cell + cell / 2:.0f}px {r * cell + cell / 2:.0f}px;'
                        f'animation:pop .3s {delay + k * step:.2f}s both"/>')
    return f'<svg width="{n * cell}" height="{n * cell}" viewBox="0 0 {n * cell} {n * cell}">' + "".join(dots) + '</svg>'


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:86px;margin-top:50px;white-space:nowrap">1 + 3 + 5 + ... + 39</div>'
        '<div class=big style="font-size:120px;margin-top:10px">= <span class=mint>?</span></div>'
        '<div class=mid style="margin-top:40px">The first 20 odd numbers.<br>No&nbsp;adding&nbsp;up.</div>')

QUESTION = ('<div style="font:700 62px/1.3 Inter">What is 1 + 3 + 5 + ... + 39, the sum of the first 20 positive odd '
            'integers?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">1 + 3 + 5 + ... + 39</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">400</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">1, then +3, then +5, then +7</div>'
         '<div class=a style="margin-top:50px;display:flex;justify-content:center;animation:in .2s both">'
         + dot_square(4, 150, 0.3, 0.6) + '</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.5s both">Each odd number <span class=mint>squares</span> it up.</div>')

STEP2 = ('<div class="mid a" style="animation:in .3s both;white-space:nowrap">1 + 3 = 4 = 2 × 2</div>'
         '<div class="mid a" style="animation:in .3s .2s both;white-space:nowrap">1 + 3 + 5 = 9 = 3 × 3</div>'
         '<div class="big a" style="font-size:110px;margin-top:40px;animation:pop .3s .4s both">20 odd numbers</div>'
         '<div class="big a" style="font-size:110px;margin-top:20px;animation:pop .3s 1.1s both">= 20 × 20</div>'
         '<div class="big a" style="font-size:150px;margin-top:20px;color:#BFFBD1;animation:pop .3s 1.8s both">= 400</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">20 × 21 is for even numbers</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">420'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">2 + 4 + ... + 40 = 420</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Add up the first twenty odd numbers. There is a five second trick.", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, four hundred.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("Start with one dot. Add three, then five, then seven. You always get a square.", STEP1,
         sfx=[("pop", 0.3 + 0.6 * k) for k in range(4)] + [("ding", 2.5)], min_len=3.0),
    Beat("So twenty odd numbers make a twenty by twenty square. Four hundred.", STEP2,
         sfx=[("pop", 0.4), ("pop", 1.1), ("ding", 1.8)], min_len=2.6),
    Beat("Four hundred twenty is the trap. That is the sum of the even numbers.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "1 + 3 + 5 + ... + 39<br>in 5 seconds", 104)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=341)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
