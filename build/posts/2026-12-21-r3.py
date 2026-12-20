"""Reel 2026-12-21-r3, series GMAT Trick, EXPERIMENT (docs/daily/experiments.md, 21 Dec): hook type.
Control r1 opens question-first with a promise; this Reel opens with a test-day situation the viewer steps into
("Picture this. Ten seconds left on your GMAT clock, and this shows up.") with a 0:10 line above the question at
frame 0. Everything else is the v3 standard; same topic type (GMAT trick, number properties).
Voiced af_heart (speed 0.9), score v1.

Original question for 805 Score Lab: n is an odd integer. Which of the following must be even?
(A) n + 2 (B) 3n (C) n² + 1 (D) 2n + 1 (E) n³. Answer C, verified in build/items/2026-12-21-r3.py (all odd n
from -999 to 999). Trick: pick n = 1: 3, 3, 2, 3, 1. Why: odd x odd is odd, plus 1 is even.
Trap: D, 2n is even but the + 1 makes it odd. Difficulty: our estimate, easy.
Built by the Reels task 20 Dec.
Usage: python3 posts/2026-12-21-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-21-r3"
CHOICES = [("A", "n + 2"), ("B", "3n"), ("C", "n² + 1"), ("D", "2n + 1"), ("E", "n³")]
F = {"A": lambda n: n + 2, "B": lambda n: 3 * n, "C": lambda n: n * n + 1, "D": lambda n: 2 * n + 1, "E": lambda n: n ** 3}
assert [k for k, f in F.items() if all(f(n) % 2 == 0 for n in range(-999, 1000, 2))] == ["C"]
assert [F[k](1) for k in "ABCDE"] == [3, 3, 2, 3, 1]

beats = [
    Beat(say='Picture this. Ten seconds left on your GMAT clock, and this shows up. Pick a number and you are done.',
         show='Picture this. *10* seconds left on your GMAT clock, and this shows up. *Pick* a number and you are done.',
         scene=('equation', {'lines': ['0:10 left', 'n is odd.', 'Which must be even?'], 'at': [-0.4, -0.3, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['n is odd.', 'Which must be even?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C. Square it, then add one.',
         show='The answer is *C.* Square it, then add 1.',
         scene=('lock', {'answer': 'C', 'label': 'n² + 1'})),
    Beat(say='Pick the easiest odd number, one. One squared plus one is two. Even.',
         show='Pick the *easiest* odd number, 1. 1 squared plus 1 is 2. *Even.*',
         scene=('equation', {'lines': ['n = 1', '1² + 1 = 2', 'even'], 'at': [0.4, 2.2, 3.6]})),
    Beat(say='Odd times odd is odd. Add one and it turns even.',
         show='Odd times odd is *odd.* Add 1 and it turns even.',
         scene=('circles', {'left': ('odd × odd', 'odd', 165), 'right': ('odd + 1', 'even', 165), 'gap': 110})),
    Beat(say='D is the trap. Two times any number is even, and one more is odd.',
         show='*D* is the trap. 2 times any number is even, and 1 more is odd.',
         scene=('chat', {'names': ('Study partner', 'You'), 't0': 0.0, 'messages': [('them', '2n + 1 has a 2. Even!'), ('me', 'n = 1 gives 3. Odd.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='10 seconds left. Which is even?')
