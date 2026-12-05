"""Reel 2026-12-08-r2, series Data Sufficiency: is the median of 3, 7 and x greater than 5? Data Insights. Voiced
af_heart (speed 0.9), score v1, v2 style with the 4 Dec retention rules (25 to 40 s; question and promise at frame 0;
answer right after the 10 s timer; the solve in quick beats; the trap in one line).

Weekly plan (docs/daily/daily-run.md 0.5): Tuesday 21:00 Reel = GMAT question (a different section from the 12:30
Quant trick).
Original question for 805 Score Lab: is the median of the three numbers 3, 7 and x greater than 5?
(1) x > 6  (2) x < 9.  Answer A, verified in build/items/2026-12-08-r2.py (worlds over x in steps of 1/4).
(1): if 6 < x <= 7 the median is x; if x > 7 it is 7. Both above 5: sufficient.
(2): x = 0 gives median 3 (no); x = 8 gives 7 (yes): not sufficient.
Trap: C, using both statements when (1) alone already answers. Difficulty: our estimate, medium.
Quality-log next step applied (7 Dec r3: number line labels sat close to the chips): number labels sit 50 px below
the line, chips 64 px wide so neighbouring values never overlap; hook chips static at frame 0.
Built by the 3-day buffer run 5 Dec.
Usage: python3 posts/2026-12-08-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, cover, ds_key, follow_card, strike, think_scene

ID = "2026-12-08-r2"
GOLD = "#ffd166"
med = lambda x: sorted([3, 7, x])[1]
assert med(6.5) == 6.5 and med(8) == 7 and med(0) == 3 and med(100) == 7
assert all(med(6 + k / 100) > 5 for k in range(1, 2000))


def line(points, shade=None, delay=0.3, static=False):
    """Number line 0 to 10 (800 px). points: (value, label, colour, delay). shade: (from, to, colour)."""
    px = lambda v: 44 + v * 78
    ticks = "".join(f'<div style="position:absolute;left:{px(v) - 2}px;top:96px;width:4px;height:28px;background:#888"></div>'
                    f'<div style="position:absolute;left:{px(v) - 30}px;top:170px;width:60px;text-align:center;'
                    f'font:700 40px Inter;color:#aaa">{v}</div>' for v in range(0, 11))
    sh = ''
    if shade:
        a, b, col = shade
        sh = (f'<div class=a style="position:absolute;left:{px(a)}px;top:100px;width:{px(b) - px(a)}px;height:20px;'
              f'background:{col};border-radius:10px;opacity:.8;transform-origin:left;animation:grow .6s {delay:.2f}s both"></div>')
    anim = (lambda d: "") if static else (lambda d: f"animation:pop .35s {d:.2f}s both")
    dots = "".join(f'<div class=a style="position:absolute;left:{px(v) - 32}px;top:6px;width:64px;text-align:center;'
                   f'{anim(d)}"><div style="padding:6px 0;border-radius:18px;background:{c};'
                   f'color:#06142B;font:800 44px Montserrat">{lab}</div></div>' for v, lab, c, d in points)
    return (f'<div style="position:relative;width:860px;height:240px;margin-top:40px">'
            f'<div style="position:absolute;left:44px;top:106px;width:780px;height:8px;background:#555;border-radius:4px"></div>'
            f'{sh}{ticks}{dots}</div>')


QTEXT = ('<div style="font:700 64px/1.3 Inter">Is the median of<br><span class=mint>3, 7 and x</span> greater than 5?</div>'
         '<div style="font:800 64px Montserrat;margin-top:30px">(1) x &gt; 6</div>'
         '<div style="font:800 64px Montserrat;margin-top:14px">(2) x &lt; 9</div>')

HOOK = ('<span class=chip style="font-size:52px;width:fit-content;background:' + GOLD + ';color:#06142B">'
        'No algebra needed</span><div style="margin-top:36px">' + QTEXT + '</div>'
        + line([(3, "3", "#fff", 0), (7, "7", "#fff", 0)], static=True))

ANSWER = ('<div class="big a" style="font-size:150px;animation:pop .4s both">Answer: <span class=mint>A</span></div>'
          '<div class="mid a" style="margin-top:30px;animation:in .4s .5s both">(1) alone is enough.</div>'
          '<div style="margin-top:30px">' + ds_key(highlight="A", animate=False) + '</div>')

S1 = ('<div class="mid a" style="animation:in .3s both">(1) x &gt; 6</div>'
      + line([(3, "3", "#fff", 0.1), (7, "7", "#fff", 0.1), (9, "x", GOLD, 1.0)], (6, 10, MINT), 0.4)
      + '<div class="mid a" style="margin-top:40px;animation:in .3s 1.8s both">Middle = x or 7</div>'
      + '<div class="big a" style="font-size:120px;margin-top:30px;animation:pop .4s 3.0s both">Above 5: <span class=mint>yes</span></div>')

S2 = ('<div class="mid a" style="animation:in .3s both">(2) x &lt; 9</div>'
      + line([(3, "3", "#fff", 0.1), (7, "7", "#fff", 0.1), (0, "x", RED, 0.8), (8, "x", MINT, 2.4)], (0, 9, "#7aa7ff"), 0.3)
      + '<div class=a style="font:800 64px Montserrat;margin-top:40px;animation:in .3s 1.2s both">x = 0: middle 3 '
        f'<span style="color:{RED}">no</span></div>'
      + '<div class=a style="font:800 64px Montserrat;margin-top:20px;animation:in .3s 2.8s both">x = 8: middle 7 '
        '<span class=mint>yes</span></div>'
      + '<div class="mid a" style="margin-top:40px;animation:pop .4s 3.6s both">Not enough.</div>')

TRAP = ('<div class="big a" style="font-size:130px;animation:in .3s both">Trap: <span style="position:relative">C'
        + strike(0.6, 14) + '</span></div>'
        '<div class="mid a" style="margin-top:30px;animation:in .3s 1.0s both">(1) already answered it. Stop there.</div>'
        + '<div style="margin-top:10px">' + ds_key(highlight="A", cross="C", animate=False) + '</div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("Is the median of three, seven and x greater than five? No algebra needed.", HOOK, sfx=[("pop", 0.0)],
         min_len=3.0),
    Beat("Which statements are enough?", '<div class="mid a" style="animation:in .4s both">Enough to answer?</div>'
         + ds_key(), sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QTEXT, 10, delay=1.6, note=NOTE), think=10),
    Beat("So it is answer A, because statement one alone is enough.", ANSWER, sfx=[("ding", 0.3)], min_len=2.4),
    Beat("If x is above six, the middle number is x or seven. Either way, above five.", S1,
         sfx=[("pop", 1.0), ("pop", 1.8), ("ding", 3.0)], min_len=3.6),
    Beat("Statement two lets x be zero, and the middle is three. Or eight, and it is seven. Not enough.", S2,
         sfx=[("thump", 1.2), ("pop", 2.8), ("pop", 3.6)], min_len=4.0),
    Beat("Using both statements is the trap. One already answered it.", TRAP, sfx=[("thump", 0.6)], min_len=2.6),
    Beat("Follow for a new question every day.", follow_card("A"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("forest", "Data Sufficiency", "Median of<br>3, 7 and x?", 124)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=241)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
