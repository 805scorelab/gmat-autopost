"""Reel 2026-12-14-r1, series GMAT Trick: the sum of the first 20 odd numbers. Quant (number patterns; weekly review
7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard (was v2) with the 4 Dec retention rules. Control for
the 14 Dec experiment (r3): question-first text hook with the "5-second trick" chip.

Original question for 805 Score Lab: what is 1 + 3 + 5 + ... + 39, the sum of the first 20 positive odd integers?
(A) 200 (B) 380 (C) 400 (D) 420 (E) 800.
Answer C, verified in build/items/2026-12-14-r1.py (direct sum).
Trick: the first n odd numbers add up to n squared (each odd number adds an L-shaped layer to a square of dots):
20 x 20 = 400.
Trap: D (420) = 20 x 21, the sum of the first 20 EVEN numbers.
Difficulty: our estimate, easy to medium.
Quality-log next steps applied: no spoken digit strings (13 Dec r1); equation lines at 86 px or less (12 Dec r3);
join the hook's last words with &nbsp; (13 Dec r3).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 11 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-14-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-14-r1"
CHOICES = [("A", "200"), ("B", "380"), ("C", "400"), ("D", "420"), ("E", "800")]
assert sum(range(1, 40, 2)) == 400 == 20 ** 2 and len(range(1, 40, 2)) == 20
assert sum(range(2, 41, 2)) == 420 == 20 * 21
assert all(sum(range(1, 2 * n, 2)) == n * n for n in range(1, 30))

beats = [
    Beat(say='Add up the first twenty odd numbers. There is a five second trick.',
         show='Add up the first 20 odd numbers. There is a *five second trick.*',
         scene=('equation', {'lines': ['1 + 3 + 5 + ... + 39', '= ?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['What is 1 + 3 + 5 + ... + 39, the sum of the first 20 positive odd integers?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, four hundred.',
         show='The answer is *C,* 400.',
         scene=('lock', {'answer': 'C', 'label': '400'})),
    Beat(say='Start with one. Add three, then five, then seven. You always get a square.',
         show='Start with 1. Add 3, then 5, then 7. You always get a *square.*',
         scene=('equation', {'lines': ['1 = 1 × 1', '1 + 3 = 2 × 2', '1 + 3 + 5 = 3 × 3', '1 + 3 + 5 + 7 = 4 × 4'], 'at': [0.2, 0.9, 1.6, 2.4]})),
    Beat(say='So twenty odd numbers make a twenty by twenty square. Four hundred.',
         show='So 20 odd numbers make a 20 by 20 square. *400.*',
         scene=('circles', {'left': ('Odd numbers', '20', 160), 'right': ('Square', '20 × 20', 200), 'gap': 80})),
    Beat(say='Four hundred twenty is the trap. That is the sum of the even numbers.',
         show='*420* is the trap. That is the sum of the *even* numbers.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', "It's 420. 20 × 21."), ('me', "That's 2 + 4 + ... + 40."), ('them', 'Oh. The even ones.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='1 + 3 + 5 + ... + 39 in 5 seconds')
