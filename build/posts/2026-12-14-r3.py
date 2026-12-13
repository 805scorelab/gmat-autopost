"""Reel 2026-12-14-r3, EXPERIMENT Reel (18:00, no grid position; owner 10 Dec), series GMAT Trick: how many perfect
squares from 1 to 200? Quant (number properties). Voiced af_heart (speed 0.9), score v1, v3 standard (was v2), 10 s timer,
4 Dec retention rules.
Experiment (docs/daily/experiments.md): hook type, visual-first. Frame 0 is a dot square filling up layer by layer
with no words on screen for the first 1.5 s; the question text arrives after it. Control: 14 Dec r1 (question-first
text hook with the "5-second trick" chip). Everything else follows the same standard.

Original question for 805 Score Lab: how many perfect squares are there from 1 to 200, inclusive?
(A) 10 (B) 13 (C) 14 (D) 15 (E) 20.
Answer C, verified in build/items/2026-12-14-r3.py (brute force over 1 to 200).
Trick: find the biggest square that fits: 14 x 14 = 196, 15 x 15 = 225 is too big, so 1 x 1 up to 14 x 14: 14.
Trap: D (15), taking 15 x 15 = 225, which is past 200.
Difficulty: our estimate, easy. Built by the 3-day buffer run 11 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-14-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-14-r3"
CHOICES = [("A", "10"), ("B", "13"), ("C", "14"), ("D", "15"), ("E", "20")]
SQ = [n * n for n in range(1, 15)]
assert SQ[-1] == 196 <= 200 < 225 == 15 * 15 and len(SQ) == 14
assert sum(1 for n in range(1, 201) if round(n ** 0.5) ** 2 == n) == 14

beats = [
    Beat(say='How many perfect squares fit between one and two hundred?',
         show='How many *perfect squares* fit between 1 and 200?',
         scene=('equation', {'lines': ['1, 4, 9, 16, 25, ...', 'up to 200?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['How many perfect squares are there from 1 to 200, inclusive?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, fourteen.',
         show='The answer is *C,* 14.',
         scene=('lock', {'answer': 'C', 'label': '14'})),
    Beat(say='Find the biggest square that fits. Fourteen squared fits under two hundred. Fifteen squared does not.',
         show='Find the *biggest* square that fits. 14 squared fits under 200. 15 squared does *not.*',
         scene=('circles', {'left': ('14 × 14', '196', 165), 'right': ('15 × 15', '225', 185), 'gap': 90})),
    Beat(say='So it runs from one squared to fourteen squared. Fourteen of them.',
         show='So it runs from 1 squared to 14 squared. *14* of them.',
         scene=('equation', {'lines': ['1², 2², 3², ..., 14²', '= 14 squares'], 'at': [0.2, 1.6]})),
    Beat(say='Fifteen is the trap. Fifteen squared is already past two hundred.',
         show='*15* is the trap. 15 squared is already *past* 200.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '15. Count up to 15 × 15.'), ('me', '15 × 15 = 225.'), ('them', 'Past 200. So 14.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Perfect squares up to 200?', lead_in=1.5)
