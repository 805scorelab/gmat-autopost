"""Reel 2026-12-05-r1, series 60-Second Challenge: two riders ride toward each other. Quant. Voiced (af_heart), score v1,
v2 style.

Original question for 805 Score Lab: two cyclists start 60 km apart and ride toward each other, one at 12 km/h and
one at 18 km/h. After how many hours do they meet?  (A) 1 (B) 2 (C) 3 (D) 5 (E) 10.
Answer B, verified in build/items/2026-12-05-r1.py (minute-by-minute simulation).
Solve: the gap closes at 12 + 18 = 30 km each hour, 60 / 30 = 2 hours. They meet 24 km from the slower rider's start.
Trap: E (10), subtracting the speeds (60 / 6): that is for riders going the same way. D (5) uses one rider only.
Shortcut: toward each other, add the speeds; same direction, subtract them.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (4 Dec r1: the D bubble lit before the spoken answer): the answer bubbles fade in at
the end of the answer line, not at the start of the beat. Early follow line in the solving note (VP, 2 Dec test).
Usage: python3 posts/2026-12-05-r1.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-05-r1"
CHOICES = [("A", "1 hour"), ("B", "2 hours"), ("C", "3 hours"), ("D", "5 hours"), ("E", "10 hours")]
GOLD = "#ffd166"
D, V1, V2 = 60, 12, 18
assert D / (V1 + V2) == 2 and D / (V2 - V1) == 10 and V1 * 2 == 24 and D - V2 * 2 == 24
W = 750  # road width in px; 1 km = W / 60 px
KM = W / D


def rider(colour, label, x, anim="", size=84):
    return (f'<div class=a style="position:absolute;left:{x - size / 2:.0f}px;top:-{size // 2 + 4}px;width:{size}px;'
            f'height:{size}px;border-radius:50%;background:{colour};color:#06142B;display:flex;align-items:center;'
            f'justify-content:center;font:800 {int(size * .36)}px Montserrat;{anim}">{label}</div>')


def road(riders="", extra="", ticks=(0, 12, 24, 30, 48, 60), top=120):
    tk = "".join(f'<div style="position:absolute;left:{t * KM - 40:.0f}px;width:80px;top:28px;text-align:center;'
                 f'font:700 34px Inter;color:#aaa">{t}</div>'
                 f'<div style="position:absolute;left:{t * KM - 2:.0f}px;top:-10px;width:4px;height:28px;background:#555">'
                 f'</div>' for t in ticks)
    return (f'<div style="position:relative;width:{W}px;height:110px;margin:{top}px 0 0 50px">'
            f'<div style="position:absolute;left:0;right:0;top:0;height:10px;border-radius:5px;background:#3a3a3a"></div>'
            f'{tk}{extra}{riders}</div>')


def move(name, x0, x1, dur, delay):
    return (f'<style>@keyframes {name}{{from{{transform:translateX(0)}}to{{transform:translateX({x1 - x0:.0f}px)}}}}'
            f'</style>', f'animation:pop .3s both, {name} {dur}s {delay}s ease-in-out forwards')


m1, a1 = move("mvA", 0, 12 * KM, 2.6, 1.0)
m2, a2 = move("mvB", 60 * KM, 48 * KM, 2.6, 1.0)
HOOK = ('<div class=big style="font-size:100px">60 km apart.<br>When do they <span class=mint>meet</span>?</div>'
        + m1 + m2
        + road(rider(MINT, "12", 0, a1) + rider(GOLD, "18", 60 * KM, a2), ticks=(0, 60), top=170)
        + '<div class="mid" style="margin-top:40px;font-size:56px"><span class=mint>12 km/h</span> → '
          '&nbsp;← <span style="color:#ffd166">18 km/h</span></div>')

QUESTION = ('<div style="font:700 54px/1.3 Inter">Two cyclists start 60 km apart and ride toward each other at '
            '12 km/h and 18 km/h. After how many hours do they meet?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px 50px;margin-top:20px">'
            + "".join(f'<div style="font:800 58px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

TRAP = ('<div class="big a" style="animation:in .4s both"><span style="position:relative">10 hours' + strike(0.9, 14)
        + '</span></div>'
        '<div class="mid a" style="margin-top:50px;animation:in .4s 1.3s both">18 − 12 = 6<br>60 ÷ 6 = 10</div>'
        f'<div class="mid a" style="margin-top:40px;animation:in .4s 2.6s both;color:{RED}">That is for a chase,<br>'
        'not riders facing each other.</div>')

h1a, h1b = move("hA", 0, 12 * KM, 1.6, 0.8), move("hB", 60 * KM, 48 * KM, 1.6, 2.2)
GAP = (f'<div class=a style="position:absolute;left:{12 * KM:.0f}px;width:{36 * KM:.0f}px;top:-70px;text-align:center;'
       f'font:800 46px Montserrat;color:#fff;animation:in .4s 4.0s both">gap 30 left</div>')
HOUR1 = ('<div class="mid mint a" style="animation:in .4s both">After 1 hour</div>' + h1a[0] + h1b[0]
         + road(rider(MINT, "12", 0, h1a[1]) + rider(GOLD, "18", 60 * KM, h1b[1]), GAP, ticks=(0, 12, 48, 60))
         + '<div style="display:flex;gap:30px;margin-top:40px">'
         f'<div class=a style="padding:18px 30px;border-radius:22px;background:{MINT};color:#06142B;font:800 60px Montserrat;'
         'animation:pop .35s 0.9s both">+12</div>'
         f'<div class=a style="padding:18px 30px;border-radius:22px;background:{GOLD};color:#06142B;font:800 60px Montserrat;'
         'animation:pop .35s 2.3s both">+18</div></div>')


def bar(width, colour, label, delay):
    return (f'<div class=a style="height:96px;width:{width:.0f}px;background:{colour};border-radius:16px;color:#06142B;'
            f'display:flex;align-items:center;justify-content:center;font:800 52px Montserrat;transform-origin:left;'
            f'animation:grow .5s {delay:.2f}s both">{label}</div>')


CLOSE = ('<div class="mid a" style="animation:in .4s both">Closing speed</div>'
         '<div style="display:flex;margin-top:40px">' + bar(12 * KM * 1.6, MINT, "12", 0.5)
         + bar(18 * KM * 1.6, GOLD, "18", 1.0) + '</div>'
         '<div class="big a" style="margin-top:50px;animation:pop .4s 1.8s both">= <span class=mint>30</span> km/h</div>'
         '<div class="mid a" style="margin-top:40px;animation:in .4s 2.6s both">every hour, 30 km closer</div>')

mA, mB = move("fA", 0, 24 * KM, 2.2, 0.6), move("fB", 60 * KM, 24 * KM, 2.2, 0.6)
MEET = ('<div class="big a" style="animation:in .4s both">60 ÷ 30 = <span class=mint>2</span></div>' + mA[0] + mB[0]
        + road(rider(MINT, "12", 0, mA[1]) + rider(GOLD, "18", 60 * KM, mB[1]),
               f'<div class=a style="position:absolute;left:{24 * KM - 120:.0f}px;width:240px;top:-120px;'
               f'text-align:center;font:800 44px Montserrat;color:#fff;animation:pop .4s 2.9s both">meet!</div>',
               ticks=(0, 24, 60))
        + '<div class="mid a" style="margin-top:30px;animation:in .4s 3.2s both">24 + 36 = 60 ✓</div>'
        + f'<div class=a style="margin-top:50px;animation:pop .4s 4.6s both">{bubbles("B")}</div>')

SHORT = ('<div class="mid mint a" style="animation:in .4s both">Shortcut</div>'
         '<div class="mid a" style="margin-top:50px;animation:in .4s .8s both">→ ← &nbsp;toward</div>'
         '<div class="big a" style="margin-top:10px;animation:pop .4s 1.6s both">add speeds</div>'
         '<div class="mid a" style="margin-top:70px;animation:in .4s 2.8s both">→ → &nbsp;same way</div>'
         '<div class="big a" style="margin-top:10px;animation:pop .4s 3.6s both">subtract</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Two cyclists start at the two ends of a sixty kilometer road and ride toward each other. "
         "When do they meet?", HOOK, sfx=[("pop", 0.3), ("pop", 1.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 92px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("Ten is the trap. You only subtract speeds when one cyclist chases the other.", TRAP,
         sfx=[("thump", 0.9), ("pop", 1.3), ("pop", 2.6)], min_len=3.6),
    Beat("In the first hour, one cyclist covers twelve and the other covers eighteen.", HOUR1,
         sfx=[("pop", 0.9), ("pop", 2.3), ("pop", 4.0)], min_len=4.6),
    Beat("Together they close thirty every hour.", CLOSE,
         sfx=[("pop", 0.5), ("pop", 1.0), ("ding", 1.8)], min_len=3.4),
    Beat("Sixty divided by thirty is two. So it is answer B.", MEET,
         sfx=[("pop", 0.6), ("pop", 2.9), ("ding", 4.6)], min_len=5.4),
    Beat("Shortcut. Toward each other, add the speeds. Same direction, subtract them.", SHORT,
         sfx=[("pop", 0.8), ("pop", 1.6), ("pop", 2.8), ("ding", 3.6)]),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "60-Second Challenge", "60 km apart.<br>When do<br>they meet?", 118)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=197)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
