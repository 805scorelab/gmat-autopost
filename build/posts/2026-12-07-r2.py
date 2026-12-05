"""Reel 2026-12-07-r2, series Grad School: guess the share of Michigan Ross's full-time MBA Class of 2027 listed as
U.S. military. Voiced af_heart (rebuilt 5 Dec), score v1, v2 style, guess-first, 4 Dec retention rules (25 to 40 s target).

Weekly plan (docs/daily/daily-run.md 0.5): Monday 21:00 Reel = grad school.
Facts read on 4 Dec 2026 from the primary source,
https://michiganross.umich.edu/graduate/full-time-mba/admissions/class-profile , section "Class of 2027 Student
Profile" (the most recent class profile on the school's page that day): "379 Class Size", "39% Women",
"15% U.S. Military", "5.8 Years Average Work Experience". We repeat the label as the school writes it ("U.S. military")
and do not interpret it further. No ranking, no admissions promise, no logo. Guess options 2%, 6% and 30% are
labelled as guesses. Spoken lines say "American military" (the word check mishears "U.S.") and "the University of Michigan business school" (the word check drops "Ross"; on screen "Michigan Ross"); on screen "U.S. military".
Quality-log next step applied (5 Dec r2: rings 240 px with a tight third label): one ring only, 440 px, and the
three context facts as one per row at 72 px.
Usage: python3 posts/2026-12-07-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, choice_list, cover, follow_card, think_scene

ID = "2026-12-07-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
GUESS = [("A", "2%"), ("B", "6%"), ("C", "15%"), ("D", "30%")]
MIL, SIZE, WOMEN, YEARS = 15, 379, 39, 5.8
assert GUESS[2][1] == f"{MIL}%"

CSS = ('<style>@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
       '@keyframes swp{0%{width:8%}50%{width:92%}100%{width:8%}}'
       '@keyframes ring{from{stroke-dasharray:0 1257}}</style>')


def meter():
    return (CSS + '<div style="margin:50px 0 30px;height:90px;border-radius:26px;border:5px solid #444;'
            f'background:#1b1b1b;overflow:hidden"><div class=a style="height:100%;border-radius:22px;background:{MINT};'
            'animation:swp 4s 0s ease-in-out infinite both"></div></div>')


def ring(pct, delay=0.4, size=440):
    arc = 1257 * pct / 100
    return (CSS + f'<svg width="{size}" height="{size}" viewBox="0 0 440 440">'
            '<circle cx="220" cy="220" r="200" stroke="#262626" stroke-width="40" fill="none"/>'
            f'<circle class=a cx="220" cy="220" r="200" stroke="{MINT}" stroke-width="40" fill="none" '
            f'stroke-dasharray="{arc:.0f} 1257" stroke-linecap="round" transform="rotate(-90 220 220)" '
            f'style="animation:ring 1.2s {delay:.2f}s cubic-bezier(.2,.8,.2,1) both"/>'
            f'<text x="220" y="250" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="120" '
            f'fill="#BFFBD1">{pct}%</text></svg>')


def fact(big, label, col, delay):
    return (f'<div class=a style="display:flex;align-items:baseline;gap:26px;margin:22px 0;animation:pop .35s {delay:.2f}s both">'
            f'<div style="font:800 110px Montserrat;color:{col};min-width:300px">{big}</div>'
            f'<div style="font:700 54px Inter;color:#ddd">{label}</div></div>')


SRC = ('<div style="font:600 34px Inter;color:#999;margin-bottom:24px">'
       'Source: Michigan Ross, Full-Time MBA Class of 2027 profile</div>')

HOOK = ('<span class=chip style="font-size:40px;width:fit-content">Grad school · guess first</span>'
        '<div class=big style="font-size:96px;margin-top:30px">Michigan Ross MBA.<br>What share is<br>'
        '<span class=mint>U.S. military</span>?</div>' + meter())

QUESTION = ('<div style="font:700 56px/1.3 Inter">Michigan Ross, Full-Time MBA Class of 2027.<br><b>What share of the '
            'class is listed as U.S. military?</b></div>' + meter()
            + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 50px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in GUESS) + '</div>')

beats = [
    Beat("At the University of Michigan business school, guess what percent of the class is listed as American military.",
         HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(GUESS, font="800 104px Montserrat", gap=30), sfx=[("pop", t) for t in (0, .18, .36, .54)],
         min_len=1.8),
    Beat("You have ten seconds. Guess.", think_scene(QUESTION, 10, delay=1.4, note="Lock in your guess."), think=10),
    Beat("It is fifteen percent. So it is answer C.",
         SRC + '<div class="mid a" style="animation:in .4s both">U.S. military</div>'
         '<div class=a style="margin-top:30px;display:flex;justify-content:center;animation:in .3s .2s both">'
         + ring(MIL, 0.4) + '</div>'
         f'<div class=a style="margin-top:30px;animation:in .4s 2.2s both">{bubbles("C", "ABCD")}</div>',
         sfx=[("pop", 0.4), ("ding", 2.2)], min_len=3.2),
    Beat("In a class of three hundred seventy nine, thirty nine percent are women, with almost six years of work on average.",
         SRC + fact(f"{SIZE}", "students", MINT, 0.2) + fact(f"{WOMEN}%", "women", GOLD, 1.8)
         + fact(f"{YEARS}", "years of work,<br>on average", BLUE, 3.4),
         sfx=[("pop", 0.2), ("pop", 1.8), ("pop", 3.4)], min_len=4.6),
    Beat("Your path does not have to be finance. Read the class profile of every school on your list.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">Not only <span class=mint>finance</span>.</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .4s 1.4s both">Many paths lead to an MBA.</div>'
         f'<div class="mid a" style="margin-top:40px;color:{GOLD};animation:in .4s 2.8s both">Read every school\'s<br>class profile.</div>',
         sfx=[("pop", 1.4), ("ding", 2.8)], min_len=3.8),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "Grad School", "Ross MBA.<br>How many are<br>U.S. military?", 108)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=229)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
