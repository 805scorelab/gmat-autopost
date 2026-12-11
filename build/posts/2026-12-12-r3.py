"""Reel 2026-12-12-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec): how many
integers from 1 to 100 are divisible by 3 or 5. Quant (counting, number properties; weekly review 7 Dec favours these).
Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules.
EXPERIMENT (docs/daily/experiments.md, 12 Dec): variable = LENGTH. Control 2026-12-12-r1 runs 40.7 s; this test is cut
to about 25 s. Everything else follows the standard and r1: question-first hook with the "5-second trick" chip and
the picture at frame 0, "Pick your answer.", think_scene 10 s with "You have ten seconds. Go.", the answer right after
the timer, the trick, follow card. The trick is one beat (rule: 2 or 3 quick beats, shortened because length is the
variable) and the trap line is folded into it. Rebuilt 11 Dec by the Reels task: the 10 Dec buffer build tested a
trap-first hook, a repeat of 11 Dec r3's untested hook variable, and ran 43 s.

Original question for 805 Score Lab: how many integers from 1 to 100 are divisible by 3 or 5?
(A) 40 (B) 47 (C) 50 (D) 53 (E) 60.
Answer B, verified in build/items/2026-12-12-r3.py (brute force over 1 to 100).
Trick: 33 multiples of 3, 20 multiples of 5, 6 multiples of 15 counted in both: 33 + 20 - 6 = 47.
Trap: D (53), adding 33 + 20 and counting the multiples of 15 twice.
Difficulty: our estimate, medium.
Quality-log next step applied: the solve cut to one beat when the hook already shows the picture (12 Dec r3).
Early follow line in the solving note (VP, 2 Dec test).
Usage: python3 posts/2026-12-12-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-12-r3"
CHOICES = [("A", "40"), ("B", "47"), ("C", "50"), ("D", "53"), ("E", "60")]
GOLD = "#ffd166"
M3, M5, M15 = 100 // 3, 100 // 5, 100 // 15
assert (M3, M5, M15) == (33, 20, 6) and M3 + M5 - M15 == 47
assert sum(1 for n in range(1, 101) if n % 3 == 0 or n % 5 == 0) == 47


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:14px 30px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


def grid(cell=76, gap=6, anim=False):
    out = []
    for n in range(1, 101):
        c = RED if n % 15 == 0 else MINT if n % 3 == 0 else GOLD if n % 5 == 0 else "#1e1e1e"
        ink = "#06142B" if c != "#1e1e1e" else "#666"
        st = f"animation:pop .3s {0.02 * n:.2f}s both;" if anim else ""
        out.append(f'<div class=a style="{st}width:{cell}px;height:{cell}px;border-radius:12px;background:{c};color:{ink};'
                   f'font:800 30px Montserrat;display:flex;align-items:center;justify-content:center">{n}</div>')
    return (f'<div style="display:grid;grid-template-columns:repeat(10,{cell}px);gap:{gap}px">' + "".join(out) + '</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:72px;margin-top:30px">1 to 100.<br>Divisible by <span class=mint>3</span> or '
        '<span style="color:' + GOLD + '">5</span>?</div>'
        '<div style="margin-top:30px">' + grid(66, 6) + '</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many integers from 1 to 100 are divisible by 3&nbsp;or&nbsp;5?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Divisible by 3 or 5, from 1 to 100</div>'
          '<div class="big a" style="font-size:280px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">47</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')

TRICK = ('<div style="display:flex;align-items:center;gap:24px">'
         + chip("100 ÷ 3", MINT, 0.1, 76) + '<div class="big a" style="font-size:96px;animation:pop .3s .6s both">→ 33</div></div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:30px">'
         + chip("100 ÷ 5", GOLD, 1.2, 76) + '<div class="big a" style="font-size:96px;animation:pop .3s 1.7s both">→ 20</div></div>'
         '<div style="display:flex;align-items:center;gap:24px;margin-top:30px">'
         + chip("15s twice", RED, 2.3, 76) + '<div class="big a" style="font-size:96px;animation:pop .3s 2.8s both">→ 6</div></div>'
         '<div class="big a" style="font-size:86px;white-space:nowrap;margin-top:50px;animation:pop .4s 3.5s both">33 + 20 − 6 = <span class=mint>47</span></div>'
         f'<div class="mid a" style="margin-top:30px;color:{RED};animation:in .3s 4.3s both">53 counts them twice</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("One to one hundred. How many divide by three or five? Five second trick.", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, forty seven.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.0),
    Beat("Thirty three for three, twenty for five, minus six counted twice. Forty seven.", TRICK,
         sfx=[("pop", t) for t in (0.1, 0.6, 1.2, 1.7, 2.3, 2.8)] + [("ding", 3.5), ("pop", 4.3)], min_len=4.6),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.0),
]

COVER = cover("mint", "GMAT Trick", "1 to 100:<br>divisible by<br>3 or 5?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=313)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
