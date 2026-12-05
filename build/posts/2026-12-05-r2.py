"""Reel 2026-12-05-r2, series Grad School: guess the share of Tuck's MBA Class of 2028 who submitted the GRE.
Voiced af_heart (rebuilt 5 Dec), score v1, v2 style, guess-first.

Weekly plan (docs/daily/daily-run.md 0.5): Saturday 21:00 Reel = grad school.
Facts read on 2 Dec 2026 from the primary source, https://tuck.dartmouth.edu/admissions/class-profile (MBA Class of
2028, "Results as of August 10, 2026"): enrollment 282; "Percentage of Students Submitting": GRE 59%, GMAT 27%,
GMAT 10th Edition 6%; GMAT section averages Quant 85, Verbal 85, DI 81. The three test shares sum to 92%; the page
does not say what the rest submitted, and we make no claim about it (not shown as 100%). No ranking, no admissions
promise, no logo. Guess options 15%, 35% and 80% are labelled as guesses.
Quality-log next step applied (4 Dec r2: pieces too small to read on a phone): every bar is 88 px tall and every
number 62 px or larger; no small icon grids.
Usage: python3 posts/2026-12-05-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-05-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
GUESS = [("A", "15%"), ("B", "35%"), ("C", "59%"), ("D", "80%")]
TESTS = [("GRE", 59, MINT), ("GMAT", 27, BLUE), ("GMAT 10th Edition", 6, GOLD)]
SECTIONS = [("Quant", 85), ("Verbal", 85), ("Data Insights", 81)]
assert GUESS[2][1] == f"{TESTS[0][1]}%" and sum(v for _, v, _ in TESTS) == 92

CSS = ('<style>@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}'
       '@keyframes swp{0%{width:8%}50%{width:92%}100%{width:8%}}</style>')


def hbar(label, v, col, delay, scale_max=100, width=760):
    w = max(v / scale_max * width, 40)
    return (f'<div style="margin:18px 0"><div class=a style="font:700 46px Inter;color:#ccc;animation:in .3s {delay:.2f}s both">'
            f'{label}</div><div style="display:flex;align-items:center;gap:22px;margin-top:8px">'
            f'<div class=a style="width:{w:.0f}px;height:88px;border-radius:18px;background:{col};transform-origin:left;'
            f'animation:grow 1.0s {delay:.2f}s cubic-bezier(.2,.8,.2,1) both"></div>'
            f'<div class=a style="font:800 80px Montserrat;color:{col};animation:pop .35s {delay + .8:.2f}s both">{v}%</div>'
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


def dial(label, v, delay):
    """A section score on the 60 to 90 scale, as a filling ring."""
    frac = (v - 60) / 30
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:12px">'
            f'<svg width="240" height="240" viewBox="0 0 200 200"><circle cx="100" cy="100" r="80" stroke="#262626" '
            f'stroke-width="20" fill="none"/><circle class=a cx="100" cy="100" r="80" stroke="{MINT}" stroke-width="20" '
            f'fill="none" stroke-dasharray="{503 * frac:.0f} 503" transform="rotate(-90 100 100)" '
            f'style="animation:pop .5s {delay:.2f}s both"/><text x="100" y="118" text-anchor="middle" '
            f'font-family="Montserrat" font-weight="800" font-size="62" fill="#fff">{v}</text></svg>'
            f'<div class=a style="font:700 40px Inter;color:#ccc;animation:in .3s {delay:.2f}s both">{label}</div></div>')


SRC = ('<div style="font:600 34px Inter;color:#999;margin-bottom:24px">'
       'Source: Tuck School of Business at Dartmouth, MBA Class of 2028 profile</div>')

HOOK = ('<span class=chip style="font-size:40px;width:fit-content">Grad school · guess first</span>'
        '<div class=big style="font-size:96px;margin-top:30px">Tuck MBA.<br>What share sent<br>a '
        '<span class=mint>GRE</span> score?</div>' + meter(sweep=True))

QUESTION = ('<div style="font:700 56px/1.3 Inter">Tuck MBA, Class of 2028.<br><b>What share of the class submitted '
            'the GRE?</b></div>' + meter(sweep=True)
            + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px 50px">'
            + "".join(f'<div style="font:800 64px Montserrat">({k}) {v}</div>' for k, v in GUESS) + '</div>')

beats = [
    Beat("One business school, called Tuck. Its newest full-time class. Guess the percent who sent a Graduate Record Exam score.",
         HOOK, sfx=[("pop", 0.3)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(GUESS, font="800 104px Montserrat", gap=30), sfx=[("pop", t) for t in (0, .18, .36, .54)],
         min_len=1.8),
    Beat("You have ten seconds. Guess.", think_scene(QUESTION, 10, delay=1.4, note="Lock in your guess."), think=10),
    Beat("It is fifty nine percent. So it is answer C.",
         SRC + '<div class="mid a" style="animation:in .4s both">Sent the GRE</div>'
         '<div class="big a" style="font-size:220px;color:#BFFBD1;animation:pop .4s .5s both">59%</div>'
         + meter(fill=59, delay=0.5)
         + f'<div class=a style="margin-top:30px;animation:in .4s 2.4s both">{bubbles("C", "ABCD")}</div>',
         sfx=[("pop", 0.5), ("ding", 2.4)], min_len=3.2),
    Beat("Twenty seven percent sent the GMAT, and six percent sent its older edition.",
         CSS + SRC + "".join(hbar(l, v, c, d) for (l, v, c), d in zip(TESTS, (0.3, 0.9, 3.0))),
         sfx=[("pop", 0.3), ("pop", 0.9), ("pop", 3.0)], min_len=4.4),
    Beat("For the GMAT group, the mean section scores were eighty five in Quant, eighty five in Verbal, "
         "and eighty one in the data section.",
         SRC + '<div class="mid a" style="animation:in .4s both">GMAT section averages</div>'
         '<div style="display:flex;justify-content:space-between;margin-top:60px">'
         + "".join(dial(l, v, d) for (l, v), d in zip(SECTIONS, (1.6, 3.4, 5.0))) + '</div>'
         '<div class=a style="margin-top:40px;font:600 36px Inter;color:#999;animation:in .4s 5.8s both">'
         'Each section is scored 60 to 90.</div>',
         sfx=[("pop", 1.6), ("pop", 3.4), ("pop", 5.0)], min_len=6.4),
    Beat("Both tests are in this class. Pick the one you score best on, then check the rules at every school.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">GRE <span class=mint>or</span> GMAT?</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .4s 1.4s both">Both are in this class.</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .4s 2.6s both">Take the one you<br>score best on.</div>'
         f'<div class="mid a" style="margin-top:40px;color:{GOLD};animation:in .4s 3.8s both">Check each<br>school\'s rules.</div>',
         sfx=[("pop", 1.4), ("pop", 2.6), ("ding", 3.8)], min_len=4.4),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "Grad School", "Tuck MBA.<br>How many<br>sent the GRE?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=199)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
