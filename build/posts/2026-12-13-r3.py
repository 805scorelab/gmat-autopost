"""Reel 2026-12-13-r3, TRIAL Reel (18:00, trial_params SS_PERFORMANCE, no grid position), series Critical Reasoning:
inference (must be true) from two nested rules. Verbal (weekly plan: Sunday 18:00 = Verbal question). Voiced af_heart
(speed 0.9), score v1, v2 style, 10 s solving time, 4 Dec retention rules.

Original question for 805 Score Lab:
  Every member of the Riverside chess club also plays in the town math league. No one in the math league is
  under 12.
  If the statements above are true, which of the following must be true?
  (A) No member of the chess club is under 12.
  (B) Everyone aged 12 or over plays in the math league.
  (C) Everyone in the math league is a member of the chess club.
  (D) Some math league players are not members of the chess club.
  (E) The chess club has more members than the math league.
Answer A. Chess club is inside the math league, and the math league is inside "12 or over", so every chess member is
12 or over.
Why each wrong choice fails:
  B: reverses the second rule; people 12 or over may skip the league.
  C: the trap. Reverses the first rule; the league may have players outside the club.
  D: possible, not required; the two groups could be exactly the same people.
  E: impossible; the club is inside the league, so it cannot be bigger.
Only A is forced, so no second choice is defensible. Difficulty: our estimate, easy to medium.
Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-13-r3.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-13-r3"
GOLD = "#ffd166"
CHOICES = [("A", "No member of the chess club is under 12."),
           ("B", "Everyone aged 12 or over plays in the math league."),
           ("C", "Everyone in the math league is a member of the chess club."),
           ("D", "Some math league players are not members of the chess club."),
           ("E", "The chess club has more members than the math league.")]
SHORT = [("A", "No chess member under 12."),
         ("B", "Everyone 12+ is in the league."),
         ("C", "All league players are in chess."),
         ("D", "Some league players skip chess."),
         ("E", "Chess club is bigger.")]

# brute-force check over small worlds: people = (age_ok, in_league, in_chess)
from itertools import product
def worlds():
    kinds = [k for k in product((0, 1), repeat=3) if (not k[2] or k[1]) and (not k[1] or k[0])]
    for n in range(1, 4):
        yield from product(kinds, repeat=n)
def holds(letter, w):
    return {"A": all(p[0] for p in w if p[2]),
            "B": all(p[1] for p in w if p[0]),
            "C": all(p[2] for p in w if p[1]),
            "D": any(p[1] and not p[2] for p in w),
            "E": sum(p[2] for p in w) > sum(p[1] for p in w)}[letter]
assert [l for l in "ABCDE" if all(holds(l, w) for w in worlds())] == ["A"]


def nest(delay=0.0, still=False, size=620):
    a = lambda d: '' if still else f'animation:pop .4s {d:.2f}s both'
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 620 620">'
            f'<g class=a style="transform-origin:310px 310px;{a(delay)}"><circle cx="310" cy="310" r="295" fill="#1b1b1b" stroke="#888" stroke-width="8"/>'
            f'<text x="310" y="80" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="44" fill="#ccc">Age 12+</text></g>'
            f'<g class=a style="transform-origin:310px 340px;{a(delay + 0.5)}"><circle cx="310" cy="345" r="205" fill="#14321f" stroke="{GOLD}" stroke-width="8"/>'
            f'<text x="310" y="240" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="40" fill="{GOLD}">Math league</text></g>'
            f'<g class=a style="transform-origin:310px 390px;{a(delay + 1.0)}"><circle cx="310" cy="395" r="105" fill="{MINT}"/>'
            '<text x="310" y="410" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="46" fill="#06142B">Chess</text></g>'
            '</svg>')


HOOK = ('<span class=chip style="width:fit-content;display:inline-block">Critical Reasoning · must be true</span>'
        '<div class=big style="font-size:66px;margin-top:30px">Every chess player is<br>in the math league.<br>'
        'The league: <span class=mint>no one under 12</span>.</div>'
        '<div style="display:flex;justify-content:center;margin-top:30px">' + nest(still=True, size=560) + '</div>')

QUESTION = ('<div style="font:600 40px/1.28 Inter">Every member of the Riverside chess club also plays in the town math '
            'league. No one in the math league is under 12.</div><div style="font:700 40px/1.28 Inter;margin-top:12px">'
            'If the statements above are true, which must be true?</div>'
            + "".join(f'<div style="font:600 36px/1.22 Inter;margin-top:14px"><b class=mint>({k})</b> {v}</div>'
                      for k, v in CHOICES))

ANSWER = ('<div class="big a" style="font-size:104px;animation:in .4s both">Answer: <span class=mint>A</span></div>'
          '<div style="margin-top:30px">' + choice_list(SHORT, highlight="A", animate=False,
                                                        font="600 50px/1.2 Inter", gap=20) + '</div>')

DRAW = ('<div class="mid mint a" style="animation:in .3s both">Draw the rules</div>'
        '<div style="display:flex;justify-content:center;margin-top:30px">' + nest(0.2, size=640) + '</div>'
        f'<div class="mid a" style="margin-top:20px;animation:in .3s 1.8s both">Chess sits inside <span class=mint>12+</span>.</div>')

TRAP = ('<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span class=mint>C</span></div>'
        '<div style="display:flex;align-items:center;gap:24px;margin-top:60px">'
        f'<div class=a style="font:800 80px Montserrat;color:{MINT};animation:pop .3s .4s both">Chess</div>'
        f'<div class=a style="font:800 80px Montserrat;color:#fff;animation:in .3s .8s both">→</div>'
        f'<div class=a style="font:800 80px Montserrat;color:{GOLD};animation:pop .3s 1.0s both">League</div></div>'
        f'<div class="mid a" style="margin-top:50px;animation:in .3s 1.6s both">The rule runs one way.<br>'
        f'<span style="color:{RED}">League → chess is not given.</span></div>')

beats = [
    Beat("Two rules about a chess club. What must be true?", HOOK, sfx=[("pop", 0.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(SHORT, font="600 54px/1.2 Inter", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=2.6),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6,
                                                   note="Answer right after the timer. New question daily: @805scorelab."),
         think=10),
    Beat("No chess player can be under twelve. So it is answer A.", ANSWER, sfx=[("ding", 0.4)], min_len=2.8),
    Beat("Draw it. Chess sits inside the league, and the league sits inside age twelve and up.", DRAW,
         sfx=[("pop", 0.2), ("pop", 0.7), ("pop", 1.2), ("ding", 1.8)], min_len=3.2),
    Beat("The trap is answer C. It runs the first rule backwards.", TRAP,
         sfx=[("pop", 0.4), ("pop", 1.0), ("thump", 1.6)], min_len=3.0),
    Beat("Follow for a new question every day.", follow_card("A"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("mint", "Critical Reasoning", "Chess club,<br>math league:<br>what must<br>be true?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=317)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
