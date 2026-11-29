"""Reel 2026-12-02-r2, series Meme: "you found x, but the question asked for x + 2". Voiced EMMA, score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 21:00 Reel = meme.
Original meme format drawn by us (POV scene, simple shape faces, confetti, a question card that flips). No meme
images, no real people, no characters, no logos. Nobody is mocked for a score.
Takeaway (useful and true): answer the question that was asked. Second example: $50 with 20% off, the
discount is $10 but the sale price asked for is $40. Example on screen: 3x + 4 = 19 gives x = 5, but the
question asks for x + 2 = 7; a wrong choice can be the value you solved for (here 5). Checked below.
Usage: python3 posts/2026-12-02-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike

ID = "2026-12-02-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
x = (19 - 4) / 3
assert x == 5 and 3 * 5 + 4 == 19 and x + 2 == 7
assert 50 * 20 / 100 == 10 and 50 - 10 == 40
CHOICES = [("A", "3"), ("B", "5"), ("C", "6"), ("D", "7"), ("E", "9")]

CSS = ('<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}'
       '@keyframes sweat{0%{transform:translateY(0);opacity:1}100%{transform:translateY(60px);opacity:0}}'
       '@keyframes fall{0%{transform:translateY(-120px) rotate(0);opacity:0}10%{opacity:1}100%{transform:translateY(700px) rotate(540deg);opacity:0}}'
       '@keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-10px)}75%{transform:translateX(10px)}}'
       '</style>')


def face(calm=True, size=230, delay=0.0):
    mouth = ('<path d="M60 125 q40 40 80 0" stroke="#111" stroke-width="10" fill="none" stroke-linecap="round"/>'
             if calm else
             '<ellipse cx="100" cy="140" rx="20" ry="24" fill="#111"/>')
    drop = ('' if calm else
            f'<path class=a d="M160 40 q12 20 0 30 q-12 -10 0 -30z" fill="{BLUE}" '
            f'style="animation:sweat 1.2s {delay:.2f}s linear infinite both"/>')
    col = MINT if calm else GOLD
    anim = "bob 2s" if calm else "shake .5s"
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" '
            f'style="animation:{anim} {delay:.2f}s ease-in-out infinite both">'
            f'<circle cx="100" cy="100" r="90" fill="{col}"/><circle cx="70" cy="85" r="10" fill="#111"/>'
            f'<circle cx="130" cy="85" r="10" fill="#111"/>{mouth}{drop}</svg>')


def confetti(n=18, delay=0.6):
    cols = [MINT, GOLD, BLUE, "#ff6b6b"]
    bits = "".join(
        f'<span class=a style="position:absolute;left:{(i * 53) % 800}px;top:0;width:22px;height:34px;border-radius:6px;'
        f'background:{cols[i % 4]};animation:fall {1.6 + (i % 5) * 0.2:.1f}s {delay + (i % 6) * 0.25:.2f}s linear infinite both">'
        f'</span>' for i in range(n))
    return f'<div style="position:absolute;left:0;right:0;top:0;height:700px;pointer-events:none">{bits}</div>'


def card(text, col, delay=0.0, size=84):
    return (f'<div class=a style="border:5px solid {col};border-radius:30px;padding:28px 34px;margin-top:30px;'
            f'font:800 {size}px/1.2 Montserrat;animation:pop .4s {delay:.2f}s both">{text}</div>')


HOOK = (CSS + '<span class=chip style="font-size:40px;align-self:flex-start;display:inline-block;width:fit-content">Meme · Quant</span>'
        '<div class=big style="font-size:110px;margin-top:26px">POV: you<br>found <span class=mint>x</span>.</div>'
        '<div style="display:flex;align-items:center;gap:40px;margin-top:60px">' + face(True, 300)
        + '<div style="font:800 140px Montserrat;color:#BFFBD1">x = 5</div></div>')

SOLVE = (CSS + '<div style="position:relative">' + confetti()
         + card('3x + 4 = 19', "#fff", 0.2) + card('3x = 15', "#fff", 1.4)
         + card('x = <span class=mint>5</span> ✓', MINT, 2.6, 110)
         + '<div style="display:flex;align-items:center;gap:30px;margin-top:40px">' + face(True, 200, 0.3)
         + f'<div class=a style="font:800 64px Montserrat;color:{GOLD};animation:pop .4s 3.4s both">Click. Next.</div>'
           '</div></div>')

REREAD = (CSS + '<div class="mid a" style="animation:in .4s both">Then you reread the question:</div>'
          + card('What is the value of<br><span style="color:#ff6b6b">x + 2</span>?', "#ff6b6b", 1.0, 92)
          + '<div style="margin-top:60px">' + face(False, 300, 1.6) + '</div>')

CHOICE = (CSS + '<div class="mid a" style="animation:in .4s both">The choices knew.</div>'
          + choice_list(CHOICES, font="800 92px Montserrat", gap=20)
          + f'<div class=a style="margin-top:40px;font:800 70px Montserrat;animation:pop .4s 2.6s both">'
            f'<span style="position:relative;color:#ff6b6b">5 = x' + strike(3.0, 12) + '</span>'
            f'<span style="margin-left:40px" class=mint>7 = x + 2</span></div>')

PERCENT = (CSS + '<div class="mid a" style="animation:in .4s both">Same trap, percents:</div>'
           + card('$50 jacket, 20% off.<br>Sale price?', "#fff", 0.6, 76)
           + '<div style="margin-top:40px;font:800 96px Montserrat"><span class=a style="position:relative;'
             'color:#ff6b6b;animation:pop .4s 2.4s both">$10' + strike(3.6, 12) + '</span>'
           + '<span class="a mint" style="margin-left:60px;animation:pop .4s 4.6s both">$40</span></div>'
           + '<div style="margin-top:40px;font:700 54px Inter;color:#ccc"><span class=a style="animation:in .4s 2.4s both">'
             '$10 is the discount.</span><br><span class=a style="animation:in .4s 4.6s both">$50 − $10 = $40 is the price.</span></div>')

TAKEAWAY = (CSS + '<div class="big a" style="font-size:100px;animation:in .4s both">The fix</div>'
            + card('1. Underline what<br>they <span class=mint>ask for</span>', MINT, 0.8, 80)
            + card('2. Solve', "#fff", 2.2, 80)
            + card('3. Check: is this<br>what they asked?', GOLD, 3.4, 80))

beats = [
    Beat("Picture this. You just found x, and you feel unstoppable.", HOOK, sfx=[("pop", 0.3)], min_len=2.6),
    Beat("Three x plus four is nineteen. So x is five. You click five and move on.", SOLVE,
         sfx=[("pop", 0.2), ("pop", 1.4), ("ding", 2.6)]),
    Beat("Then you read the question again. It asked for x plus two.", REREAD,
         sfx=[("thump", 1.0)]),
    Beat("Five was waiting in the choices. The right answer was seven, answer D.", CHOICE,
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)] + [("thump", 3.0)]),
    Beat("Same trap with percents. The jacket costs fifty dollars, with twenty percent off. The discount is ten "
         "dollars. But they asked for the sale price. It is forty dollars.", PERCENT, sfx=[("pop", 0.6), ("thump", 3.6), ("ding", 4.6)]),
    Beat("The fix. Underline what the question asks for. Solve. Then check that your number answers it.",
         TAKEAWAY, sfx=[("pop", 0.8), ("pop", 2.2), ("ding", 3.4)]),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("mint", "Meme", "POV: you<br>found x.", 120)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=173)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
