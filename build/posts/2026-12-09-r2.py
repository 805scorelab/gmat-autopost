"""Reel 2026-12-09-r2, series Meme: "Expectation vs reality: I'll skip the break". Voiced af_heart (speed 0.9),
score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 21:00 Reel = meme. Original expectation-vs-reality format drawn
by us (split panels, simple shape faces, a section timeline). No meme images, no real people, no characters, no logos.
Nobody is mocked for a score.
Facts (docs/exam-facts.md, GMAC sources 1 to 3): 3 sections of 45 min each, 2 hours 15 minutes of testing, one
optional 10-minute break. 2 sections = 90 minutes (asserted). We do not say where the break sits.
Takeaway (advice, no statistic): sit at least one full timed practice test with the break, so test day is not the
first time you focus that long.
Quality-log next step applied (8 Dec r3: the hook line wrapped "you" alone): hook text 2 lines at 72 px; hook panels have no entry animation, so all of the hook is on screen at frame 0.
First cut ran 22.8 s; added the 'use the 10 minutes' beat. Built by the 3-day buffer run 6 Dec.
Usage: python3 posts/2026-12-09-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, follow_card

ID = "2026-12-09-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
assert 3 * 45 == 135 == 2 * 60 + 15 and 2 * 45 == 90

CSS = ('<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}'
       '@keyframes melt{0%{transform:scaleY(1)}100%{transform:scaleY(.82) translateY(20px)}}'
       '@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}</style>')


def face(mood, size=300, delay=0.0):
    col = {"proud": MINT, "melt": GOLD, "calm": MINT}[mood]
    if mood == "melt":
        eyes = ('<path d="M55 85 l30 10 M145 85 l-30 10" stroke="#111" stroke-width="10" stroke-linecap="round"/>')
        mouth = '<path d="M65 140 q10 -15 20 0 q10 15 20 0 q10 -15 20 0 q10 15 20 0" stroke="#111" stroke-width="9" fill="none"/>'
        anim = f"melt 1.6s {delay:.2f}s ease-in both"
    else:
        eyes = '<circle cx="70" cy="85" r="10" fill="#111"/><circle cx="130" cy="85" r="10" fill="#111"/>'
        mouth = '<path d="M60 125 q40 40 80 0" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round"/>'
        anim = f"bob 2s {delay:.2f}s ease-in-out infinite both"
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" style="animation:{anim}">'
            f'<circle cx="100" cy="100" r="90" fill="{col}"/>{eyes}{mouth}</svg>')


def panel(title, body, col):
    return (f'<div style="flex:1;border:5px solid {col};border-radius:30px;padding:22px;text-align:center"><div style="font:800 48px Montserrat;color:{col}">{title}</div>'
            f'<div style="margin-top:16px">{body}</div></div>')


def card(text, col, delay=0.0, size=72):
    return (f'<div class=a style="border:5px solid {col};border-radius:30px;padding:24px 32px;margin-top:28px;'
            f'font:800 {size}px/1.2 Montserrat;animation:pop .4s {delay:.2f}s both">{text}</div>')


HOOK = (CSS + '<span class=chip style="font-size:40px;display:inline-block;width:fit-content">Meme · GMAT</span>'
        '<div style="font:800 72px/1.25 Montserrat;margin-top:30px">"I\'ll skip<br>the <span class=mint>break</span>."</div>'
        '<div style="display:flex;gap:28px;margin-top:50px">'
        + panel("Expectation", face("proud", 280)
                + '<div style="font:700 40px Inter;margin-top:10px">Minute 1</div>', MINT)
        + panel("Reality", face("melt", 280, 1.2)
                + '<div style="font:700 40px Inter;margin-top:10px">Minute 90</div>', GOLD)
        + '</div>')


def block(label, mins, col, delay):
    return (f'<div class=a style="flex:{mins};background:{col};color:#06142B;border-radius:20px;padding:22px 0;'
            f'text-align:center;font:800 44px Montserrat;animation:pop .35s {delay:.2f}s both">{label}</div>')


FACT = (CSS + '<div class="mid mint a" style="animation:in .4s both">The real clock</div>'
        '<div class="big a" style="font-size:120px;margin-top:30px;animation:pop .4s .3s both">2 h 15 min</div>'
        '<div class="mid a" style="margin-top:10px;animation:in .3s .8s both">of testing</div>'
        '<div style="display:flex;gap:12px;margin-top:50px">'
        + block("45", 45, MINT, 1.2) + block("45", 45, GOLD, 1.6) + block("45", 45, BLUE, 2.0) + '</div>'
        + card('+ one <span class=mint>optional</span><br>10-minute break', "#fff", 2.6, 72))

FIX = (CSS + '<div class="big a" style="font-size:100px;animation:in .4s both">The fix</div>'
       + card('Sit one full<br><span class=mint>timed</span> practice test', MINT, 0.8, 72)
       + card('Take the break<br>like on test day', "#fff", 2.2, 72)
       + '<div style="margin-top:30px">' + face("calm", 280, 3.0) + '</div>')

USE = (CSS + '<div class="mid mint a" style="animation:in .4s both">Use the 10 minutes</div>'
       + card('1. Stand up', MINT, 0.5, 72) + card('2. Breathe', GOLD, 1.3, 72) + card('3. Reset', BLUE, 2.1, 72))

WHY = (CSS + '<div class="mid mint a" style="animation:in .4s both">Why</div>'
       + card('Test day should not<br>be the first time<br>you focus for<br><span class=mint>2 h 15 min</span>.', "#fff", 0.5, 64))

beats = [
    Beat("Me, before test day. I will skip the break. Me, an hour and a half later.", HOOK, sfx=[("pop", 0.0), ("thump", 1.4)],
         min_len=3.4),
    Beat("The real clock is two hours and a quarter of testing. Plus one optional ten minute break.", FACT,
         sfx=[("pop", 0.3), ("pop", 1.2), ("pop", 1.6), ("pop", 2.0), ("ding", 2.6)], min_len=4.4),
    Beat("The fix. Sit one full timed practice test, and take the break like on test day.", FIX,
         sfx=[("pop", 0.8), ("pop", 2.2), ("ding", 3.0)], min_len=4.2),
    Beat("Use the break. Stand up, breathe, and reset.", USE,
         sfx=[("pop", 0.5), ("pop", 1.3), ("pop", 2.1)], min_len=3.2),
    Beat("Test day should not be the first time you focus that long.", WHY, sfx=[("pop", 0.5)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Meme", "\"I'll skip<br>the break\"", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=263)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
