"""Reel 2026-12-10-r3, TRIAL Reel (18:00, trial_params SS_PERFORMANCE, no grid position), series Critical Reasoning:
assumption, a café opens an hour earlier. Verbal (weekly plan: Thursday 18:00 = Verbal question). Voiced af_heart
(speed 0.9), score v1, v2 style, 10 s solving time, 4 Dec retention rules.

Original question for 805 Score Lab:
  Maple Lane Café will open at 6 a.m. instead of 7 a.m. Its owner expects morning sales to rise.
  The owner's expectation depends on which assumption?
  (A) Some people would buy from the café between 6 and 7 a.m.
  (B) Most of the café's customers live nearby.
  (C) The café's coffee costs less than its rivals' coffee.
  (D) Customers who now come at 7 a.m. will start coming at 6 a.m.
  (E) The café will add new breakfast items.
Answer A. Negation test: if nobody would buy between 6 and 7 a.m., the extra hour adds no sales and the expectation
has no support. So A is required.
Why each wrong choice fails:
  B: where customers live is not needed; sales could rise either way.
  C: price versus rivals is not part of the argument.
  D: the trap. Not required, and it would only move sales from 7 to 6 a.m., not add any.
  E: new items are a different reason for sales to rise; the argument rests on the extra hour.
Only A survives the negation test, so no second choice is defensible. Difficulty: our estimate, easy to medium.
Hook test (trial): a 10-word spoken hook with a clock scene at frame 0 (9 Dec r3 next step: trial hooks at 10 spoken
words or fewer). Built by the 3-day buffer run 7 Dec.
Usage: python3 posts/2026-12-10-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-10-r3"
GOLD = "#ffd166"
CHOICES = [("A", "Some people would buy from the café between 6 and 7 a.m."),
           ("B", "Most of the café's customers live nearby."),
           ("C", "The café's coffee costs less than its rivals' coffee."),
           ("D", "Customers who now come at 7 a.m. will start coming at 6 a.m."),
           ("E", "The café will add new breakfast items.")]
SHORT = [("A", "Someone buys between 6 and 7."),
         ("B", "Customers live nearby."),
         ("C", "Cheaper coffee than rivals."),
         ("D", "7 a.m. regulars come at 6."),
         ("E", "New breakfast items.")]
assert len("Open an hour earlier, sell more? What must be true?".split()) <= 10


def clock(hour_deg, delay=0.0, size=360, still=False):
    return ('<style>@keyframes hand{from{transform:rotate(30deg)}to{transform:rotate(0deg)}}</style>'
            f'<svg class=a width="{size}" height="{size}" viewBox="0 0 200 200" style="{'' if still else f'animation:pop .4s {delay:.2f}s both'}">'
            f'<circle cx="100" cy="100" r="90" fill="none" stroke="{MINT}" stroke-width="10"/>'
            + "".join(f'<line x1="100" y1="18" x2="100" y2="30" stroke="#fff" stroke-width="6" transform="rotate({k*30} 100 100)"/>' for k in range(12))
            + '<line x1="100" y1="100" x2="100" y2="35" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'
            f'<g style="transform-origin:100px 100px;{'' if still else f'animation:hand 1.2s {delay+0.6:.2f}s ease-in-out both'}">'
            f'<line x1="100" y1="100" x2="100" y2="58" stroke="{GOLD}" stroke-width="12" stroke-linecap="round" '
            f'transform="rotate({hour_deg} 100 100)"/></g></svg>')


HOOK = ('<span class=chip style="width:fit-content;display:inline-block">Critical Reasoning · assumption</span>'
        '<div class=big style="font-size:88px;margin-top:30px">Opens at <span class=mint>6</span>, not&nbsp;7.<br>Sales rise?</div>'
        '<div style="display:flex;justify-content:center;margin-top:50px">' + clock(180, still=True) + '</div>'
        '<div class=mid style="margin-top:30px">What must be true?</div>')

QUESTION = ('<div style="font:600 40px/1.28 Inter">Maple Lane Café will open at 6 a.m. instead of 7 a.m. Its owner '
            'expects morning sales to rise.</div><div style="font:700 40px/1.28 Inter;margin-top:12px">The owner\'s '
            'expectation depends on which assumption?</div>'
            + "".join(f'<div style="font:600 36px/1.22 Inter;margin-top:14px"><b class=mint>({k})</b> {v}</div>'
                      for k, v in CHOICES))

ANSWER = ('<div class="big a" style="font-size:104px;animation:in .4s both">Answer: <span class=mint>A</span></div>'
          '<div style="margin-top:30px">' + choice_list(SHORT, highlight="A", animate=False,
                                                        font="600 50px/1.2 Inter", gap=20) + '</div>')

NEGATE = ('<div class="mid mint a" style="animation:in .3s both">Negation test</div>'
          '<div class="big a" style="font-size:84px;margin-top:40px;animation:in .3s .3s both">Nobody buys<br>from 6 to 7?</div>'
          '<div style="display:flex;justify-content:center;margin-top:40px">' + clock(180, 0.6, 300) + '</div>'
          f'<div class="big a" style="font-size:96px;margin-top:30px;color:{RED};animation:pop .35s 2.0s both">'
          'No new sales.</div>')

TRAP = ('<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span class=mint>D</span></div>'
        '<div style="display:flex;align-items:center;gap:30px;margin-top:60px">'
        f'<div class=a style="font:800 110px Montserrat;color:#fff;animation:pop .3s .4s both">7:00</div>'
        f'<div class=a style="font:800 90px Montserrat;color:{GOLD};animation:in .3s 1.0s both">→</div>'
        f'<div class=a style="font:800 110px Montserrat;color:{MINT};animation:pop .3s 1.4s both">6:00</div></div>'
        f'<div class="mid a" style="margin-top:50px;animation:in .3s 2.0s both">Same people, moved earlier.<br>'
        f'<span style="color:{RED}">Not more sales.</span></div>')

beats = [
    Beat("Open an hour earlier, sell more? What must be true?", HOOK, sfx=[("pop", 0.0), ("tick", 0.6)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(SHORT, font="600 54px/1.2 Inter", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=2.6),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6,
                                                   note="Answer right after the timer. New question daily: @805scorelab."),
         think=10),
    Beat("Someone has to buy in that new hour. So it is answer A.", ANSWER, sfx=[("ding", 0.4)], min_len=2.8),
    Beat("Negate it. If nobody buys before seven, the extra hour adds nothing.", NEGATE,
         sfx=[("pop", 0.3), ("thump", 2.0)], min_len=3.2),
    Beat("The trap is answer D. Same buyers, just earlier, is not more sales.", TRAP,
         sfx=[("pop", 0.4), ("pop", 1.4), ("thump", 2.0)], min_len=3.2),
    Beat("Follow for a new question every day.", follow_card("A"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "Critical Reasoning", "Opens an hour<br>earlier. Sales<br>rise?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=271)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
