"""Reel 2026-12-13-r1, series GMAT Trick: how many two-digit numbers have digits that add up to 9? Quant (digit
patterns, counting; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the
4 Dec retention rules.

Original question for 805 Score Lab: how many two-digit numbers have digits that add up to 9?
(A) 7 (B) 8 (C) 9 (D) 10 (E) 18.
Answer C, verified in build/items/2026-12-13-r1.py (brute force over 10 to 99).
Trick: the tens digit can be 1 to 9, and each choice forces the units digit (9 minus it): 9 numbers, 18 to 90.
Trap: D (10), counting 09, which is not a two-digit number.
Difficulty: our estimate, easy.
Quality-log next steps applied: hook fully on screen at frame 0 (11 Dec r1); widths 840 px or less (11 Dec r3);
a moving element in every solve beat (11 Dec r2); short hook so the Reel lands near 35 s (12 Dec r1).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-13-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-13-r1"
CHOICES = [("A", "7"), ("B", "8"), ("C", "9"), ("D", "10"), ("E", "18")]
GOLD = "#ffd166"
NUMS = [n for n in range(10, 100) if sum(map(int, str(n))) == 9]
assert NUMS == [18, 27, 36, 45, 54, 63, 72, 81, 90] and len(NUMS) == 9


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:12px 26px;border-radius:22px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:100px;margin-top:50px">2-digit numbers,</div>'
        '<div class=big style="font-size:100px;margin-top:10px">digits add to <span class=mint>9</span>?</div>'
        '<div style="display:flex;gap:40px;margin-top:50px;font:800 96px Montserrat">'
        f'<div>3<span style="color:{GOLD}">+</span>6 <span class=mint>✓</span></div>'
        f'<div>4<span style="color:{GOLD}">+</span>5 <span class=mint>✓</span></div></div>'
        '<div class=mid style="margin-top:40px">How many? No listing.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many two-digit numbers have digits that add up to 9?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">2-digit numbers, digit sum 9</div>'
          '<div class="big a" style="font-size:300px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">9</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("C")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Pick the tens digit: 1 to 9</div>'
         '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:50px;width:780px">'
         + "".join(chip(f'{n // 10}<span style="opacity:.55">{n % 10}</span>', MINT, 0.2 + 0.22 * i, 90)
                   for i, n in enumerate(NUMS)) + '</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.4s both">The ones digit is <span class=mint>forced</span>.</div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">18, 27, 36 ... 90</div>'
         '<div class="big a" style="font-size:120px;margin-top:50px;animation:pop .3s .3s both">9 choices</div>'
         '<div class="big a" style="font-size:120px;margin-top:20px;animation:pop .3s .9s both">= <span class=mint>9</span> numbers</div>'
         '<div class="mid a" style="margin-top:50px;animation:in .3s 1.6s both">Each one is a multiple of 9.</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Counting 09 too</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">10'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">09 is just 9: one digit</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("How many two digit numbers have a digit sum of nine? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, nine.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("The tens digit can be anything from one to nine. The ones digit is then forced.", STEP1,
         sfx=[("pop", 0.2 + 0.22 * i) for i in range(9)] + [("ding", 2.4)], min_len=3.0),
    Beat("Eighteen, twenty seven, all the way up to ninety. Nine of them.", STEP2,
         sfx=[("pop", 0.3), ("pop", 0.9), ("ding", 1.6)], min_len=2.6),
    Beat("Ten is the trap. It also counts nine on its own, a one digit number.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "Digits add to 9:<br>how many?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=331)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
