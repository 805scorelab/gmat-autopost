"""Reel 2026-12-02-r1, series Shortcut: "at least one" by the complement. Quant. Voiced EMMA, score v1, v2 style.

Original question for 805 Score Lab: a fair coin is tossed 3 times. What is the probability of getting at least one
head? (A) 1/8 (B) 3/8 (C) 1/2 (D) 3/4 (E) 7/8. Answer E, verified in build/items/2026-12-02-r1.py.
Solve: 8 equally likely outcomes; only TTT has no head; P(none) = 1/8, so P(at least one) = 1 - 1/8 = 7/8.
Trap: B (3/8) is exactly one head.
Difficulty: our estimate, easy to medium.
Quality-log next steps applied (30-r1 and 1 Dec r2 rows: label "Pick one" vs spoken "Pick your answer"; 1 Dec r1:
give the hook visual more height): the label now reads "Pick your answer", and the hook is a short 2-line title over
large 180 px coins.
Usage: python3 posts/2026-12-02-r1.py
"""
import json
import sys
import pathlib
from fractions import Fraction as F
from itertools import product
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-02-r1"
CHOICES = [("A", "1/8"), ("B", "3/8"), ("C", "1/2"), ("D", "3/4"), ("E", "7/8")]
GOLD = "#ffd166"
BLUE = "#7aa7ff"
OUTS = ["".join(o) for o in product("HT", repeat=3)]
assert len(OUTS) == 8 and [o for o in OUTS if "H" not in o] == ["TTT"]
assert 1 - F(1, 2) ** 3 == F(7, 8) and F(sum(o.count("H") == 1 for o in OUTS), 8) == F(3, 8)

CSS = ('<style>@keyframes flip{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.1)}}'
       '@keyframes glow{0%,100%{box-shadow:0 0 0 0 rgba(255,107,107,.0)}50%{box-shadow:0 0 0 18px rgba(255,107,107,.35)}}'
       '</style>')


def coin(face, size=180, delay=0.0, spin=True, col=None):
    col = col or (GOLD if face == "H" else BLUE)
    anim = f"animation:flip 1.2s {delay:.2f}s ease-in-out infinite both" if spin else f"animation:pop .3s {delay:.2f}s both"
    return (f'<div class=a style="width:{size}px;height:{size}px;border-radius:50%;background:{col};color:#06142B;'
            f'display:flex;align-items:center;justify-content:center;font:800 {size * 0.5:.0f}px Montserrat;'
            f'border:{max(6, size // 20)}px solid #fff;{anim}">{face}</div>')


def outcome(o, delay, size=86, dim=False, hot=False):
    cells = "".join(coin(c, size, spin=False, delay=delay) for c in o)
    style = (f"border:6px solid {RED};animation:glow 1.2s {delay + 0.6:.2f}s infinite both;" if hot
             else "border:6px solid transparent;")
    return (f'<div class=a style="display:flex;gap:10px;padding:10px;border-radius:26px;{style}'
            f'opacity:{.35 if dim else 1}">{cells}</div>')


def grid(start=0.3, step=0.25, hot=None, dim_others=False):
    rows = "".join(outcome(o, start + i * step, dim=dim_others and o != hot, hot=o == hot) for i, o in enumerate(OUTS))
    return f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px 30px;margin-top:30px">{rows}</div>'


def two_col(choices, font="800 64px Montserrat"):
    cells = "".join(f'<div style="font:{font}">({k}) {v}</div>' for k, v in choices)
    return f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 60px;margin-top:22px">{cells}</div>'


HOOK = (CSS + '<div class=big style="font-size:104px">3 coin tosses.<br>At least one <span class=mint>H</span>?</div>'
        '<div style="display:flex;gap:40px;margin-top:90px">' + coin("H", 200) + coin("T", 200, 0.4)
        + coin("H", 200, 0.8) + '</div>')

QUESTION = ('<div style="font:700 56px/1.3 Inter">A fair coin is tossed 3 times. What is the probability of '
            'at least one head?</div>' + two_col(CHOICES))

beats = [
    Beat("Toss a fair coin three times. What is the chance of at least one head?", HOOK, sfx=[("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=2.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6), think=10),
    Beat("The trap is answer B. Three out of eight is the chance of exactly one head, not at least one.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span style="color:#ff6b6b">B</span></div>'
         '<div style="font:800 120px Montserrat;margin-top:60px"><span style="position:relative">3/8'
         + strike(1.8, 12) + '</span></div>'
         '<div class="mid a" style="margin-top:50px;font-size:66px;animation:in .4s 2.4s both">'
         f'= <span style="color:{GOLD}">exactly</span> one head</div>', sfx=[("thump", 1.8), ("pop", 2.4)]),
    Beat("List every result. There are eight, all equally likely.",
         CSS + '<div class="mid a" style="font-size:70px;animation:in .4s both">All results: <span class=mint>8</span></div>'
         + grid(), sfx=[("pop", 0.3), ("pop", 1.3), ("ding", 2.3)]),
    Beat("Only one has no head at all. Tails, tails, tails.",
         CSS + '<div class="mid a" style="font-size:70px;animation:in .4s both">No head: just <span style="color:#ff6b6b">1</span></div>'
         + grid(0.0, 0.0, hot="TTT", dim_others=True), sfx=[("thump", 0.8)]),
    Beat("So the chance of no head is one in eight.",
         '<div class="big a" style="font-size:120px;animation:in .4s both">P(no head)</div>'
         '<div class="big a" style="font-size:200px;margin-top:40px;color:#ff6b6b;animation:pop .4s .8s both">1/8</div>'
         '<div style="display:flex;gap:16px;margin-top:50px">' + coin("T", 120, 1.2, False) + coin("T", 120, 1.4, False)
         + coin("T", 120, 1.6, False) + '</div>', sfx=[("pop", 0.8), ("pop", 1.6)]),
    Beat("Everything else has a head. One minus one in eight leaves seven out of eight. So it is answer E.",
         '<div class="big a" style="font-size:120px;animation:in .4s both">1 − <span style="color:#ff6b6b">1/8</span></div>'
         '<div class="big a" style="font-size:150px;margin-top:30px;animation:pop .4s 2.4s both">= <span class=mint>7/8</span></div>'
         '<div class=a style="margin-top:60px;animation:in .4s 3.4s both">' + bubbles("E") + '</div>',
         sfx=[("pop", 2.4), ("ding", 3.4)]),
    Beat("Shortcut. At least one equals one minus none.",
         '<div class="mid a" style="animation:in .4s both">Shortcut</div>'
         '<div class="big a" style="font-size:110px;margin-top:50px;animation:pop .5s .8s both">'
         'P(at least 1)<br>= 1 − P(none)</div>'
         '<div class="mid a" style="font-size:66px;margin-top:50px;color:#ccc;animation:in .4s 2.2s both">'
         '1 − 1/8 = <span class=mint>7/8</span></div>', sfx=[("pop", 0.8), ("ding", 2.2)]),
    Beat("Follow for a new question every day.", follow_card("E"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "Shortcut", "At least one?<br>Flip it.", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=167)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
