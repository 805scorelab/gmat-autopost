"""Reel 2026-12-16-r1, series GMAT Trick: how many integers from 1 to 1,000 are divisible by both 4 and 6.
Quant (number properties, LCM; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style
with the 4 Dec retention rules. Control for the 16 Dec experiment (r3, trick-first): question-first hook.

Original question for 805 Score Lab: how many integers from 1 to 1,000 are divisible by both 4 and 6?
(A) 41 (B) 83 (C) 166 (D) 250 (E) 333.
Answer B, verified in build/items/2026-12-16-r1.py (direct count).
Trick: divisible by both 4 and 6 means divisible by their least common multiple, 12, not by 4 x 6 = 24.
1,000 / 12 = 83.3, so 83 (12 x 83 = 996).
Trap: A (41), counting multiples of 24 and missing 12, 36, 60, ...
Difficulty: our estimate, medium.
Quality-log next steps applied: hook strip lit at frame 0 with negative animation delays (15 Dec r1 step); the trap
beat has a moving element beyond the strike (15 Dec r2 step: 12, 36, 60 pop back in).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 13 Dec.
Usage: python3 posts/2026-12-16-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-16-r1"
CHOICES = [("A", "41"), ("B", "83"), ("C", "166"), ("D", "250"), ("E", "333")]
GOLD = "#ffd166"
assert sum(1 for n in range(1, 1001) if n % 4 == 0 and n % 6 == 0) == 83 == 1000 // 12
assert 1000 // 24 == 41 and 12 * 83 == 996


def strip(n_max=48, cell=78, gap=6, t0=0.0, mode="all"):
    """1 to n_max in rows of 12: multiples of 4 mint, of 6 gold, of both red. mode 'both' greys out the rest."""
    out = []
    for n in range(1, n_max + 1):
        f4, f6 = n % 4 == 0, n % 6 == 0
        c = RED if (f4 and f6) else MINT if f4 else GOLD if f6 else "#1e1e1e"
        if mode == "both" and not (f4 and f6):
            c = "#1e1e1e"
        ink = "#06142B" if c != "#1e1e1e" else "#666"
        st = ""
        if c != "#1e1e1e":
            st = f"animation:pop .3s {t0 + 0.05 * n:.2f}s both;"
        out.append(f'<div class=a style="{st}width:{cell}px;height:{cell}px;border-radius:12px;background:{c};color:{ink};'
                   f'font:800 30px Montserrat;display:flex;align-items:center;justify-content:center">{n}</div>')
    return f'<div style="display:grid;grid-template-columns:repeat(12,{cell}px);gap:{gap}px">' + "".join(out) + '</div>'


def legend():
    return ('<div style="display:flex;gap:30px;margin-top:22px;font:800 40px Montserrat">'
            f'<span style="color:{MINT}">÷4</span><span style="color:{GOLD}">÷6</span>'
            f'<span style="color:{RED}">both</span></div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:76px;margin-top:30px">1 to 1,000.<br>Divisible by <span class=mint>4</span>'
        ' AND <span style="color:' + GOLD + '">6</span>?</div>'
        '<div style="margin-top:34px">' + strip(48, 66, 5, -2.6) + '</div>' + legend())

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many integers from 1 to 1,000 are divisible by both 4 and&nbsp;6?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Divisible by 4 and 6, from 1 to 1,000</div>'
          '<div class="big a" style="font-size:280px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">83</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid a" style="animation:in .3s both">Both lists meet every <span style="color:' + RED + '">12</span></div>'
         '<div style="margin-top:28px">' + strip(48, 66, 5, 0.2, "both") + '</div>'
         '<div class="big a" style="font-size:110px;margin-top:34px;animation:pop .4s 1.8s both">'
         'LCM(4, 6) = <span style="color:' + RED + '">12</span></div>')

STEP2 = ('<div class="mid a" style="animation:in .3s both">Count the 12s up to 1,000</div>'
         '<div class="big a" style="font-size:104px;white-space:nowrap;margin-top:40px;animation:pop .4s .5s both">'
         '1,000 ÷ 12 = 83.3</div>'
         '<div class="big a" style="font-size:104px;white-space:nowrap;margin-top:30px;animation:pop .4s 1.6s both">'
         '12 × 83 = <span class=mint>996</span></div>'
         '<div class="mid a" style="margin-top:40px;animation:in .3s 2.4s both">So <span class=mint>83</span> numbers</div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">4 × 6 = 24 skips some</div>'
        '<div class="big a" style="font-size:220px;margin-top:30px;animation:in .3s .3s both"><span style="position:relative">41'
        + strike(1.0, 14) + '</span></div>'
        '<div style="display:flex;gap:24px;margin-top:40px">'
        + "".join(f'<div class=a style="padding:16px 30px;border-radius:20px;background:{RED};color:#06142B;'
                  f'font:800 64px Montserrat;animation:pop .35s {1.4 + 0.35 * k:.2f}s both">{v}</div>'
                  for k, v in enumerate((12, 36, 60)))
        + f'</div><div class="mid a" style="margin-top:36px;color:{RED};animation:in .3s 2.5s both">Missed by the 24s</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("One to one thousand. How many are divisible by four and six? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, eighty three.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.2),
    Beat("Fours and sixes meet every twelve. Twelve is the smallest number both go into.", STEP1,
         sfx=[("pop", 0.6), ("pop", 1.2), ("pop", 1.8)], min_len=3.0),
    Beat("One thousand over twelve is just over eighty three. So eighty three numbers.", STEP2,
         sfx=[("pop", 0.5), ("pop", 1.6), ("ding", 2.4)], min_len=3.0),
    Beat("Forty one is the trap. Four times six is twenty four, and that skips twelve, thirty six, and sixty.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.4), ("pop", 1.75), ("pop", 2.1)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "1 to 1,000:<br>divisible by<br>4 and 6?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=383)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
