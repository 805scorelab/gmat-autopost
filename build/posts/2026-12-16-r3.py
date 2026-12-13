"""Reel 2026-12-16-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: answer-first (the trick is on screen and spoken at frame 0, then the question that uses it) vs the 12:30
control (r1), which is question-first with the "5-second trick" chip. Everything else follows the same standard:
voiced af_heart, score v1, 10 s timer (ticks in the last 5 s), answer right after the timer, follow card.
Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: what is 31 x 29? (A) 869 (B) 891 (C) 899 (D) 900 (E) 901.
Answer C, verified in build/items/2026-12-16-r3.py.
Trick: two numbers the same distance from a round number: (30 + 1)(30 - 1) = 30^2 - 1^2 = 900 - 1 = 899.
Trap: D (900), squaring the middle and forgetting to subtract 1.
Difficulty: our estimate, easy to medium (short algebra, mental arithmetic).
Quality-log next step applied (15 Dec r3): no "divides" in spoken lines; frame 0 fully drawn (negative delays).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 13 Dec.
Usage: python3 posts/2026-12-16-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-16-r3"
CHOICES = [("A", "869"), ("B", "891"), ("C", "899"), ("D", "900"), ("E", "901")]
GOLD = "#ffd166"
assert 31 * 29 == 30 ** 2 - 1 == 899
assert all((m + d) * (m - d) == m * m - d * d for m in range(1, 200) for d in range(0, 50))


def line29_31(t0=0.0):
    """A number line 28 to 32 with 30 in the middle and the two factors 1 step either side."""
    ticks = "".join(
        f'<div style="position:absolute;left:{80 + 150 * k}px;top:60px;width:6px;height:40px;background:#888"></div>'
        f'<div style="position:absolute;left:{50 + 150 * k}px;top:112px;width:66px;text-align:center;font:800 46px Montserrat;'
        f'color:{GOLD if v == 30 else (MINT if v in (29, 31) else "#888")}">{v}</div>'
        for k, v in enumerate(range(28, 33)))
    arrows = (f'<div class=a style="position:absolute;left:{80 + 150 * 1}px;top:20px;width:150px;height:12px;'
              f'background:{MINT};border-radius:6px;animation:pop .4s {t0:.2f}s both"></div>'
              f'<div class=a style="position:absolute;left:{80 + 150 * 2}px;top:20px;width:150px;height:12px;'
              f'background:{MINT};border-radius:6px;animation:pop .4s {t0 + 0.3:.2f}s both"></div>'
              f'<div class=a style="position:absolute;left:{70 + 150 * 1}px;top:-50px;width:300px;text-align:center;white-space:nowrap;'
              f'font:800 40px Montserrat;color:{MINT};animation:in .3s {t0 + 0.6:.2f}s both">1 step each way</div>')
    return (f'<div style="position:relative;width:740px;height:180px;margin-top:60px">'
            f'<div style="position:absolute;left:60px;right:60px;top:78px;height:6px;background:#555"></div>'
            + ticks + arrows + '</div>')


TRICK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
         'Trick first</span>'
         '<div class=big style="font-size:84px;margin-top:34px;white-space:nowrap">(30 + 1)(30 − 1)</div>'
         '<div class=big style="font-size:84px;margin-top:20px;white-space:nowrap">'
         '= 30² − <span class=mint>1²</span></div>'
         + line29_31(-0.5)
         + '<div class="mid a" style="margin-top:30px;animation:in .3s 2.4s both">Square the middle,<br>minus the gap squared.</div>')

USE = ('<div class="mid a" style="animation:in .3s both">Now use it</div>'
       '<div class="big a" style="font-size:150px;margin-top:20px;animation:pop .4s .2s both">31 × 29</div>'
       + choice_list(CHOICES, font="800 92px Montserrat", gap=16))

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 31 × 29?</div>'
            '<div style="font:600 46px/1.3 Inter;margin-top:16px;color:' + GOLD + '">(30 + 1)(30 − 1)</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">31 × 29</div>'
          '<div class="big a" style="font-size:280px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">899</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')

STEP = ('<div class="mid a" style="animation:in .3s both">Middle 30, gap 1</div>'
        '<div class="big a" style="font-size:110px;white-space:nowrap;margin-top:40px;animation:pop .4s .4s both">30² = 900</div>'
        '<div class="big a" style="font-size:110px;white-space:nowrap;margin-top:30px;animation:pop .4s 1.4s both">1² = 1</div>'
        '<div class="big a" style="font-size:110px;white-space:nowrap;margin-top:30px;animation:pop .4s 2.4s both">'
        '900 − 1 = <span class=mint>899</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Forgot the gap</div>'
        '<div class="big a" style="font-size:220px;margin-top:30px;animation:in .3s .3s both"><span style="position:relative">900'
        + strike(1.0, 14) + '</span></div>'
        '<div class="big a" style="font-size:120px;margin-top:40px;animation:pop .4s 1.5s both">'
        f'<span style="color:{RED}">− 1</span> = <span class=mint>899</span></div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("The trick first. Two numbers the same distance from a round number? Square the middle, minus the gap squared.",
         TRICK, sfx=[("pop", 0.0), ("pop", 2.4)], min_len=4.0),
    Beat("Now use it. Thirty one times twenty nine. Pick your answer.", USE,
         sfx=[("pop", 0.2)] + [("pop", 0.6 + 0.18 * k) for k in range(5)], min_len=3.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, eight hundred ninety nine.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.2),
    Beat("Thirty squared is nine hundred. One squared is one. Nine hundred minus one is eight hundred ninety nine.", STEP,
         sfx=[("pop", 0.4), ("pop", 1.4), ("ding", 2.4)], min_len=3.2),
    Beat("Nine hundred is the trap. You still take away the one.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.5)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("paper", "GMAT Trick", "31 × 29<br>in your head", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=389)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
