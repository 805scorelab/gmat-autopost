"""Reel 2026-12-17-r3, EXPERIMENT Reel (18:00, no grid position), series Critical Reasoning: weaken a cause-and-effect
argument. Verbal (weekly plan: Thursday 18:00 = Verbal question). Voiced af_heart (speed 0.9), score v1, v3 standard.
Experiment variable (docs/daily/experiments.md): the caption has 0 hashtags (control r1: 5). The Reel itself follows
the standard; cover ground = the day's r1 ground (mint).

Original question for 805 Score Lab:
  Coach: Our sprinters ran faster times after the team switched to a new running shoe this season. So the new shoe
  made our sprinters faster.
  Which of the following, if true, most seriously weakens the coach's argument?
  (A) The new shoe costs more than the shoe the team used before.
  (B) The team began a new speed training plan in the same month it switched shoes.
  (C) Some of the sprinters prefer the look of the old shoe.
  (D) Several other teams in the league also use the new shoe.
  (E) The sprinters ran faster in every race after the switch.
Answer B: another change at the same time could explain the faster times, so the shoe may not be the cause.
Why each wrong choice fails:
  A: price says nothing about speed.
  C: looks are irrelevant to times.
  D: other teams using it neither shows nor rules out an effect on these sprinters (no data on their times).
  E: the trap. It supports the coach (the gain is consistent), it does not weaken.
Only B gives an alternative cause, so no second choice is defensible. Difficulty: our estimate, easy to medium.
Countdown uses the new cols=1 option of reel3 (one full-width choice per row) so Verbal choices are readable.
Quality-log next steps applied: under 40 s target, no wide pop lines near the zone edge, plain spoken words.
Built by the Reels task 16 Dec.
Usage: python3 posts/2026-12-17-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-17-r3"
CHOICES = [("A", "The new shoe costs more."),
           ("B", "New training began that month."),
           ("C", "Some like the old shoe's look."),
           ("D", "Other teams use the shoe too."),
           ("E", "Faster in every race after.")]
assert [k for k, _ in CHOICES] == list("ABCDE")

beats = [
    Beat(say='A coach says new shoes made his sprinters faster. Find the hole in ten seconds.',
         show='A coach says *new shoes* made his sprinters faster. Find the *hole* in ten seconds.',
         scene=('arrows', dict(mode="pull", lanes=[("New shoes", "Faster", "right")]))),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2,
                              'question': ['New shoes, faster times, so the shoes did it. Which most weakens this?'],
                              'choices': CHOICES, 'cols': 1}),
         think=10),
    Beat(say='The answer is B, a new training plan.',
         show='The answer is *B,* a new training plan.',
         scene=('lock', {'answer': 'B', 'label': 'New training'})),
    Beat(say='To weaken a cause, find another cause. The training could explain the faster times.',
         show='To weaken a cause, find *another cause.* The training could explain the *faster times.*',
         scene=('arrows', dict(mode="pull", lanes=[("New shoes", "Faster?", "right"), ("Training", "Faster", "right")]))),
    Beat(say='Faster in every race is the trap. That helps the coach, it does not hurt him.',
         show='*Faster in every race* is the trap. That *helps* the coach, it does not hurt him.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', 'E: faster in every race!'), ('me', 'That backs the coach.'), ('them', 'Oh. We need another cause.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='Critical Reasoning', ground='mint', cover_title='Did the shoes do it?')
