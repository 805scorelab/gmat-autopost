"""Reel 2026-12-12-r3, series GMAT Trick, TRIAL Reel (18:00, no grid position): how many integers from 1 to 100 are
divisible by 3 or 5. Quant (counting, number properties; weekly review 7 Dec favours these). Voiced af_heart (speed
0.9), score v1, v2 style with the 4 Dec retention rules.
Hook test for the trial slot (Sat: "new hook test"): trap-first. A red sticker "It's NOT 53." over a drawn 10 x 10
grid of 1 to 100 with the multiples of 3 and 5 coloured, all at frame 0, and the spoken hook ends "It is not fifty
three." Earlier hooks: "5-second trick" chip, "Don't multiply this." (7 Dec r3), calculator split (9 Dec r3), short
spoken hook (10 Dec r3), "Bet it's not 50." sticker (11 Dec r3). Compare 3-second hold.

Original question for 805 Score Lab: how many integers from 1 to 100 are divisible by 3 or 5?
(A) 40 (B) 47 (C) 50 (D) 53 (E) 60.
Answer B, verified in build/items/2026-12-12-r3.py (brute force over 1 to 100).
Trick: 33 multiples of 3, 20 multiples of 5, 6 multiples of 15 counted in both: 33 + 20 - 6 = 47.
Trap: D (53), adding 33 + 20 and counting the multiples of 15 twice.
Difficulty: our estimate, medium.
Quality-log next steps applied: hook fully on screen at frame 0 (11 Dec r1); SVG widths 840 px or less (11 Dec r3);
a moving element in every solve beat (11 Dec r2).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 10 Dec.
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


HOOK = ('<div style="position:relative">'
        '<div class=big style="font-size:72px">1 to 100.<br>Divisible by <span class=mint>3</span> or <span style="color:'
        + GOLD + '">5</span>?</div>'
        '<div style="margin-top:30px">' + grid(66, 6) + '</div>'
        '<span class=chip style="position:absolute;right:40px;top:300px;font-size:72px;background:' + RED
        + ';color:#fff;transform:rotate(-8deg);padding:18px 40px">It\'s NOT 53.</span></div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many integers from 1 to 100 are divisible by 3 or 5?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Divisible by 3 or 5, from 1 to 100</div>'
          '<div class="big a" style="font-size:280px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">47</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid mint a" style="animation:in .3s both">Count each list</div>'
         '<div style="display:flex;align-items:center;gap:30px;margin-top:60px">'
         + chip("100 ÷ 3", MINT, 0.2, 90) + '<div class="big a" style="font-size:110px;animation:pop .3s .8s both">→ 33</div></div>'
         '<div style="display:flex;align-items:center;gap:30px;margin-top:40px">'
         + chip("100 ÷ 5", GOLD, 1.6, 90) + '<div class="big a" style="font-size:110px;animation:pop .3s 2.2s both">→ 20</div></div>')

STEP2 = ('<div class="mid a" style="animation:in .3s both;color:' + RED + '">Counted twice: multiples of 15</div>'
         '<div style="display:flex;gap:10px;margin-top:40px">'
         + "".join(chip(str(n), RED, 0.2 + 0.2 * i, 56) for i, n in enumerate((15, 30, 45, 60, 75, 90))) + '</div>'
         '<div class="big a" style="font-size:130px;margin-top:60px;animation:pop .4s 1.8s both">33 + 20 − 6</div>'
         '<div class="big a" style="font-size:170px;margin-top:20px;animation:pop .4s 2.6s both">= <span class=mint>47</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">33 + 20 with no subtraction</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">53'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">15, 30, 45 ... counted twice</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("From one to one hundred, how many numbers divide by three or by five? It is not fifty three.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, forty seven.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.4),
    Beat("One hundred divided by three is thirty three. One hundred divided by five is twenty.", STEP1,
         sfx=[("pop", 0.2), ("pop", 0.8), ("pop", 1.6), ("pop", 2.2)], min_len=3.0),
    Beat("Fifteen, thirty, forty five and so on got counted twice. That is six. Thirty three plus twenty minus six is forty seven.",
         STEP2, sfx=[("pop", 0.2 + 0.2 * i) for i in range(6)] + [("pop", 1.8), ("ding", 2.6)], min_len=3.4),
    Beat("Fifty three is the trap. It counts the overlap twice.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "1 to 100:<br>divisible by<br>3 or 5?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=313)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
