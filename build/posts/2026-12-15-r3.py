"""Reel 2026-12-15-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: music OFF (narration and sound effects only, music_level=0) vs the 12:30 control (r1) with the score v1 bed.
Everything else follows the same standard: question-first hook with the "5-second trick" chip, 10 s timer (ticks in
the last 5 s), answer right after the timer, trick, follow card. Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: the product of any 3 consecutive positive integers must be divisible by which
of the following? (A) 4 (B) 5 (C) 6 (D) 9 (E) 12.
Answer C, verified in build/items/2026-12-15-r3.py (n from 1 to 2,000; only 6 divides every product).
Trick: in any 3 consecutive integers one is even and one is a multiple of 3, so 2 x 3 = 6 always divides the product.
To kill the other choices test the smallest case: 1 x 2 x 3 = 6 is not divisible by 4, 5, 9 or 12.
Trap: E (12), from trying 2 x 3 x 4 = 24 or 3 x 4 x 5 = 60 only.
Difficulty: our estimate, medium.
Quality-log next step applied (14 Dec r3): frame 0 checked before the full render (no pop-in from scale 0 at t = 0).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-15-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-15-r3"
CHOICES = [("A", "4"), ("B", "5"), ("C", "6"), ("D", "9"), ("E", "12")]
PRODS = [(n, n * (n + 1) * (n + 2)) for n in range(1, 5)]
assert [p for _, p in PRODS] == [6, 24, 60, 120]
assert all((n * (n + 1) * (n + 2)) % 6 == 0 for n in range(1, 5000))
assert all(6 % k for k in (4, 5, 9, 12))

beats = [
    Beat(say='Multiply any three numbers in a row. Which number always goes into the answer? There is a five second trick.',
         show='Multiply any 3 numbers in a row. Which number *always* goes into the answer? There is a *five second trick.*',
         scene=('equation', {'lines': ['n × (n + 1) × (n + 2)', 'always divisible by ?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['The product of any 3 consecutive positive integers must be divisible by which of the following?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, six.',
         show='The answer is *C,* 6.',
         scene=('lock', {'answer': 'C', 'label': '6'})),
    Beat(say='In any three in a row, one is even and one is a multiple of three. Two times three is six.',
         show='In any 3 in a row, one is *even* and one is a *multiple of 3.* 2 times 3 is *6.*',
         scene=('list', {'title': 'Any 3 in a row', 'items': ['One is even: × 2', 'One is a multiple of 3: × 3', '2 × 3 = 6']})),
    Beat(say='Twelve is the trap. One times two times three is only six.',
         show='*12* is the trap. 1 times 2 times 3 is only *6.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '12. 2 × 3 × 4 = 24.'), ('me', 'Try 1 × 2 × 3.'), ('them', '6. Not divisible by 12.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='3 in a row: always divisible by?', music=False)
