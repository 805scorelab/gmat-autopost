"""Reel 2026-12-17-r1, series GMAT Trick: how many positive factors does 72 have?
Quant (number properties, factor counting; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1,
v3 standard. Control for the 17 Dec experiment (r3, caption with 0 hashtags; this caption has 5).

Original question for 805 Score Lab: how many positive factors does 72 have?
(A) 5 (B) 6 (C) 9 (D) 12 (E) 72.
Answer D, verified in build/items/2026-12-17-r1.py (direct count).
Trick: 72 = 2^3 x 3^2. Add 1 to each power and multiply: (3 + 1)(2 + 1) = 12.
Trap: B (6), multiplying the powers 3 x 2 without the plus one.
Difficulty: our estimate, medium.
Quality-log next steps applied: aim under 40 s (16 Dec r1 step), no wide pop lines near the zone edge (16 Dec r3
step), no "bookmark" or "mistakes" in spoken lines (16 Dec r2 step).
Built by the Reels task 16 Dec.
Usage: python3 posts/2026-12-17-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-17-r1"
CHOICES = [("A", "5"), ("B", "6"), ("C", "9"), ("D", "12"), ("E", "72")]
assert sum(1 for d in range(1, 73) if 72 % d == 0) == 12 == (3 + 1) * (2 + 1)
assert 2 ** 3 * 3 ** 2 == 72 and 8 * 9 == 72 and 3 * 2 == 6

beats = [
    Beat(say='How many factors does seventy two have? Do not list them. There is a five second trick.',
         show='How many factors does 72 have? Do not *list* them. There is a *five second trick.*',
         scene=('equation', {'lines': ['72', 'how many factors?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['How many positive factors does 72 have?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is D, twelve.',
         show='The answer is *D,* 12.',
         scene=('lock', {'answer': 'D', 'label': '12'})),
    Beat(say='Split it into primes. Seventy two is two cubed times three squared.',
         show='Split it into *primes.* 72 is 2 cubed times 3 squared.',
         scene=('equation', {'lines': ['72 = 8 × 9', '= 2³ × 3²'], 'at': [0.2, 1.4]})),
    Beat(say='Add one to each power, then multiply. That gives twelve.',
         show='Add *1* to each power, then *multiply.* That gives *12.*',
         scene=('list', {'title': 'Each power + 1', 'items': ['2³: 3 + 1 = 4', '3²: 2 + 1 = 3', '4 × 3 = 12']})),
    Beat(say='Six is the trap. Three times two forgets the plus one.',
         show='*6* is the trap. 3 times 2 forgets the *plus one.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '2³ × 3². So 3 × 2 = 6.'), ('me', 'Add 1 to each power first.'), ('them', 'Right. 4 × 3 = 12.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Factors of 72 in 5 seconds')
