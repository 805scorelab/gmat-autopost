"""Reel 2026-12-06-r2, series Meme: "Nobody: / Me in GMAT Quant: looking for the calculator". Voiced af_heart (rebuilt 5 Dec), score v1,
v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Sunday 21:00 Reel = meme.
Original meme format drawn by us ("Nobody:" text panel, simple shape faces, a drawn calculator with a red stamp).
No meme images, no real people, no characters, no logos. Nobody is mocked for a score.
Fact (docs/exam-facts.md, official structure): the Quant section has no calculator; Data Insights has an on-screen
calculator. Takeaway (useful and true): make friendly numbers. 25 x 48 = 25 x 4 x 12 = 100 x 12 = 1,200;
99 x 7 = 700 - 7 = 693. Checked below.
Quality-log next step applied (5 Dec r2: three score rings at 240 px too tight): no ring rows here; the two worked
examples sit one per scene at 80 px or larger.
Usage: python3 posts/2026-12-06-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, follow_card, strike

ID = "2026-12-06-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
assert 25 * 48 == 25 * 4 * 12 == 100 * 12 == 1200 and 48 == 4 * 12
assert 99 * 7 == 700 - 7 == 693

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


HOOK = (CSS + '<span class=chip style="font-size:40px;align-self:flex-start;display:inline-block;width:fit-content">Meme · Quant</span>'
        '<div style="font:800 84px/1.25 Montserrat;margin-top:30px">Nobody:</div>'
        '<div style="font:800 84px/1.25 Montserrat;margin-top:20px">Me in GMAT <span class=mint>Quant</span>:</div>'
        '<div style="display:flex;align-items:center;gap:50px;margin-top:60px">' + face("look", 300)
        + '<div style="font:800 180px Montserrat;color:#BFFBD1">?</div></div>')

NOCALC = (CSS + '<div class="mid a" style="animation:in .4s both">The calculator:</div>'
          '<div style="position:relative;margin-top:40px;width:fit-content">' + calculator(420, 0.3)
          + f'<div class=a style="position:absolute;left:0;top:160px;padding:12px 24px;border:8px solid {RED};'
            f'border-radius:18px;color:{RED};font:800 60px Montserrat;background:rgba(0,0,0,.6);'
            f'white-space:nowrap;animation:stamp .45s 1.1s both">NOT IN QUANT</div></div>'
          + f'<div class="mid a" style="margin-top:50px;animation:in .4s 2.8s both">On screen in <span class=mint>'
            f'Data Insights</span> only.</div>')

PANIC = (CSS + '<div class="mid a" style="animation:in .4s both">Then the question says:</div>'
         + card('25 × 48 = ?', "#fff", 0.6, 130)
         + '<div style="margin-top:70px">' + face("panic", 320, 1.2) + '</div>')

SPLIT = (CSS + '<div class="mid mint a" style="animation:in .4s both">Make a 100</div>'
         + card('48 = <span style="color:#ffd166">4</span> × 12', "#fff", 0.6, 92)
         + card('25 × <span style="color:#ffd166">4</span> = <span class=mint>100</span>', MINT, 2.4, 92)
         + card('100 × 12 = <span class=mint>1,200</span>', MINT, 4.2, 92)
         + '<div style="display:flex;align-items:center;gap:30px;margin-top:30px">' + face("calm", 170, 4.6) + '</div>')

ROUND = (CSS + '<div class="mid a" style="animation:in .4s both">Round, then fix</div>'
         + card('99 × 7 = ?', "#fff", 0.4, 110)
         + card('100 × 7 = 700', GOLD, 2.0, 92)
         + card('700 − 7 = <span class=mint>693</span>', MINT, 3.8, 92))

TAKEAWAY = (CSS + '<div class="big a" style="font-size:100px;animation:in .4s both">The fix</div>'
            + card('1. Look for a<br><span class=mint>10 or 100</span>', MINT, 0.8, 80)
            + card('2. Split or round', "#fff", 2.2, 80)
            + card('3. Fix the difference', GOLD, 3.4, 80))

beats = [
    Beat("Nobody. Me, in the Quant section, looking around for the calculator.", HOOK, sfx=[("pop", 0.3)],
         min_len=2.8),
    Beat("There is no calculator in Quant. You only get one on screen in the data section.", NOCALC,
         sfx=[("pop", 0.3), ("thump", 1.1), ("pop", 2.8)], min_len=3.6),
    Beat("Then the question says twenty five times forty eight.", PANIC, sfx=[("pop", 0.6), ("thump", 1.2)],
         min_len=2.8),
    Beat("Split forty eight into four times twelve. Twenty five times four is one hundred. "
         "One hundred times twelve is one thousand two hundred, done.", SPLIT,
         sfx=[("pop", 0.6), ("pop", 2.4), ("ding", 4.2)], min_len=5.0),
    Beat("Ninety nine times seven? Make it one hundred times seven, then take seven away. "
         "Six hundred ninety three, no calculator needed.", ROUND,
         sfx=[("pop", 0.4), ("pop", 2.0), ("ding", 3.8)], min_len=4.6),
    Beat("The fix. Look for a ten or a hundred. Split or round. Then fix the difference.", TAKEAWAY,
         sfx=[("pop", 0.8), ("pop", 2.2), ("ding", 3.4)]),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Meme", "Nobody:<br>Me in Quant:", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=211)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
