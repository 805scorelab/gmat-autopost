"""Reel 2026-12-04-r1, series Trap Answer: how many positive factors does 36 have? Quant. Voiced EMMA, score v1,
v2 style.

Original question for 805 Score Lab: how many positive factors does 36 have?
(A) 4 (B) 6 (C) 8 (D) 9 (E) 10. Answer D, verified in build/items/2026-12-04-r1.py.
Solve: factor pairs 1 x 36, 2 x 18, 3 x 12, 4 x 9, 6 x 6. Four pairs give 8 factors, and 6 x 6 adds just one: 9.
Trap: E (10), five pairs times 2 counts 6 twice. A, B, C miss factors.
Shortcut: a perfect square has an odd number of factors (its middle pair is one number).
Difficulty: our estimate, easy to medium.
Quality-log next step applied (3 Dec r1: hook title wrapped "5." onto its own line): the hook title is 2 short lines
at 104 px that fit the width.
Usage: python3 posts/2026-12-04-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-04-r1"
CHOICES = [("A", "4"), ("B", "6"), ("C", "8"), ("D", "9"), ("E", "10")]
GOLD = "#ffd166"
PAIRS = [(a, 36 // a) for a in range(1, 7) if 36 % a == 0]
assert PAIRS == [(1, 36), (2, 18), (3, 12), (4, 9), (6, 6)]
assert len({x for p in PAIRS for x in p}) == 9


def tile(v, size=130, delay=0.0, border=MINT, extra=""):
    return (f'<div class=a style="width:{int(size * 1.35)}px;height:{size}px;border-radius:24px;background:#1d1d1d;'
            f'border:6px solid {border};display:flex;align-items:center;justify-content:center;'
            f'font:800 {int(size * .55)}px Montserrat;animation:pop .35s {delay:.2f}s both;{extra}">{v}</div>')


def pair_row(a, b, delay, hot=False, fade_b=None):
    bord = GOLD if hot else MINT
    fb = f"animation:pop .35s {delay + .2:.2f}s both, fadeo .6s {fade_b:.2f}s forwards" if fade_b else ""
    right = (f'<div class=a style="width:175px;height:130px;border-radius:24px;background:#1d1d1d;border:6px solid {bord};'
             f'display:flex;align-items:center;justify-content:center;font:800 72px Montserrat;{fb or f"animation:pop .35s {delay + .2:.2f}s both"}">{b}</div>')
    return (f'<div style="display:flex;align-items:center;gap:26px">{tile(a, 130, delay, bord)}'
            f'<div class=a style="font:800 64px Montserrat;color:#999;animation:in .3s {delay + .1:.2f}s both">×</div>'
            f'{right}</div>')


def pairs(start=0.4, step=1.1, fade=None):
    return ('<style>@keyframes fadeo{to{opacity:.15}}</style>'
            '<div style="display:flex;flex-direction:column;gap:18px;margin-top:30px">'
            + "".join(pair_row(a, b, start + i * step, hot=a == b, fade_b=fade if a == b else None)
                      for i, (a, b) in enumerate(PAIRS)) + '</div>')


def dots(n=36, cols=6, size=46, delay=0.3, step=0.025):
    cells = "".join(f'<div class=a style="width:{size}px;height:{size}px;border-radius:50%;background:{MINT};'
                    f'animation:pop .25s {delay + i * step:.2f}s both"></div>' for i in range(n))
    return f'<div style="display:grid;grid-template-columns:repeat({cols},{size}px);gap:14px">{cells}</div>'


def two_col(choices, font="800 64px Montserrat"):
    cells = "".join(f'<div style="font:{font}">({k}) {v}</div>' for k, v in choices)
    return f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 60px;margin-top:22px">{cells}</div>'


HOOK = ('<div class=big style="font-size:104px">Factors of <span class=mint>36</span>.<br>How many?</div>'
        f'<div style="margin-top:70px">{dots()}</div>')

QUESTION = ('<div style="font:700 60px/1.3 Inter">How many positive factors does 36 have?</div>' + two_col(CHOICES))

TRAP = ('<div class="big a" style="animation:in .4s both"><span style="position:relative">10' + strike(0.8, 14)
        + '</span> is the trap</div><div style="margin-top:70px;display:flex;gap:26px;align-items:center">'
        + tile(6, 160, 1.2, GOLD) + '<div style="font:800 80px Montserrat;color:#999">×</div>'
        + tile(6, 160, 1.5, GOLD, "") + '</div>'
        '<div class="mid a" style="margin-top:50px;animation:in .4s 2.0s both">Same number.<br>'
        f'<span style="color:{RED}">Counted twice.</span></div>')

ANSWER = ('<div class="mid a" style="animation:in .4s both">4 pairs → <span class=mint>8</span></div>'
          '<div class="mid a" style="margin-top:20px;animation:in .4s 1.4s both">+ the lone 6 → '
          '<span class=mint>9</span></div>'
          '<div style="margin-top:40px;display:flex;flex-wrap:wrap;gap:14px;max-width:900px">'
          + "".join(f'<div class=a style="padding:14px 24px;border-radius:20px;background:{MINT};color:#06142B;'
                    f'font:800 56px Montserrat;animation:pop .3s {2.2 + i * .2:.2f}s both">{v}</div>'
                    for i, v in enumerate([1, 2, 3, 4, 6, 9, 12, 18, 36]))
          + f'</div><div style="margin-top:50px">{bubbles("D")}</div>')

SQUARE = ('<div class="mid mint a" style="animation:in .4s both">Shortcut</div>'
          '<div style="display:flex;gap:50px;align-items:center;margin-top:40px">'
          + dots(36, 6, 40, 0.6, 0.02)
          + '<div class="big a" style="font-size:110px;animation:pop .4s 1.6s both">6 × 6</div></div>'
          '<div class="mid a" style="margin-top:60px;animation:in .4s 2.6s both">Perfect square →<br>'
          '<span class=mint>odd</span> count of factors</div>')

beats = [
    Beat("How many positive factors does thirty-six have?", HOOK, sfx=[("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=26),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6), think=10),
    Beat("Ten is the trap. It counts the six twice.", TRAP, sfx=[("thump", 0.8), ("pop", 1.2), ("pop", 1.5)],
         min_len=3.4),
    Beat("List the pairs. One and thirty-six. Two and eighteen. Three and twelve. Four and nine. Six and six.",
         '<div class="mid mint a" style="animation:in .4s both">List the pairs</div>' + pairs(0.6, 1.1),
         sfx=[("pop", 0.6 + i * 1.1) for i in range(5)]),
    Beat("Four full pairs give eight. Add the lone six to get nine. So it is answer D.", ANSWER,
         sfx=[("pop", 0.2), ("pop", 1.4), ("ding", 4.2)]),
    Beat("Shortcut. Every perfect square has an odd count, because its middle pair is one number.", SQUARE,
         sfx=[("pop", 0.6), ("pop", 1.6), ("ding", 2.6)]),
    Beat("Follow for a new question every day.", follow_card("D"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "Trap Answer", "Factors of 36.<br>Not 10.", 118)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=191)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
