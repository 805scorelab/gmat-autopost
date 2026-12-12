"""Reel 2026-12-15-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: music OFF (narration and sound effects only, music_level=0) vs the 12:30 control (r1) with the score v1 bed.
Everything else follows the same standard: question-first hook with the "5-second trick" chip, 10 s timer (ticks in
the last 5 s), answer right after the timer, trick, follow card. Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: the product of any 3 consecutive positive integers must be divisible by which
of the following? (A) 4 (B) 5 (C) 6 (D) 9 (E) 12.
Answer C, verified in build/items/2026-12-15-r3.py (n from 1 to 2,000; only 6 divides every product).
Trick: in any 3 consecutive integers one is even and one is a multiple of 3, so 2 x 3 = 6 always divides the product.
To kill the other choices test the smallest case: 1 x 2 x 3 = 6 is not divisible by 4, 5, 9 or 12.
Trap: E (12), from trying 2 x 3 x 4 = 24 or 3 x 4 x 5 = 60 only.
Difficulty: our estimate, medium.
Quality-log next step applied (14 Dec r3): frame 0 checked before the full render (no pop-in from scale 0 at t = 0).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.
Usage: python3 posts/2026-12-15-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-15-r3"
CHOICES = [("A", "4"), ("B", "5"), ("C", "6"), ("D", "9"), ("E", "12")]
GOLD = "#ffd166"
PRODS = [(n, n * (n + 1) * (n + 2)) for n in range(1, 5)]
assert [p for _, p in PRODS] == [6, 24, 60, 120]
assert all((n * (n + 1) * (n + 2)) % 6 == 0 for n in range(1, 5000))
assert all(6 % k for k in (4, 5, 9, 12))


def row(n, p, delay, size=88):
    return (f'<div class="big a" style="font-size:{size}px;white-space:nowrap;animation:pop .3s {delay:.2f}s both">'
            f'{n} × {n + 1} × {n + 2} = <span class=mint>{p}</span></div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:82px;margin-top:40px">3 numbers in a row.<br>Multiply them.</div>'
        '<div class=big style="font-size:82px;margin-top:30px">Always divisible by <span class=mint>?</span></div>'
        '<div style="margin-top:40px">' + "".join(row(n, p, -0.3 + 0.5 * i, 76) for i, (n, p) in enumerate(PRODS[:3])) + '</div>')

QUESTION = ('<div style="font:700 62px/1.3 Inter">The product of any 3 consecutive positive integers must be divisible '
            'by which of the&nbsp;following?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">3 in a row, multiplied</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">6</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')


def tile(text, colour, delay, label, ink="#06142B"):
    return (f'<div class=a style="display:flex;flex-direction:column;align-items:center;gap:14px;animation:pop .35s {delay:.2f}s both">'
            f'<div style="width:220px;height:220px;border-radius:28px;background:{colour};color:{ink};'
            f'font:800 120px Montserrat;display:flex;align-items:center;justify-content:center">{text}</div>'
            f'<div class=mid style="font-size:44px">{label}</div></div>')


TRICK = ('<div class="mid a" style="animation:in .3s both">Any 3 in a row, like 7, 8, 9</div>'
         '<div style="display:flex;gap:40px;justify-content:center;margin-top:40px">'
         + tile("7", "#2a2a2a", 0.2, "&nbsp;", "#ddd")
         + tile("8", MINT, 0.8, "even")
         + tile("9", GOLD, 1.4, "× of 3") + '</div>'
         '<div class="big a" style="font-size:110px;margin-top:50px;white-space:nowrap;animation:pop .3s 2.2s both">2 × 3 = <span class=mint>6</span></div>'
         '<div class="mid a" style="margin-top:30px;animation:in .3s 2.9s both">One even. One multiple of 3. Every time.</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Test the smallest case</div>'
        + row(1, 6, 0.2, 110) +
        '<div class="big a" style="font-size:200px;margin-top:40px;animation:in .3s .8s both"><span style="position:relative">12'
        + strike(1.4, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s 1.8s both">6 is not divisible by 12</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Multiply any three numbers in a row. Which number always goes into the answer? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0), ("pop", 0.2), ("pop", 0.7)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, six.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.2),
    Beat("In any three in a row, one is even and one is a multiple of three. Two times three is six.", TRICK,
         sfx=[("pop", 0.2), ("pop", 0.8), ("pop", 1.4), ("ding", 2.2), ("pop", 2.9)], min_len=3.4),
    Beat("Twelve is the trap. One times two times three is only six.", TRAP,
         sfx=[("pop", 0.2), ("thump", 1.4), ("pop", 1.8)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "3 in a row,<br>multiplied:<br>always ÷ by?", 116)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=367, music_level=0.0)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
