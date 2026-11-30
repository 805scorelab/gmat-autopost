"""Reel 2026-12-03-r1, series Trap Answer: two-digit numbers whose digits add up to 5. Quant. Voiced EMMA, score v1,
v2 style.

Original question for 805 Score Lab: how many two-digit numbers have digits that add up to 5?
(A) 3 (B) 4 (C) 5 (D) 6 (E) 10. Answer C, verified in build/items/2026-12-03-r1.py.
Solve: the tens digit runs from 1 to 5 and fixes the units digit: 14, 23, 32, 41, 50.
Trap: B (4) forgets 50; D (6) adds 05, which is not two-digit.
Difficulty: our estimate, easy.
Quality-log next step applied (2 Dec r1: the 86 px outcome coins were small, use fewer, larger pieces): the solve
uses 5 large 150 px number tiles in one column instead of a dense grid.
Usage: python3 posts/2026-12-03-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-03-r1"
CHOICES = [("A", "3"), ("B", "4"), ("C", "5"), ("D", "6"), ("E", "10")]
GOLD = "#ffd166"
NUMS = [n for n in range(10, 100) if n // 10 + n % 10 == 5]
assert NUMS == [14, 23, 32, 41, 50]


def tile(d, size=150, delay=0.0, col="#fff", bg="#1d1d1d", border=MINT):
    return (f'<div class=a style="width:{size}px;height:{int(size * 1.15)}px;border-radius:24px;background:{bg};'
            f'border:6px solid {border};color:{col};display:flex;align-items:center;justify-content:center;'
            f'font:800 {int(size * .62)}px Montserrat;animation:pop .35s {delay:.2f}s both">{d}</div>')


def row(n, delay, hot=False, dim=False):
    t, u = divmod(n, 10)
    b = GOLD if hot else MINT
    return (f'<div style="display:flex;align-items:center;gap:22px;opacity:{.35 if dim else 1}">'
            + tile(t, 120, delay, border=b) + tile(u, 120, delay + .15, border=b)
            + f'<div class=a style="font:800 64px Montserrat;color:#999;animation:in .3s {delay + .3:.2f}s both">'
              f'{t} + {u} = <span class=mint>5</span></div></div>')


def rows(start=0.3, step=0.45, hot=None, dim_others=False):
    return ('<div style="display:flex;flex-direction:column;gap:18px;margin-top:30px">'
            + "".join(row(n, start + i * step, hot=n == hot, dim=dim_others and n != hot) for i, n in enumerate(NUMS))
            + '</div>')


def two_col(choices, font="800 64px Montserrat"):
    cells = "".join(f'<div style="font:{font}">({k}) {v}</div>' for k, v in choices)
    return f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 60px;margin-top:22px">{cells}</div>'


HOOK = ('<div class=big style="font-size:100px">Two digits.<br>They add up to <span class=mint>5</span>.<br>How many?</div>'
        '<div style="display:flex;gap:30px;margin-top:80px;align-items:center">' + tile("?", 200) + tile("?", 200, .3)
        + '<div style="font:800 110px Montserrat;margin-left:20px">= <span class=mint>5</span></div></div>')

QUESTION = ('<div style="font:700 56px/1.3 Inter">How many two-digit numbers have digits that add up to 5?</div>'
            + two_col(CHOICES))

beats = [
    Beat("How many two-digit numbers have a digit sum of five?", HOOK, sfx=[("pop", 0.0), ("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=2.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6), think=10),
    Beat("The trap is answer B. It forgets that the last digit can be zero.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span style="color:#ff6b6b">B</span></div>'
         '<div style="font:800 150px Montserrat;margin-top:60px"><span style="position:relative">4'
         + strike(1.6, 12) + '</span></div>'
         '<div style="display:flex;gap:22px;margin-top:50px;align-items:center">' + tile(5, 150, 2.2, border=GOLD)
         + tile(0, 150, 2.4, border=GOLD) + '<div class="mid a" style="font-size:66px;margin-left:20px;'
         'animation:in .4s 2.6s both">forgotten</div></div>', sfx=[("thump", 1.6), ("pop", 2.2), ("pop", 2.4)]),
    Beat("Start with the tens digit. It can be one, two, three, four or five.",
         '<div class="mid a" style="font-size:70px;animation:in .4s both">Tens digit</div>'
         '<div style="display:flex;gap:22px;margin-top:50px">'
         + "".join(tile(t, 150, 0.6 + 0.4 * i) for i, t in enumerate(range(1, 6))) + '</div>'
         '<div class="mid a" style="font-size:60px;margin-top:60px;color:#999;animation:in .4s 2.8s both">'
         'not 0: then it is not two-digit</div>',
         sfx=[("pop", 0.6 + 0.4 * i) for i in range(5)]),
    Beat("Each one fixes the last digit. Fourteen, twenty three, thirty two, forty one, fifty.",
         '<div class="mid a" style="font-size:70px;animation:in .4s both">Units = 5 − tens</div>' + rows(),
         sfx=[("pop", 0.3 + 0.45 * i) for i in range(5)] + [("ding", 2.8)]),
    Beat("Fifty counts as well, since zero is fine as the last digit. The total is five. So it is answer C.",
         '<div class="mid a" style="font-size:70px;animation:in .4s both">Count them: <span class=mint>5</span></div>'
         + rows(0.0, 0.0, hot=50, dim_others=True)
         + '<div class=a style="margin-top:40px;animation:in .4s 3.6s both">' + bubbles("C") + '</div>',
         sfx=[("pop", 0.8), ("ding", 3.6)]),
    Beat("Shortcut. Count the tens digit from one up to the sum.",
         '<div class="mid a" style="animation:in .4s both">Shortcut</div>'
         '<div class="big a" style="font-size:100px;margin-top:50px;animation:pop .5s .8s both">'
         'Digit sum <span class=mint>s</span> (up to 9)<br>= <span class=mint>s</span> numbers</div>'
         '<div class="mid a" style="font-size:66px;margin-top:50px;color:#ccc;animation:in .4s 2.2s both">'
         'tens digit 1, 2, ... s</div>', sfx=[("pop", 0.8), ("ding", 2.2)]),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]
for s in range(1, 10):                                 # the shortcut holds for digit sums 1 to 9
    assert sum(1 for n in range(10, 100) if n // 10 + n % 10 == s) == s

COVER = cover("paper", "Trap Answer", "Digits add<br>up to 5.<br>How many?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=179)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
