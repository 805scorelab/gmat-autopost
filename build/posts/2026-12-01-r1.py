"""Reel 2026-12-01-r1, series Shortcut: the sum of the integers from 1 to 50 by pairing. Quant. Voiced, score v1,
v2 style.

Original question for 805 Score Lab: what is the sum of the integers from 1 to 50, inclusive?
(A) 1,225 (B) 1,250 (C) 1,275 (D) 2,500 (E) 2,550. Answer C, verified in build/items/2026-12-01-r1.py.
Solve: pair 1 + 50, 2 + 49, ..., 25 + 26: 25 pairs, each 51, so 25 x 51 = 1,275.
Trap: E (2,550) = 50 x 51, forgetting to halve (every number used twice).
Difficulty: our estimate, easy to medium.
Quality-log next step applied (30-r1 row: true peak on the -1.5 gate from a dense pop run): the pair rows pop with
sfx only on every fifth row, not on each one.
Rebuilt 29 Nov 2026: narrator EMMA (bf_emma) and 10 s solving time (owner, 28 Nov).
Usage: python3 posts/2026-12-01-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-01-r1"
CHOICES = [("A", "1,225"), ("B", "1,250"), ("C", "1,275"), ("D", "2,500"), ("E", "2,550")]
GOLD = "#ffd166"
BLUE = "#7aa7ff"
PAIRS = [(k, 51 - k) for k in range(1, 26)]
assert len(PAIRS) == 25 and all(a + b == 51 for a, b in PAIRS) and 25 * 51 == 1275 == sum(range(1, 51))
assert 50 * 51 == 2550


def strip(lit_from=None, cell=74, gap=6, sweep=True):
    """1 to 50 in a 10 x 5 grid; a soft highlight sweeps the rows (frame-0 motion)."""
    css = '<style>@keyframes sw{0%{top:0%}100%{top:80%}}</style>'
    cells = "".join(f'<div style="width:{cell}px;height:{cell}px;border-radius:14px;background:#232323;color:#ddd;'
                    f'display:flex;align-items:center;justify-content:center;font:700 30px Inter">{n}</div>'
                    for n in range(1, 51))
    sw = ('<div class=a style="position:absolute;left:0;right:0;height:20%;border-radius:20px;'
          'background:rgba(191,251,209,.20);animation:sw 2.4s linear infinite both"></div>') if sweep else ""
    return (css + f'<div style="position:relative;overflow:hidden;display:grid;grid-template-columns:repeat(10,{cell}px);'
            f'gap:{gap}px">{cells}{sw}</div>')


def pair_rows(rows, start, step, size=50):
    out = ""
    for i, (a, b) in enumerate(rows):
        d = start + i * step
        out += (f'<div class=a style="display:flex;align-items:center;gap:20px;font:800 {size}px Montserrat;'
                f'margin-top:10px;animation:pop .3s {d:.2f}s both"><span style="width:{size * 1.5:.0f}px;text-align:right">{a}</span>'
                f'<span style="color:#999">+</span><span style="width:{size * 1.5:.0f}px;color:{BLUE}">{b}</span>'
                f'<span style="color:#999">=</span><span class=mint>51</span></div>')
    return out


def counter(vals, start, step, color=MINT, size=110):
    spans = ""
    for i, v in enumerate(vals):
        last = i == len(vals) - 1
        anim = (f"animation:show {step:.2f}s {start + i * step:.2f}s both" if not last
                else f"animation:pop .35s {start + i * step:.2f}s both")
        spans += f'<span class=a style="position:absolute;left:0;{anim}">{v}</span>'
    return ('<style>@keyframes show{0%{opacity:0}1%,99%{opacity:1}100%{opacity:0}}</style>'
            f'<span style="position:relative;display:inline-block;width:150px;height:{size + 10}px;color:{color};'
            f'font:800 {size}px Montserrat">{spans}</span>')


def two_col(choices, font="800 64px Montserrat"):
    cells = "".join(f'<div style="font:{font}">({k}) {v}</div>' for k, v in choices)
    return f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 60px;margin-top:22px">{cells}</div>'


HOOK = ('<div class=big style="font-size:96px">1 + 2 + 3<br>+ ... + 50<br>= <span class=mint>?</span></div>'
        '<div style="margin-top:40px">' + strip() + '</div>')

QUESTION = ('<div style="font:700 56px/1.3 Inter">What is the sum of the integers from 1 to 50, inclusive?</div>'
            + two_col(CHOICES))

FIRST = PAIRS[:3]
LAST = PAIRS[-2:]

beats = [
    Beat("Add every whole number from one to fifty. What do you get?", HOOK, sfx=[("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick one</div>'
         + choice_list(CHOICES, font="800 92px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=2.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6), think=10),
    Beat("No need to add them all. Pair first and last. One plus fifty is fifty-one.",
         '<div class=mid style="font-size:64px">Pair the ends</div>'
         '<div style="margin-top:30px">' + pair_rows(PAIRS[:1], 1.2, 0.5, size=96) + '</div>'
         '<div style="margin-top:40px;font:700 46px Inter;color:#999">first + last</div>',
         sfx=[("pop", 1.2), ("ding", 2.6)]),
    Beat("Two plus forty-nine is fifty-one too. And three plus forty-eight. Each pair adds up to fifty-one.",
         '<div class=mid style="font-size:64px">Same total every time</div>'
         '<div style="margin-top:20px">' + pair_rows(FIRST, 0.3, 0.9, size=76)
         + '<div class=a style="font:800 76px Montserrat;color:#999;margin:10px 0 0 120px;animation:in .3s 3.0s both">'
         '...</div>' + pair_rows(LAST, 3.4, 0.5, size=76) + '</div>',
         sfx=[("pop", 0.3), ("pop", 1.2), ("pop", 2.1), ("ding", 3.9)]),
    Beat("Fifty numbers make twenty-five pairs.",
         '<div style="display:flex;align-items:baseline;gap:24px"><span class=mid style="font-size:72px">Pairs:</span>'
         + counter([5, 10, 15, 20, 25], 0.4, 0.35) + '</div>'
         '<div style="display:grid;grid-template-columns:repeat(5,150px);gap:18px;margin-top:40px">'
         + "".join(f'<div class=a style="height:70px;border-radius:35px;background:{MINT};color:#06142B;display:flex;'
                   f'align-items:center;justify-content:center;font:800 34px Montserrat;'
                   f'animation:pop .3s {0.4 + i * 0.07:.2f}s both">51</div>' for i in range(25)) + '</div>',
         sfx=[("pop", 0.4), ("ding", 2.2)]),
    Beat("Twenty-five times fifty-one is one thousand two hundred seventy-five. So it is answer C.",
         '<div class="big a" style="font-size:112px;animation:in .4s both"><span class=mint>25</span> × '
         f'<span style="color:{BLUE}">51</span></div>'
         '<div class="big a" style="font-size:112px;margin-top:20px;animation:in .4s 1.4s both">= '
         '<span class=mint>1,275</span></div>'
         '<div class=a style="margin-top:60px;animation:in .4s 2.6s both">' + bubbles("C") + '</div>',
         sfx=[("pop", 1.4), ("ding", 2.6)]),
    Beat("The trap is answer E. Fifty times fifty-one uses every number twice, so cut it in half.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span class=mint>E</span></div>'
         '<div style="font:800 110px Montserrat;margin-top:60px"><span style="position:relative">50 × 51 = 2,550'
         + strike(1.6, 12) + '</span></div>'
         f'<div class="mid a" style="margin-top:50px;font-size:70px;animation:in .4s 2.6s both">'
         f'<span style="color:{GOLD}">÷ 2</span> = 1,275</div>', sfx=[("thump", 1.6), ("pop", 2.6)]),
    Beat("Shortcut. The sum from one to n is n times n plus one, over two.",
         '<div class="mid a" style="animation:in .4s both">Shortcut</div>'
         '<div class="big a" style="font-size:116px;margin-top:50px;animation:pop .5s .8s both">'
         'n(n + 1) ÷ 2</div>'
         f'<div class="mid a" style="font-size:66px;margin-top:50px;color:#ccc;animation:in .4s 2.2s both">'
         f'50 × 51 ÷ 2 = <span class=mint>1,275</span></div>', sfx=[("pop", 0.8), ("ding", 2.2)]),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "Shortcut", "1 + 2 + ... + 50<br>in 5 seconds", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=157)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
