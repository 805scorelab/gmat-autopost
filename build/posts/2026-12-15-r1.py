"""Reel 2026-12-15-r1, series GMAT Trick: how many integers from 1 to 100 contain the digit 7. Quant (counting and
digit patterns; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v2 style with the 4 Dec
retention rules. Control for the 15 Dec experiment (r3, music off): same standard, music on.

Original question for 805 Score Lab: how many integers from 1 to 100 contain the digit 7 at least once?
(A) 10 (B) 19 (C) 20 (D) 21 (E) 28.
Answer B, verified in build/items/2026-12-15-r1.py (direct count).
Trick: 7 in the units place: 7, 17, ..., 97 (10 numbers, one column of the 1 to 100 grid); 7 in the tens place:
70 to 79 (10 numbers, one row). The row and the column cross at 77, so 10 + 10 - 1 = 19.
Trap: C (20), counting 77 twice.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (14 Dec r1): one equation per line from the start.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.
Usage: python3 posts/2026-12-15-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-15-r1"
CHOICES = [("A", "10"), ("B", "19"), ("C", "20"), ("D", "21"), ("E", "28")]
GOLD = "#ffd166"
UNITS = [n for n in range(1, 101) if n % 10 == 7]
TENS = [n for n in range(1, 101) if n // 10 == 7]
assert len(UNITS) == 10 and len(TENS) == 10 and set(UNITS) & set(TENS) == {77}
assert sum("7" in str(n) for n in range(1, 101)) == 19 == len(set(UNITS) | set(TENS))


def grid(cell=76, gap=6, mode="all", t0=0.0):
    """1 to 100 in a 10 x 10 grid. mode: 'plain' (no colour), 'units', 'tens', 'all' (column, row, 77 in red)."""
    out = []
    for n in range(1, 101):
        u, t = n in UNITS, n in TENS
        show_u = mode in ("units", "all", "tens") and u
        show_t = mode in ("tens", "all") and t
        if show_u and show_t:
            c = RED
        elif show_u:
            c = MINT
        elif show_t:
            c = GOLD
        else:
            c = "#1e1e1e"
        ink = "#06142B" if c != "#1e1e1e" else "#666"
        st = ""
        if mode == "units" and u:
            st = f"animation:pop .3s {t0 + 0.12 * (n // 10):.2f}s both;"
        if mode == "tens" and t:
            st = f"animation:pop .3s {t0 + 0.12 * (n % 10):.2f}s both;"
        if mode == "all" and u and t:
            st = f"animation:pop .5s {t0:.2f}s both;"
        out.append(f'<div class=a style="{st}width:{cell}px;height:{cell}px;border-radius:12px;background:{c};color:{ink};'
                   f'font:800 30px Montserrat;display:flex;align-items:center;justify-content:center">{n}</div>')
    return (f'<div style="display:grid;grid-template-columns:repeat(10,{cell}px);gap:{gap}px">' + "".join(out) + '</div>')


HOOK = ('<span class=chip style="font-size:56px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        '5-second trick</span>'
        '<div class=big style="font-size:76px;margin-top:30px">1 to 100.<br>How many have a <span class=mint>7</span>?</div>'
        '<div style="margin-top:30px">' + grid(66, 6, "units", 0.0) + '</div>')

QUESTION = ('<div style="font:700 64px/1.3 Inter">How many integers from 1 to 100 contain the digit 7 at least&nbsp;once?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px 40px;margin-top:24px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

ANSWER = ('<div class="mid a" style="animation:in .3s both">Numbers with a 7, from 1 to 100</div>'
          '<div class="big a" style="font-size:280px;color:#BFFBD1;margin-top:30px;animation:pop .4s 0s both">19</div>'
          f'<div class=a style="margin-top:60px;animation:pop .4s 1.2s both">{bubbles("B")}</div>')

STEP1 = ('<div class="mid a" style="animation:in .3s both"><span class=mint>Ends in 7:</span> 10</div>'
         '<div class="mid a" style="animation:in .3s 1.4s both;margin-top:10px"><span style="color:' + GOLD + '">The 70s:</span> 10</div>'
         '<div style="margin-top:30px">' + grid(66, 6, "tens", 1.4) + '</div>')

STEP2 = ('<div class="mid a" style="animation:in .3s both">They cross at <span style="color:' + RED + '">77</span></div>'
         '<div style="margin-top:24px">' + grid(56, 5, "all", 0.3) + '</div>'
         '<div class="big a" style="font-size:96px;white-space:nowrap;margin-top:30px;animation:pop .4s 1.4s both">'
         '10 + 10 − 1 = <span class=mint>19</span></div>')

TRAP = ('<div class="mid a" style="animation:in .3s both">77 counted twice</div>'
        '<div class="big a" style="font-size:220px;margin-top:40px;animation:in .3s .3s both"><span style="position:relative">20'
        + strike(1.0, 14) + '</span></div>'
        f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 1.3s both">One 77, not two</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("One to one hundred. How many have a seven in them? There is a five second trick.", HOOK,
         sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 104px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("The answer is B, nineteen.", ANSWER, sfx=[("ding", 0.0), ("pop", 1.2)], min_len=2.2),
    Beat("Ten numbers end in seven. Ten more are in the seventies.", STEP1,
         sfx=[("pop", 0.0), ("pop", 1.4)] + [("pop", 1.4 + 0.12 * k) for k in range(1, 10, 3)], min_len=3.0),
    Beat("But seventy seven is in both lists. So ten plus ten minus one. Nineteen.", STEP2,
         sfx=[("thump", 0.3), ("ding", 1.4)], min_len=2.8),
    Beat("Twenty is the trap. It counts seventy seven twice.", TRAP,
         sfx=[("thump", 1.0), ("pop", 1.3)], min_len=2.4),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "GMAT Trick", "1 to 100:<br>how many<br>have a 7?", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=359)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
