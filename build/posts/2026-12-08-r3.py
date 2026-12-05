"""Reel 2026-12-08-r3, series Meme, TRIAL Reel (18:00, no grid position): "POV: the GMAT lets you pick your section
order". Voiced af_heart (speed 0.9), score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Tuesday 18:00 trial Reel = meme. Hook test for the trial slot: a "POV:"
scene with a face flipping between three section cards at frame 0 (compare 3-second hold with the "Nobody:" format).
Original meme format drawn by us (POV text panel, simple shape faces, section cards). No meme images, no real people,
no characters, no logos. Nobody is mocked for a score.
Fact (docs/exam-facts.md, GMAC sources 2 and 3): the three sections may be taken in any order, 6 possible orders
(3! = 6, asserted below). Takeaway (advice, no statistic): pick your order before test day and use it in a timed
practice test, so test day is not the first time you try it.
Quality-log next step applied (6 Dec r2: the drawn shapes were small on a phone): faces at 300 px or larger, the
section cards at 84 px type; every hook element on screen at frame 0 (no animation on the hook cards).
Built by the 3-day buffer run 5 Dec.
Usage: python3 posts/2026-12-08-r3.py
"""
import itertools
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, follow_card, strike

ID = "2026-12-08-r3"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
ORDERS = list(itertools.permutations(["Q", "V", "DI"]))
assert len(ORDERS) == 6

CSS = ('<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}'
       '@keyframes look{0%,100%{transform:translateX(0)}30%{transform:translateX(-16px)}70%{transform:translateX(16px)}}'
       '@keyframes sweat{0%{transform:translateY(0);opacity:1}100%{transform:translateY(60px);opacity:0}}'
       '@keyframes shk{0%,100%{transform:translateX(0)}25%{transform:translateX(-10px)}75%{transform:translateX(10px)}}'
       '@keyframes stamp{0%{transform:scale(1.3) rotate(-14deg);opacity:0}60%{transform:scale(.92) rotate(-14deg);opacity:1}100%{transform:scale(1) rotate(-14deg);opacity:1}}'
       '</style>')


def face(mood="look", size=230, delay=0.0):
    eyes = ('<g class=a style="animation:look 1.6s %.2fs ease-in-out infinite both"><circle cx="70" cy="85" r="10" fill="#111"/>'
            '<circle cx="130" cy="85" r="10" fill="#111"/></g>' % delay)
    mouth = {"look": '<path d="M70 135 h60" stroke="#111" stroke-width="10" stroke-linecap="round"/>',
             "panic": '<ellipse cx="100" cy="140" rx="20" ry="24" fill="#111"/>',
             "calm": '<path d="M60 125 q40 40 80 0" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round"/>'}[mood]
    drop = ('' if mood != "panic" else
            f'<path class=a d="M160 40 q12 20 0 30 q-12 -10 0 -30z" fill="{BLUE}" '
            f'style="animation:sweat 1.2s {delay:.2f}s linear infinite both"/>')
    col = {"look": GOLD, "panic": GOLD, "calm": MINT}[mood]
    anim = "shk .5s" if mood == "panic" else "bob 2s"
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" '
            f'style="animation:{anim} {delay:.2f}s ease-in-out infinite both">'
            f'<circle cx="100" cy="100" r="90" fill="{col}"/>{eyes}{mouth}{drop}</svg>')


def calculator(size=300, delay=0.0):
    keys = "".join(f'<rect x="{30 + (k % 3) * 50}" y="{110 + (k // 3) * 48}" width="40" height="38" rx="8" fill="#555"/>'
                   for k in range(9))
    return (f'<svg class=a width="{size * 0.8:.0f}" height="{size:.0f}" viewBox="0 0 200 260" '
            f'style="animation:pop .4s {delay:.2f}s both"><rect x="10" y="10" width="180" height="240" rx="22" '
            f'fill="#2a2a2a" stroke="#888" stroke-width="6"/><rect x="30" y="30" width="140" height="60" rx="8" '
            f'fill="#9fb8a0"/>{keys}</svg>')


def card(text, col, delay=0.0, size=84):
    return (f'<div class=a style="border:5px solid {col};border-radius:30px;padding:26px 34px;margin-top:28px;'
            f'font:800 {size}px/1.2 Montserrat;animation:pop .4s {delay:.2f}s both">{text}</div>')



def sec(label, col):
    return (f'<div style="padding:18px 30px;border-radius:24px;background:{col};color:#06142B;'
            f'font:800 84px Montserrat">{label}</div>')


HOOK = (CSS + '<span class=chip style="font-size:40px;display:inline-block;width:fit-content">Meme · GMAT</span>'
        '<div style="font:800 72px/1.25 Montserrat;margin-top:30px">POV: the GMAT<br>lets you '
        '<span class=mint>pick the section order</span></div>'
        '<div style="display:flex;align-items:center;gap:40px;margin-top:60px">' + face("look", 300)
        + '<div style="display:flex;flex-direction:column;gap:16px">' + sec("Quant", MINT)
        + sec("Verbal", GOLD) + sec("DI", BLUE) + '</div></div>')

FLIP = (CSS + '<div class="mid a" style="animation:in .4s both">Me, the night before:</div>'
        + card('"Quant first."', "#fff", 0.4, 84)
        + card('"No. Verbal first."', GOLD, 1.6, 84)
        + card('"Actually, DI first."', BLUE, 2.8, 84)
        + '<div style="margin-top:30px">' + face("panic", 300, 3.4) + '</div>')

SIX = (CSS + '<div class="mid mint a" style="animation:in .4s both">3 sections, 6 orders</div>'
       '<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px 30px;margin-top:40px">'
       + "".join(f'<div class=a style="font:800 64px Montserrat;padding:14px 22px;border:4px solid {MINT};'
                 f'border-radius:20px;animation:pop .3s {0.4 + i * 0.45:.2f}s both">{" · ".join(o)}</div>'
                 for i, o in enumerate(ORDERS)) + '</div>')

TAKEAWAY = (CSS + '<div class="big a" style="font-size:100px;animation:in .4s both">The fix</div>'
            + card('1. Pick your order<br><span class=mint>before</span> test day', MINT, 0.8, 76)
            + card('2. Use it in a<br>timed practice test', "#fff", 2.4, 76)
            + '<div style="margin-top:30px">' + face("calm", 300, 3.4) + '</div>')

SAME = (CSS + '<div class="mid mint a" style="animation:in .4s both">Same order, every time</div>'
        + card('Practice test 1:<br><span class=mint>V · Q · DI</span>', "#fff", 0.5, 72)
        + card('Practice test 2:<br><span class=mint>V · Q · DI</span>', "#fff", 1.7, 72)
        + card('Test day:<br><span class=mint>V · Q · DI</span> ✓', MINT, 2.9, 72))

beats = [
    Beat("Point of view. The GMAT lets you pick your section order.", HOOK, sfx=[("pop", 0.3)], min_len=3.0),
    Beat("Me, the night before. Quant first. No, Verbal first. Actually, the data section first.", FLIP,
         sfx=[("pop", 0.4), ("pop", 1.6), ("pop", 2.8), ("thump", 3.4)], min_len=4.8),
    Beat("Three sections means six possible orders.", SIX,
         sfx=[("pop", 0.4 + i * 0.45) for i in range(6)], min_len=3.8),
    Beat("The fix. Pick your order before test day, and use it in a timed practice test.", TAKEAWAY,
         sfx=[("pop", 0.8), ("pop", 2.4), ("ding", 3.4)], min_len=4.6),
    Beat("Same order every time, so test day feels like one more practice run.", SAME,
         sfx=[("pop", 0.5), ("pop", 1.7), ("ding", 2.9)], min_len=4.0),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("mint", "Meme", "POV: you pick<br>the order", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=239)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
