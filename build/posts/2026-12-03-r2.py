"""Reel 2026-12-03-r2, series Grad School: guess the share of Kellogg's newest MBA class who majored in STEM.
Voiced EMMA, score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Thursday 21:00 Reel = grad school.

Facts, checked on 30 Nov 2026 on the school's own page (Kellogg School of Management news blog, "Welcoming the Class
of 2028: Impressive academics, varied career paths", 12 Nov 2026,
kellogg.northwestern.edu/news/blog/2026/11/12/class-profile/), about the Two-Year Full-Time MBA Class of 2028:
- "45% majored in a STEM field, 46% in economics or business and 22% in the humanities."
- Footnote: "Some students are counted in more than one category because they completed double majors."
Only these three figures and the footnote are used. 45 + 46 + 22 = 113 is our arithmetic on the school's figures; we
do not claim how many students double majored (the page does not say, and some students may sit in none of the three).
Narration: "humanities" is not in the Kokoro lexicon and was silent in every take, so the spoken line says
"fields like history or literature" while the on-screen label keeps the school's word "Humanities".
Guess options A 15%, B 30%, D 60% are guesses, not facts; only C (45%) is presented as a fact.
Takeaway (GMAT link, no invented numbers): overlapping groups can add up to more than the whole.
Quality-log next step applied (30 Nov r2: a pop landing late, show it from 0.6 s): every fact bar starts within
0.6 s of its scene.
Usage: python3 posts/2026-12-03-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-03-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
GUESS = [("A", "15%"), ("B", "30%"), ("C", "45%"), ("D", "60%")]
FACT = {"STEM": 45, "Econ or business": 46, "Humanities": 22}
assert GUESS[2][1] == f'{FACT["STEM"]}%'
TOTAL = sum(FACT.values())
assert TOTAL == 113

CSS = ('<style>@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
       '@keyframes swp{0%{width:8%}50%{width:92%}100%{width:8%}}</style>')


def hbar(label, v, col, delay, scale_max=100, width=900):
    w = v / scale_max * width
    return (f'<div style="margin:18px 0"><div class=a style="font:700 44px Inter;color:#ccc;animation:in .3s {delay:.2f}s both">'
            f'{label}</div><div style="display:flex;align-items:center;gap:22px;margin-top:8px">'
            f'<div class=a style="width:{w:.0f}px;height:84px;border-radius:18px;background:{col};transform-origin:left;'
            f'animation:grow 1.0s {delay:.2f}s cubic-bezier(.2,.8,.2,1) both"></div>'
            f'<div class=a style="font:800 76px Montserrat;color:{col};animation:pop .35s {delay + .8:.2f}s both">{v}%</div>'
            f'</div></div>')


def meter(sweep=False, fill=None, delay=0.3):
    inner = ""
    if sweep:
        inner = f'<div class=a style="height:100%;border-radius:22px;background:{MINT};animation:swp 4s 0s ease-in-out infinite both"></div>'
    elif fill is not None:
        inner = (f'<div class=a style="width:{fill}%;height:100%;border-radius:22px;background:{MINT};transform-origin:left;'
                 f'animation:grow 1.2s {delay:.2f}s both"></div>')
    return (CSS + f'<div style="margin:50px 0 30px;height:90px;border-radius:26px;border:5px solid #444;'
            f'background:#1b1b1b;overflow:hidden">{inner}</div>')


def stacked(delay=0.3, width=760):
    """45 + 46 + 22 laid end to end against a 100% frame: the stack runs past the frame."""
    cols = [MINT, BLUE, GOLD]
    segs = "".join(f'<div class=a style="width:{v / 100 * width:.0f}px;height:110px;background:{c};transform-origin:left;'
                   f'animation:grow .7s {delay + i * .8:.2f}s both;display:flex;align-items:center;justify-content:center;'
                   f'font:800 46px Montserrat;color:#06142B">{v}%</div>'
                   for i, (v, c) in enumerate(zip(FACT.values(), cols)))
    return ('<div style="position:relative;margin:60px 0 20px">'
            f'<div style="display:flex;width:{TOTAL / 100 * width:.0f}px">{segs}</div>'
            f'<div style="position:absolute;left:0;top:-24px;width:{width}px;height:158px;border:6px dashed #fff;'
            'border-radius:12px;box-sizing:border-box"></div>'
            f'<div style="position:absolute;left:{width - 120}px;top:150px;font:800 48px Montserrat">100%</div></div>')


SRC = ('<div style="font:600 34px Inter;color:#999;margin-bottom:24px">'
       'Source: Kellogg School of Management, Class of 2028 profile (12 Nov 2026)</div>')

HOOK = ('<span class=chip style="font-size:40px">Grad school · guess first</span>'
        '<div class=big style="font-size:96px;margin-top:30px">Kellogg MBA.<br>What share majored<br>in '
        '<span class=mint>STEM</span>?</div>' + meter(sweep=True))

QUESTION = ('<div style="font:700 56px/1.3 Inter">Kellogg MBA, Class of 2028.<br><b>What share majored in a STEM '
            'field?</b></div>' + meter(sweep=True)
            + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 50px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in GUESS) + '</div>')

beats = [
    Beat("A business school near Chicago. Its newest full-time class. Guess the percent who majored in a STEM field.",
         HOOK, sfx=[("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(GUESS, font="800 104px Montserrat", gap=30), sfx=[("pop", t) for t in (0, .18, .36, .54)],
         min_len=1.8),
    Beat("You have ten seconds. Guess.", think_scene(QUESTION, 10, delay=1.4, note="Lock in your guess."), think=10),
    Beat("It is forty five percent. So it is answer C.",
         SRC + '<div class="mid a" style="animation:in .4s both">STEM majors</div>'
         '<div class="big a" style="font-size:220px;color:#BFFBD1;animation:pop .4s .5s both">45%</div>'
         + meter(fill=45, delay=0.5)
         + f'<div class=a style="margin-top:30px;animation:in .4s 2.0s both">{bubbles("C", "ABCD")}</div>',
         sfx=[("pop", 0.5), ("ding", 2.0)], min_len=3.0),
    Beat("Forty six percent studied economics or business. And twenty two percent studied fields like history or literature.",
         SRC + hbar("STEM", 45, MINT, 0.3) + hbar("Economics or business", 46, BLUE, 0.6)
         + hbar("Humanities", 22, GOLD, 3.2), sfx=[("pop", 0.3), ("pop", 0.6), ("pop", 3.2)], min_len=4.2),
    Beat("Add them up. You get one hundred thirteen percent.",
         CSS + '<div class="mid a" style="animation:in .4s both">45 + 46 + 22 =</div>' + stacked(0.4)
         + '<div class="big a" style="font-size:180px;color:#ff6b6b;margin-top:60px;animation:pop .4s 2.6s both">113%</div>',
         sfx=[("pop", 0.4), ("pop", 1.2), ("pop", 2.0), ("thump", 2.6)], min_len=3.4),
    Beat("Why? The school says some people in the class had a double major, so they count twice.",
         SRC + '<div class="big a" style="font-size:110px;animation:in .4s both">Double<br>major</div>'
         '<div style="display:flex;gap:30px;margin-top:60px">'
         f'<div class=a style="font:800 70px Montserrat;padding:24px 36px;border-radius:24px;background:{MINT};color:#06142B;animation:pop .4s .6s both">STEM</div>'
         '<div class=a style="font:800 70px Montserrat;align-self:center;animation:in .3s 1.0s both">+</div>'
         f'<div class=a style="font:800 70px Montserrat;padding:24px 36px;border-radius:24px;background:{BLUE};color:#06142B;animation:pop .4s 1.2s both">Econ</div></div>'
         '<div class="mid a" style="margin-top:60px;color:#ccc;animation:in .4s 2.0s both">one student, counted twice</div>',
         sfx=[("pop", 0.6), ("pop", 1.2), ("ding", 2.0)], min_len=3.2),
    Beat("On the test too, when groups overlap, the parts can add up to more than the whole.",
         '<div class="big a" style="font-size:100px;animation:in .4s both">Overlap?</div>'
         '<div class="big a" style="font-size:96px;margin-top:40px;animation:pop .4s .9s both">Parts can add<br>to <span class=mint>more than 100%</span></div>'
         + stacked(0.4, 700), sfx=[("pop", 0.9)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "Grad School", "Kellogg MBA.<br>How many<br>majored in STEM?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=181)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
