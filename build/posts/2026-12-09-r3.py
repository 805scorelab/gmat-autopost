"""Reel 2026-12-09-r3, series GMAT Trick, TRIAL Reel (18:00, no grid position): 2,300 / 25 without long division.
Quant. Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules.
Hook test for the trial slot (weekly plan, Wed: "new hook test"): a "You vs calculator" split at frame 0 (a drawn
calculator against a face, with a challenge line) instead of the "5-second trick" chip (8 Dec r1) or the command
"Don't multiply this." (7 Dec r3). Compare 3-second hold.

Original question for 805 Score Lab: what is 2,300 / 25?  (A) 9.2 (B) 52 (C) 92 (D) 98 (E) 920.
Answer C, verified in build/items/2026-12-09-r3.py (counting up in 25s).
Trick: dividing by 25 = multiplying by 4, then dividing by 100 (25 = 100 / 4). 2,300 x 4 = 9,200; / 100 = 92.
Trap: E (920), dividing by 10 instead of 100 after the x 4.
Fact used (docs/exam-facts.md): no calculator in Quant.
Difficulty: our estimate, easy.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 6 Dec.
Usage: python3 posts/2026-12-09-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-09-r3"
CHOICES = [("A", "9.2"), ("B", "52"), ("C", "92"), ("D", "98"), ("E", "920")]
GOLD = "#ffd166"
assert 2300 * 4 == 9200 and 9200 // 100 == 92 and 25 * 92 == 2300 and 1700 * 4 // 100 == 68 == 1700 // 25
for n in range(0, 100000, 25):
    assert n * 4 % 100 == 0 and n // 25 == n * 4 // 100


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both;white-space:nowrap">{text}</div>')


def calculator(size=260):
    keys = "".join(f'<rect x="{30 + (k % 3) * 50}" y="{110 + (k // 3) * 48}" width="40" height="38" rx="8" fill="#555"/>'
                   for k in range(9))
    return (f'<svg width="{size * 0.8:.0f}" height="{size:.0f}" viewBox="0 0 200 260"><rect x="10" y="10" width="180" '
            f'height="240" rx="22" fill="#2a2a2a" stroke="#888" stroke-width="6"/><rect x="30" y="30" width="140" '
            f'height="60" rx="8" fill="#9fb8a0"/>{keys}</svg>')


def face(size=260):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 200 200"><circle cx="100" cy="100" r="90" fill="{MINT}"/>'
            '<circle cx="70" cy="85" r="10" fill="#111"/><circle cx="130" cy="85" r="10" fill="#111"/>'
            '<path d="M60 125 q40 40 80 0" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round"/></svg>')


HOOK = ('<div class=big style="font-size:100px">You <span class=mint>vs</span> a calculator</div>'
        '<div style="display:flex;align-items:center;justify-content:space-around;margin-top:40px">'
        + face(260) + '<div class=big style="font-size:90px;color:' + GOLD + '">VS</div>' + calculator(260) + '</div>'
        '<div class=big style="font-size:150px;margin-top:40px">2,300 ÷ 25</div>'
        '<div class=mid style="margin-top:20px">You can win this one.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 2,300 ÷ 25?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">2,300 ÷ 25</div>'
          '<div class="big a" style="font-size:210px;color:#BFFBD1;margin-top:10px;animation:pop .45s .5s both">92</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.6s both">{bubbles("C")}</div>')

WHY = ('<div class="mid mint a" style="animation:in .3s both">25 is 100 ÷ 4</div>'
       '<div class="big a" style="font-size:140px;margin-top:50px;animation:pop .35s .4s both">÷ 25</div>'
       '<div class="mid a" style="margin-top:20px;animation:in .3s 1.0s both">is the same as</div>'
       '<div style="display:flex;gap:24px;margin-top:40px">' + chip("× 4", GOLD, 1.5, 110)
       + chip("÷ 100", MINT, 2.0, 110) + '</div>')

STEP = ('<div class="big a" style="font-size:130px;animation:pop .35s .1s both">2,300 × 4</div>'
        '<div class="big a" style="font-size:150px;margin-top:30px;animation:pop .35s 1.0s both">= 9,200</div>'
        '<div class="big a" style="font-size:130px;margin-top:30px;animation:pop .35s 1.9s both">÷ 100 = '
        '<span class=mint>92</span></div>')

TRAP = ('<div class="big a" style="font-size:160px;animation:in .3s both"><span style="position:relative">920'
        + strike(0.6, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s .5s both">Divided by 10, not 100.</div>'
        '<div class="mid a" style="margin-top:40px;animation:in .3s 1.2s both">Same trick:</div>'
        '<div style="display:flex;gap:20px;margin-top:24px">' + chip("1,700 ÷ 25 = 6,800 ÷ 100 = 68", MINT, 1.6, 50)
        + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("You against a calculator. Two thousand three hundred divided by twenty five. You can win this one.", HOOK,
         sfx=[("thump", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is C, ninety two.", ANSWER, sfx=[("ding", 0.5), ("pop", 1.6)], min_len=2.6),
    Beat("Dividing by twenty five is the same as times four, then divide by one hundred.", WHY,
         sfx=[("pop", 0.4), ("pop", 1.5), ("pop", 2.0)], min_len=3.0),
    Beat("Times four gives nine thousand two hundred. Divide by one hundred, and you get ninety two.", STEP,
         sfx=[("pop", 0.1), ("pop", 1.0), ("ding", 1.9)], min_len=3.0),
    Beat("Dropping only one zero is the trap.", TRAP, sfx=[("thump", 0.6), ("pop", 1.6)], min_len=3.8),
    Beat("Follow for a new question every day.", follow_card("C"), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "You vs a<br>calculator", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=257)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
