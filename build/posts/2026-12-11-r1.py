"""Reel 2026-12-11-r1, series GMAT Trick: three-digit numbers made only of odd digits. Quant (counting, digits;
weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules
(25 to 40 s; question and promise at frame 0; answer right after the timer, then the trick in quick beats; the trap
in one line).

Original question for 805 Score Lab: how many three-digit numbers have only odd digits?
(A) 100 (B) 125 (C) 225 (D) 450 (E) 500.
Answer B, verified in build/items/2026-12-11-r1.py (brute force over 100 to 999).
Trick: each of the 3 places can be 1, 3, 5, 7 or 9 (no zero problem, 0 is even): 5 x 5 x 5 = 125.
Trap: D (450), the count of odd three-digit numbers (only the last digit has to be odd).
Difficulty: our estimate, easy to medium.
Quality-log next step applied (10 Dec r1: start the answer number at 0 s of the answer beat): the big 125 has no
delay. Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 8 Dec.
Usage: python3 posts/2026-12-11-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-11-r1"
CHOICES = [("A", "100"), ("B", "125"), ("C", "225"), ("D", "450"), ("E", "500")]
GOLD = "#ffd166"
assert 5 ** 3 == 125 and sum(1 for n in range(100, 1000) if all(int(c) % 2 for c in str(n))) == 125
assert sum(1 for n in range(100, 1000) if n % 2) == 450


def chip(text, colour, delay, size=72, anim="pop"):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:{anim} .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


def ex(num, ok, delay):
    mark = f'<span style="color:{MINT}">✓</span>' if ok else f'<span style="color:{RED}">✗</span>'
    return (f'<div class="big a" style="font-size:96px;animation:pop .35s {delay:.2f}s both">{num} {mark}</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:104px;margin-top:50px">3-digit numbers,</div>'
        '<div class=big style="font-size:104px;margin-top:10px"><span class=mint>only odd</span> digits?</div>'
        '<div style="display:flex;gap:50px;margin-top:50px">' + ex(135, True, 0.0) + ex(731, True, 0.0)
        + ex(120, False, 0.0) + '</div>'
        '<div class=mid style="margin-top:40px">How many? No listing.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many three-digit numbers have only odd digits?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">3-digit numbers, only odd digits</div>'
          '<div class="big a" style="font-size:260px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">125</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')


def slot(delay):
    digits = "".join(f'<div class=a style="font:800 54px Montserrat;color:#06142B;background:{MINT};border-radius:14px;'
                     f'padding:6px 0;text-align:center;animation:pop .3s {delay + 0.12 * i:.2f}s both">{d}</div>'
                     for i, d in enumerate("13579"))
    return (f'<div style="display:grid;gap:10px;width:150px">{digits}</div>')


STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Each place: 1, 3, 5, 7 or 9</div>'
         '<div style="display:flex;gap:70px;margin-top:50px">' + slot(0.3) + slot(0.9) + slot(1.5) + '</div>'
         '<div style="display:flex;gap:70px;margin-top:30px">'
         + "".join(f'<div class="big a" style="width:150px;text-align:center;font-size:90px;animation:pop .3s '
                   f'{d:.2f}s both">5</div>' for d in (0.9, 1.5, 2.1)) + '</div>')

STEP2 = ('<div class="mid mint a" style="animation:in .3s both">Multiply the choices</div>'
         '<div style="display:flex;align-items:center;gap:20px;margin-top:60px">'
         + chip("5", MINT, 0.2, 130) + '<div class="big a" style="font-size:110px;animation:in .3s .4s both">×</div>'
         + chip("5", MINT, 0.6, 130) + '<div class="big a" style="font-size:110px;animation:in .3s .8s both">×</div>'
         + chip("5", MINT, 1.0, 130) + '</div>'
         '<div class="big a" style="font-size:190px;margin-top:50px;animation:pop .4s 1.6s both">= <span class=mint>125</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">Odd numbers from 100 to 999</div>'
        '<div class="big a" style="font-size:200px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">450'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">Odd number ≠ odd digits</div>'
        '<div class="big a" style="font-size:90px;margin-top:30px;animation:pop .3s 1.8s both">121 ✓ &nbsp; 721 ✓ &nbsp; '
        f'<span style="color:{RED}">201</span></div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Three digit numbers where every digit is odd. How many are there? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, one hundred twenty five.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("Each place can be one, three, five, seven or nine. Five choices, three times.", STEP1,
         sfx=[("pop", 0.3), ("pop", 0.9), ("pop", 1.5)], min_len=3.0),
    Beat("Five times five times five. One hundred twenty five.", STEP2,
         sfx=[("pop", 0.2), ("pop", 0.6), ("pop", 1.0), ("ding", 1.6)], min_len=2.8),
    Beat("Four hundred fifty is the trap. It counts every odd number instead.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.8)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "Only odd digits:<br>how many?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=281)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
