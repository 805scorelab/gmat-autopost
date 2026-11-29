"""Reel 2026-12-01-r2, series 60-Second Challenge: Critical Reasoning strengthen, office park shuttle. Verbal. Voiced,
score v1, v2 style (10 s solving time, owner 28 Nov: also for Verbal).

Original question for 805 Score Lab:
  Last spring, a city started a free shuttle from its train station to a large office park. Since then, a quarter
  fewer cars park there each day. The city concludes that the shuttle got many workers to stop driving to work.
  Which choice most strengthens the conclusion?
  (A) Riders say the shuttle seats are comfortable.
  (B) The number of people working at the park has not fallen since last spring.
  (C) The shuttle also stops at a shopping mall.
  (D) Gas prices in the city rose sharply last spring.
  (E) Some park workers live close enough to walk.
Answer B. The obvious other explanation for fewer cars is fewer workers; B rules it out, so the drop is more likely
to come from workers who stopped driving.
Why each wrong choice fails:
  A: comfort says nothing about whether riders used to drive.
  C: a mall stop has no bearing on how park workers commute.
  D: the trap. It is relevant, but it points the other way: rising gas prices are another reason to stop driving,
     so it weakens the link to the shuttle.
  E: walkers lived nearby before the shuttle too; it explains no change.
Only B strengthens, so no second choice is defensible. Difficulty: our estimate, medium.
Quality-log next step applied (30-r2 row: 16 grey icons read as clutter): the car lot shows 8 cars and the 2 that
leave fade one at a time.
Rebuilt 29 Nov 2026: narrator EMMA (bf_emma) and 10 s solving time (owner, 28 Nov).
Usage: python3 posts/2026-12-01-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-01-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
CHOICES = [("A", "Riders say the shuttle seats are comfortable."),
           ("B", "The number of people working at the park has not fallen since last spring."),
           ("C", "The shuttle also stops at a shopping mall."),
           ("D", "Gas prices in the city rose sharply last spring."),
           ("E", "Some park workers live close enough to walk.")]
assert 8 * 3 // 4 == 6      # 8 cars, a quarter fewer: 6 remain

CSS = ('<style>@keyframes leave{0%{opacity:1;transform:none}100%{opacity:.12;transform:translateX(60px)}}'
       '@keyframes drive{0%{transform:translateX(-40px)}50%{transform:translateX(40px)}100%{transform:translateX(-40px)}}'
       '@keyframes fadeb{from{opacity:1}to{opacity:.3}}</style>')


def car(col="#ddd", w=150, anim=""):
    return (f'<svg class=a width="{w}" height="{w * 0.55:.0f}" viewBox="0 0 160 88" style="{anim}">'
            f'<path d="M14 54 L30 26 Q34 18 44 18 L112 18 Q122 18 128 26 L146 54 Z" fill="{col}"/>'
            f'<rect x="6" y="50" width="148" height="22" rx="10" fill="{col}"/>'
            f'<circle cx="42" cy="74" r="12" fill="#111" stroke="{col}" stroke-width="5"/>'
            f'<circle cx="118" cy="74" r="12" fill="#111" stroke="{col}" stroke-width="5"/></svg>')


def bus(w=300, anim="animation:drive 3s ease-in-out infinite both"):
    return (f'<svg class=a width="{w}" height="{w * 0.5:.0f}" viewBox="0 0 300 150" style="{anim}">'
            f'<rect x="10" y="14" width="280" height="104" rx="22" fill="{MINT}"/>'
            + "".join(f'<rect x="{30 + i * 62}" y="32" width="46" height="40" rx="8" fill="#06142B"/>' for i in range(4))
            + '<circle cx="70" cy="122" r="18" fill="#111" stroke="#BFFBD1" stroke-width="6"/>'
            '<circle cx="230" cy="122" r="18" fill="#111" stroke="#BFFBD1" stroke-width="6"/>'
            '<text x="150" y="105" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="24" '
            'fill="#06142B">FREE</text></svg>')


def lot(leave_at=None):
    """8 cars in 2 rows; the last 2 fade out one at a time (a quarter fewer)."""
    out = '<div style="display:grid;grid-template-columns:repeat(4,170px);gap:20px 26px">'
    for i in range(8):
        anim = (f"animation:leave .8s {leave_at + (i - 6) * 0.7:.2f}s both" if leave_at is not None and i >= 6 else "")
        out += car(anim=anim)
    return out + '</div>'


def box(text, color, anim=""):
    return (f'<div class=a style="padding:22px 30px;border:7px solid {color};border-radius:26px;'
            f'font:800 54px Montserrat;color:{color};{anim}">{text}</div>')


STIM = (CSS + '<div class=big style="font-size:88px">Strengthen it.</div>'
        f'<div style="margin-top:30px">{bus()}</div>'
        f'<div style="margin-top:30px">{lot(leave_at=2.0)}</div>'
        '<div class="mid a" style="font-size:52px;line-height:1.24;margin-top:34px">Free shuttle starts.<br>'
        '<span class=mint>A quarter fewer cars</span> park each day.</div>')

QUESTION = ('<div style="font:600 36px/1.28 Inter">Last spring, a city started a free shuttle from its train station '
            'to a large office park. Since then, a quarter fewer cars park there each day. The city concludes that '
            'the shuttle got many workers to stop driving to work.</div>'
            '<div style="font:700 36px/1.28 Inter;margin-top:12px">Which choice most strengthens the conclusion?</div>'
            + "".join(f'<div style="font:600 36px/1.25 Inter;margin-top:16px"><b class=mint>({k})</b> {v}</div>' for k, v in CHOICES))

OTHER = (CSS + box("Shuttle", MINT) + '<div class=a style="font:800 80px Montserrat;margin:4px 0 4px 60px">↓</div>'
         + box("Fewer cars", "#fff")
         + '<div class=a style="display:flex;gap:30px;align-items:center;margin-top:60px;animation:in .4s 1.8s both">'
         + box("Fewer workers?", GOLD, "animation:shake .5s 2.2s both")
         + '</div><p class=a style="margin-top:40px;animation:in .4s 2.8s both">Same drop, '
         '<span style="color:#ffd166">no shuttle needed</span>.</p>')

RULED_OUT = (CSS + '<div class="mid a" style="animation:in .4s both">Choice B</div>'
             '<div style="display:flex;gap:16px;flex-wrap:wrap;margin-top:30px">'
             + "".join(f'<svg class=a width="80" height="110" viewBox="0 0 80 110" style="animation:pop .3s '
                       f'{0.4 + i * 0.1:.2f}s both"><circle cx="40" cy="26" r="22" fill="#fff"/>'
                       f'<rect x="12" y="54" width="56" height="54" rx="20" fill="#fff"/></svg>' for i in range(8))
             + '</div><div class="mid a" style="font-size:58px;margin-top:20px;animation:in .4s 1.4s both">'
             'Workers: <span class=mint>same as before</span></div>'
             '<div style="margin-top:50px;position:relative;display:inline-block">'
             + box("Fewer workers?", GOLD, "animation:fadeb .6s 2.4s both")
             + '<span class=a style="position:absolute;left:-6px;right:-6px;top:50%;height:12px;background:#ff6b6b;'
             'transform-origin:left;animation:grow .4s 2.4s both"></span></div>'
             '<p class=a style="margin-top:40px;animation:in .4s 3.2s both">So the shuttle story '
             '<span class=mint>gets stronger</span>.</p>')

TRAP = (CSS + '<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span class=mint>D</span></div>'
        '<div style="display:flex;gap:30px;margin-top:50px">'
        + box("Shuttle", MINT, "animation:fadeb .6s 1.8s both")
        + box("Gas prices up", GOLD, "animation:in .4s .6s both") + '</div>'
        '<p class=a style="margin-top:50px;animation:in .4s 1.4s both">Another reason to stop driving.</p>'
        f'<p class=a style="margin-top:20px;animation:in .4s 2.4s both">That <span style="color:{RED}">weakens</span> '
        'the shuttle story.</p>')

beats = [
    Beat("A city starts a free shuttle to an office park. Since then, the daily count of parked cars has fallen by "
         "one quarter. The city says the shuttle got workers to stop driving. Which choice supports that best?", STIM,
         sfx=[("pop", 0.3), ("pop", 2.0), ("pop", 2.7)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick one</div>'
         + choice_list(CHOICES, font="600 42px/1.2 Inter", gap=22),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=3.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.8), think=10),
    Beat("Fewer cars could have another cause. Maybe fewer people work there now.",
         OTHER, sfx=[("pop", 1.8), ("thump", 2.2)], min_len=3.6),
    Beat("Choice B says the number of workers stayed the same. That rules out the other cause.",
         RULED_OUT, sfx=[("pop", 0.4), ("ding", 1.4), ("thump", 2.4)], min_len=3.8),
    Beat("Now the shuttle is the best reason for the drop. So it is answer B.",
         '<div class="big a" style="font-size:104px;animation:in .4s both">Answer: <span class=mint>B</span></div>'
         '<div style="margin-top:20px">' + choice_list(CHOICES, highlight="B", animate=False,
                                                       font="600 40px/1.2 Inter", gap=18) + '</div>',
         sfx=[("ding", 1.6)]),
    Beat("The trap is answer D. Higher gas prices are another reason to stop driving. That weakens the argument.",
         TRAP, sfx=[("pop", 0.6), ("thump", 1.8)]),
    Beat("Shortcut. To strengthen a cause, rule out the other causes.",
         '<div class="mid a" style="animation:in .4s both">Shortcut</div>'
         '<div class="big a" style="font-size:96px;margin-top:40px;animation:pop .5s .8s both">Strengthen =<br>'
         '<span class=mint>rule out</span><br>the rival cause</div>', sfx=[("pop", 0.8), ("ding", 2.0)]),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("paper", "60-Second Challenge", "Free shuttle.<br>Fewer cars.<br>Proof?", 116)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=163)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
