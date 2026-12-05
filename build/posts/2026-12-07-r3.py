"""Reel 2026-12-07-r3, series GMAT Trick, TRIAL Reel (18:00, no grid position): 51 x 49 without multiplying. Quant.
Voiced af_heart (rebuilt 5 Dec), score v1, v2 style with the 4 Dec retention rules (25 to 40 s; answer right after the timer).
Hook test for the trial slot (weekly plan, Mon: "new hook test"): opens with a command, "Don't multiply this.",
instead of a question title; compare 3-second hold with the 12:30 Reel's "5-second trick" chip hook.

Original question for 805 Score Lab: what is 51 x 49?  (A) 2,401 (B) 2,449 (C) 2,491 (D) 2,499 (E) 2,501.
Answer D, verified in build/items/2026-12-07-r3.py (repeated addition).
Trick: 51 and 49 sit 1 above and 1 below 50, so 51 x 49 = 50^2 - 1^2 = 2,500 - 1 = 2,499 (difference of squares).
Trap: E (2,501), adding the 1 instead of subtracting it.
Difficulty: our estimate, easy to medium.
Early follow line in the solving note (VP, 2 Dec test).
Usage: python3 posts/2026-12-07-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-07-r3"
CHOICES = [("A", "2,401"), ("B", "2,449"), ("C", "2,491"), ("D", "2,499"), ("E", "2,501")]
GOLD = "#ffd166"
assert 51 * 49 == 2499 == 50 ** 2 - 1 and 49 * 49 == 2401
for a in range(10, 100):
    for d in range(1, 10):
        assert (a + d) * (a - d) == a * a - d * d
assert 62 * 58 == 3596 == 60 ** 2 - 4


def chip(text, colour, delay, size=72):
    return (f'<div class=a style="padding:16px 34px;border-radius:24px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both">{text}</div>')


HOOK = (f'<div class=big style="font-size:120px;color:{RED}">Don\'t multiply<br>this.</div>'
        '<div class=big style="font-size:200px;margin-top:50px">51 × 49</div>'
        '<div class=mid style="margin-top:40px">There is a <span class=mint>3-second</span> way.</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">What is 51 × 49?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">51 × 49</div>'
          '<div class="big a" style="font-size:210px;color:#BFFBD1;margin-top:10px;animation:pop .45s .5s both">2,499</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.6s both">{bubbles("D")}</div>')

LINE = ('<style>@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}</style>'
        '<div class="mid mint a" style="animation:in .3s both">Both sit next to 50</div>'
        '<div style="position:relative;height:300px;margin-top:60px">'
        '<div class=a style="position:absolute;left:0;right:0;top:140px;height:10px;background:#fff;'
        'transform-origin:left;animation:grow .5s .1s both"></div>'
        + "".join(f'<div class=a style="position:absolute;left:{x}%;top:{t}px;transform:translateX(-50%);'
                  f'text-align:center;animation:pop .35s {dl:.2f}s both"><div style="font:800 {fs}px Montserrat;'
                  f'color:{c}">{v}</div></div>'
                  for x, t, v, c, fs, dl in ((12, 170, "49", GOLD, 96, 0.6), (50, 0, "50", MINT, 120, 1.0),
                                             (88, 170, "51", GOLD, 96, 1.4)))
        + '</div>'
        '<div style="display:flex;gap:30px;justify-content:center;margin-top:20px">'
        + chip("50 − 1", GOLD, 2.0, 70) + chip("50 + 1", GOLD, 2.4, 70) + '</div>')

STEP = ('<div class="big a" style="font-size:150px;animation:pop .35s .1s both">50² − 1²</div>'
        '<div class="big a" style="font-size:150px;margin-top:40px;animation:pop .35s 1.1s both">2,500 − 1</div>'
        '<div class="big a" style="font-size:190px;margin-top:40px;color:#BFFBD1;animation:pop .4s 2.2s both">2,499</div>')

TRAP = ('<div class="big a" style="font-size:150px;animation:in .3s both"><span style="position:relative">2,501'
        + strike(0.6, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:40px;color:{RED};animation:in .3s .5s both">Adding the 1 is the trap.</div>'
        '<div class="mid a" style="margin-top:40px;animation:in .3s 1.6s both">Same trick:</div>'
        '<div style="display:flex;gap:20px;margin-top:24px">' + chip("62 × 58 = 3,600 − 4 = 3,596", MINT, 2.0, 54)
        + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Do not multiply this. Fifty one times forty nine has a three second shortcut.", HOOK,
         sfx=[("thump", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 96px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is D, two thousand four hundred ninety nine.", ANSWER, sfx=[("ding", 0.5), ("pop", 1.6)],
         min_len=2.6),
    Beat("Both numbers sit one step from fifty, on either side.", LINE,
         sfx=[("pop", 0.6), ("pop", 1.0), ("pop", 1.4), ("ding", 2.4)], min_len=3.2),
    Beat("So square the fifty, then take away one squared.", STEP,
         sfx=[("pop", 0.1), ("pop", 1.1), ("ding", 2.2)], min_len=3.0),
    Beat("Adding the one is the trap. Use this whenever two numbers sit the same distance from a round number.", TRAP,
         sfx=[("thump", 0.6), ("pop", 2.0)], min_len=3.6),
    Beat("Follow for a new question every day.", follow_card("D"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "Don't multiply<br>51 × 49.", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=227)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
