"""Reel 2026-12-04-r2, series 60-Second Challenge: Critical Reasoning weaken, a survey taken outside an early gym
class. Verbal. Voiced EMMA, score v1, v2 style (10 s solving time, owner 28 Nov: also for Verbal).

Original question for 805 Score Lab:
  A gym asked people leaving its 6 a.m. workout class whether they exercise every day. Nine in ten said yes. The gym
  concludes that most adults in the town exercise every day.
  Which choice most weakens the conclusion?
  (A) People who attend a 6 a.m. workout class are far more likely than other adults to exercise every day.
  (B) More than 200 people answered the survey.
  (C) The gym plans to add a 7 a.m. class next month.
  (D) Some people in the class also play team sports.
  (E) The town has two other gyms.
Answer A. The conclusion is about all adults in the town, but the sample is people leaving an early workout; A says
that group exercises far more than other adults, so the 9 in 10 says little about the town.
Why each wrong choice fails:
  B: the trap. A bigger sample does not fix a sample drawn from the wrong group; if anything it makes the result
     look sturdier, so it does not weaken.
  C: a future class says nothing about how often adults exercise now.
  D: team sports among class members neither changes the 9 in 10 nor links it to the town.
  E: other gyms existing tells us nothing about how many adults exercise daily.
Only A weakens, so no second choice is defensible. Difficulty: our estimate, easy to medium.
Weekly plan: Friday 21:00 Reel = GMAT question; the 12:30 Reel is Quant, so this one is Verbal.
Quality-log next step applied (3 Dec r2: the chip stretched full width in the hook): the hook chip has
width:fit-content.
Usage: python3 posts/2026-12-04-r2.py
"""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-04-r2"
GOLD = "#ffd166"
BLUE = "#7aa7ff"
CHOICES = [("A", "People who attend a 6 a.m. workout class are far more likely than other adults to exercise every day."),
           ("B", "More than 200 people answered the survey."),
           ("C", "The gym plans to add a 7 a.m. class next month."),
           ("D", "Some people in the class also play team sports."),
           ("E", "The town has two other gyms.")]
SHORT = [("A", "Early class goers exercise far more than other adults."),
         ("B", "Over 200 people answered."),
         ("C", "A 7 a.m. class is coming."),
         ("D", "Some also play team sports."),
         ("E", "The town has two other gyms.")]


def person(col, size=64, delay=0.0, extra=""):
    return (f'<svg class=a width="{size}" height="{size}" viewBox="0 0 40 40" style="animation:pop .3s {delay:.2f}s both;{extra}">'
            f'<circle cx="20" cy="12" r="8" fill="{col}"/><path d="M5 39c0-9 7-15 15-15s15 6 15 15z" fill="{col}"/></svg>')


def town(asked=10, total=40, cols=10, delay=0.3, dim_rest_at=None, size=64):
    """total people; the first `asked` (the class) in mint, the rest grey; dim_rest_at fades the rest in later."""
    cells = ""
    for i in range(total):
        if i < asked:
            cells += person(MINT, size, delay + i * .05)
        else:
            cells += person("#777", size, (dim_rest_at if dim_rest_at is not None else delay + .6) + (i - asked) * .02)
    return f'<div style="display:grid;grid-template-columns:repeat({cols},{size}px);gap:12px">{cells}</div>'


def box(text, color, anim=""):
    return (f'<div class=a style="padding:22px 30px;border:7px solid {color};border-radius:26px;'
            f'font:800 54px Montserrat;color:{color};{anim}">{text}</div>')


CHIP = ('<span class=chip style="width:fit-content;display:inline-block">Critical Reasoning · weaken</span>')

STIM = (CHIP + '<div class=big style="font-size:92px;margin-top:30px">9 in 10 say yes.<br>The whole town?</div>'
        '<div class="mid a" style="font-size:52px;margin-top:30px;animation:in .4s .2s both">Asked: people leaving '
        'the <span class=mint>6 a.m. class</span></div>'
        f'<div style="margin-top:40px">{town(10, 40, 10, 0.6, 2.0)}</div>')

QUESTION = ('<div style="font:600 36px/1.28 Inter">A gym asked people leaving its 6 a.m. workout class whether they '
            'exercise every day. Nine in ten said yes. The gym concludes that most adults in the town exercise every '
            'day.</div><div style="font:700 36px/1.28 Inter;margin-top:12px">Which choice most weakens the '
            'conclusion?</div>'
            + "".join(f'<div style="font:600 34px/1.22 Inter;margin-top:14px"><b class=mint>({k})</b> {v}</div>'
                      for k, v in CHOICES))

WHO = ('<style>@keyframes fadeg{to{opacity:.25}}</style>'
       '<div class="mid a" style="animation:in .4s both">Who was asked?</div>'
       '<div style="display:flex;gap:40px;align-items:flex-start;margin-top:40px">'
       f'<div><div class=a style="font:800 46px Montserrat;color:{MINT};margin-bottom:16px;animation:in .3s .6s both">Asked</div>'
       + town(10, 10, 2, 0.8, size=78) + '</div>'
       f'<div><div class=a style="font:800 46px Montserrat;color:#aaa;margin-bottom:16px;animation:in .3s 1.6s both">Not asked</div>'
       + town(0, 30, 6, 1.8, size=78) + '</div></div>'
       f'<p class=a style="margin-top:40px;animation:in .4s 3.0s both">The <span class=mint>keenest</span> '
       'exercisers in town.</p>')

ANSWER = ('<div class="big a" style="font-size:104px;animation:in .4s both">Answer: <span class=mint>A</span></div>'
          '<div style="margin-top:20px">' + choice_list(SHORT, highlight="A", animate=False,
                                                        font="600 44px/1.2 Inter", gap=20) + '</div>'
          '<div style="display:flex;gap:24px;align-items:center;margin-top:50px">'
          + box("Sample", MINT, "animation:in .4s 1.4s both")
          + f'<div class=a style="font:800 80px Montserrat;color:{RED};animation:pop .3s 2.0s both">≠</div>'
          + box("Town", "#fff", "animation:in .4s 2.2s both") + '</div>')

TRAP = ('<div class="big a" style="font-size:104px;animation:in .4s both">Trap: <span class=mint>B</span></div>'
        '<div style="margin-top:40px">' + town(40, 40, 10, 0.6, size=60) + '</div>'
        f'<div class="mid a" style="margin-top:40px;animation:in .4s 2.4s both">More people,<br>'
        f'<span style="color:{RED}">same wrong place.</span></div>')

SHORTCUT = ('<div class="mid a" style="animation:in .4s both">Shortcut</div>'
            '<div class="big a" style="font-size:96px;margin-top:40px;animation:pop .5s .8s both">Survey about<br>'
            'everyone?<br><span class=mint>Check who<br>answered.</span></div>')

beats = [
    Beat("One gym asks people leaving its early morning class if they work out every day. Nine in ten say yes. "
         "It then claims that most adults in town work out daily. Which choice weakens that most?", STIM,
         sfx=[("pop", 0.6), ("pop", 2.0)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(SHORT, font="600 46px/1.2 Inter", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=3.0),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.8), think=10),
    Beat("Who was asked? Only people leaving an early workout. They are the keenest exercisers in town.", WHO,
         sfx=[("pop", 0.8), ("pop", 1.8), ("thump", 3.0)], min_len=4.0),
    Beat("Choice A says exactly that. The sample is not like the town. So it is answer A.", ANSWER,
         sfx=[("ding", 0.4), ("pop", 1.4), ("thump", 2.0)], min_len=3.6),
    Beat("The trap is answer B. Over two hundred replied, which sounds big. But a big sample from the wrong place "
         "is still the wrong sample.", TRAP, sfx=[("pop", 0.6), ("thump", 2.4)]),
    Beat("Shortcut. If a survey speaks for everyone, check who answered it.", SHORTCUT,
         sfx=[("pop", 0.8), ("ding", 2.0)]),
    Beat("Follow for a new question every day.", follow_card("A"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("paper", "60-Second Challenge", "9 in 10 said yes.<br>Whole town?", 112)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=193)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
