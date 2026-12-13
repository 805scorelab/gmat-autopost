"""Reel 2026-12-16-r2, series Meme: chat bubbles, "Me: I'll fix all my bookmarked answers at the end" /
"GMAT: you can change 3 answers per section". Voiced af_heart (speed 0.9), score v1, v2 style.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 21:00 Reel = meme. Original chat-bubble format drawn by us
(bubbles, simple shape face, bookmark shapes). No meme images, no real people, no characters, no logos. Nobody is
mocked for a score.
Exam fact used (docs/exam-facts.md, GMAC source [3]): you may review any question in a section and change up to 3
answers per section. Takeaway (advice, no statistic): answer each question as if it is final; bookmark only the ones
you could really fix; spend the 3 changes on clear mistakes.
Different from the 1 Dec meme carousel (2-minute guess rule): this one is about bookmarks versus the 3 changes.
Quality-log next steps applied: hook fully on screen at frame 0 (no entry animation on the first bubbles).
Built by the 3-day buffer run 13 Dec.
Usage: python3 posts/2026-12-16-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, follow_card

ID = "2026-12-16-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
N_MARKS, N_EDITS = 7, 3
assert N_MARKS - N_EDITS == 4

CSS = ('<style>@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}'
       '@keyframes shake{0%,100%{transform:rotate(0)}25%{transform:rotate(-6deg)}75%{transform:rotate(6deg)}}</style>')


def bubble(who, text, side, col, ink="#06142B", delay=None, size=58):
    anim = "" if delay is None else f"animation:pop .4s {delay:.2f}s both;"
    align = "flex-end" if side == "right" else "flex-start"
    return (f'<div style="display:flex;flex-direction:column;align-items:{align};margin-top:26px">'
            f'<div style="font:700 34px Inter;opacity:.7;margin-bottom:8px">{who}</div>'
            f'<div class=a style="{anim}max-width:720px;padding:26px 34px;border-radius:36px;background:{col};color:{ink};'
            f'font:800 {size}px/1.2 Montserrat">{text}</div></div>')


def face(size=200, delay=0.0):
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" style="animation:shake .5s {delay:.2f}s ease-in-out infinite both">'
            f'<circle cx="100" cy="100" r="90" fill="{GOLD}"/><circle cx="70" cy="85" r="16" fill="#fff" stroke="#111" stroke-width="6"/>'
            '<circle cx="130" cy="85" r="16" fill="#fff" stroke="#111" stroke-width="6"/><circle cx="70" cy="85" r="5" fill="#111"/>'
            '<circle cx="130" cy="85" r="5" fill="#111"/><ellipse cx="100" cy="145" rx="20" ry="24" fill="#111"/></svg>')


def mark(col, delay, crossed=False):
    x = (f'<div class=a style="position:absolute;left:-6px;right:-6px;top:50%;height:10px;background:{RED};'
         f'transform:rotate(-30deg);animation:in .2s {delay + 0.6:.2f}s both"></div>') if crossed else ""
    return (f'<div class=a style="position:relative;animation:pop .3s {delay:.2f}s both">'
            f'<svg width="96" height="130" viewBox="0 0 96 130"><path d="M8 4 h80 v120 l-40 -30 l-40 30 z" fill="{col}"/></svg>{x}</div>')


HOOK = (CSS + '<span class=chip style="font-size:40px;display:inline-block;width:fit-content">Meme · GMAT</span>'
        + bubble("Me, halfway through Quant", "I'll fix every hard one at the end.", "right", BLUE)
        + bubble("The GMAT", "You can change 3 answers per section.", "left", "#fff")
        + '<div style="display:flex;justify-content:center;margin-top:40px">' + face(230) + '</div>')

MARKS = ('<div class="mid a" style="animation:in .3s both">Saved for later: 7. Changes: 3.</div>'
         '<div style="display:flex;flex-wrap:wrap;gap:22px;margin-top:50px">'
         + "".join(mark(MINT if k < N_EDITS else "#555", 0.3 + 0.25 * k, crossed=k >= N_EDITS) for k in range(N_MARKS))
         + '</div>'
         f'<div class="mid a" style="margin-top:50px;color:{RED};animation:in .3s 2.6s both">4 stay as they are</div>')


def card(text, col, delay=0.0, size=66):
    return (f'<div class=a style="border:5px solid {col};border-radius:30px;padding:24px 32px;margin-top:28px;'
            f'font:800 {size}px/1.2 Montserrat;animation:pop .4s {delay:.2f}s both">{text}</div>')


FIX = ('<div class="mid mint a" style="animation:in .4s both">The fix</div>'
       + card('Answer each one<br>as if it is <span class=mint>final</span>.', MINT, 0.4)
       + card('Save for later only<br>what you could <span style="color:' + GOLD + '">really fix</span>.', GOLD, 1.8)
       + card('Use the 3 changes on<br><span style="color:' + BLUE + '">answers you know are wrong</span>.', BLUE, 3.2))

beats = [
    Beat("Me, halfway through Quant: I will fix every hard one at the end. The GMAT: you can change three answers per section.",
         HOOK, sfx=[("pop", 0.0), ("thump", 3.0)], min_len=4.4),
    Beat("Saved for later: seven. Changes allowed: three. So four of them stay exactly as they are.", MARKS,
         sfx=[("pop", 0.3 + 0.25 * k) for k in range(N_MARKS)] + [("thump", 2.6)], min_len=3.8),
    Beat("The fix. Answer each question as if it is final. Save for later only what you could really fix. Then use the three changes on answers you know are wrong.",
         FIX, sfx=[("pop", 0.4), ("pop", 1.8), ("pop", 3.2)], min_len=5.0),
    Beat("Follow for a new question every day.", follow_card(), sfx=[("pop", 0.6), ("ding", 2.3)], pad_after=1.2),
]

COVER = cover("forest", "Meme", "I'll fix it<br>at the end", 116)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=397)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
