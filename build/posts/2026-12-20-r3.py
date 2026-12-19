"""Reel 2026-12-20-r3, EXPERIMENT Reel (18:00, no grid position), series Critical Reasoning: strengthen a
cause-and-effect argument. Verbal (weekly plan: Sunday 18:00 = Verbal question). Voiced af_heart (speed 0.9),
score v1, v3 standard; cover ground = the day's r1 ground (mint).
Experiment variable (docs/daily/experiments.md): ON-SCREEN CAPTION STYLE. Captions are drawn larger (104 px body
instead of 84) and in shorter phrases (at most 3 words on screen at a time instead of 7), via the opt-in
caption_px / caption_words knobs of reel3.render (added 19 Dec, defaults unchanged). Everything else follows the
standard. The control (r1) keeps the default captions; it is a Quant trick because the weekly plan fixes Sunday
18:00 as Verbal, so compare also with the 13 and 17 Dec Verbal r3s (default captions).

Original question for 805 Score Lab:
  A city museum began offering free entry on Thursday evenings. In the following month, its Thursday evening visits
  doubled. The director concludes that free entry caused the rise.
  Which of the following, if true, most strengthens the director's conclusion?
  (A) Entry used to cost $12.
  (B) At a nearby museum that kept charging, Thursday evening visits did not change that month.
  (C) A popular new exhibit opened at the museum that same month.
  (D) Some Thursday visitors still made a donation.
  (E) Thursday visitors also stayed longer.
Answer B: it rules out a general rise that month (season, weather, a city event), which leaves free entry as the
likelier cause.
Why each wrong choice fails:
  A: the old price says nothing about whether the price change caused the rise.
  C: weakens: another cause at the same time.
  D: donations do not bear on why more people came.
  E: the trap. It sounds like good news about free nights, but how long visitors stay says nothing about why more of
     them came.
Only B rules out a rival explanation, so no second choice is defensible. Difficulty: our estimate, easy to medium.
Quality-log next steps applied: cols=1 for the Verbal countdown with choices of 30 characters or fewer (17 Dec r3);
every spoken line tested with voice.say before the full render (19 Dec r2).
Built by the Reels task 19 Dec.
Usage: python3 posts/2026-12-20-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-20-r3"
CHOICES = [("A", "Entry used to cost $12."),
           ("B", "Nearby paid museum: no change."),
           ("C", "A big new exhibit opened then."),
           ("D", "Some visitors still donated."),
           ("E", "Visitors stayed longer too.")]
assert [k for k, _ in CHOICES] == list("ABCDE") and all(len(t) <= 30 for _, t in CHOICES)

beats = [
    Beat(say='A museum went free on Thursday nights, and the crowd doubled. Can you prove the free entry did it?',
         show='A museum went *free* on Thursday nights, and the crowd *doubled.* Can you prove the free entry did it?',
         scene=('arrows', dict(mode="pull", lanes=[("Free entry", "Visits x2", "right")]))),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2,
                              'question': ['Free Thursday nights, visits doubled. Which most strengthens "free entry did it"?'],
                              'choices': CHOICES, 'cols': 1}),
         think=10),
    Beat(say='The answer is B, the museum nearby.',
         show='The answer is *B,* the museum nearby.',
         scene=('lock', {'answer': 'B', 'label': 'No change nearby'})),
    Beat(say='The museum nearby kept charging, and nothing changed there. So it was not just a busy month.',
         show='The museum nearby kept *charging,* and nothing changed there. So it was not just a *busy month.*',
         scene=('circles', {'left': ('Free', 'x2', 175), 'right': ('Paid', 'x1', 120), 'gap': 110})),
    Beat(say='To strengthen the claim, rule out the other causes.',
         show='To strengthen the claim, *rule out* the other causes.',
         scene=('arrows', dict(mode="pull", lanes=[("Free entry", "Visits x2", "right"), ("Busy month?", "No", "right")]))),
    Beat(say='Stayed longer is the trap. It sounds good, but it does not explain why more people came.',
         show='*Stayed longer* is the trap. It sounds good, but it does not explain *why* more people came.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', 'E: they stayed longer!'), ('me', 'That is not why more came.'), ('them', 'Oh. B rules out the rest.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='Critical Reasoning', ground='mint', cover_title='Did free entry do it?',
         caption_px=104, caption_words=3)
