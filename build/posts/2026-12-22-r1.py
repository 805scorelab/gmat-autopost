"""Reel 2026-12-22-r1, series GMAT Trick: positive integers below 50 with exactly 3 factors. Quant (number
properties; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard.
Control for the 22 Dec experiment (r3: the trick shown as moving pictures; this Reel tells the trick in equation lines).

Original question for 805 Score Lab: how many positive integers less than 50 have exactly 3 positive factors?
(A) 3 (B) 4 (C) 6 (D) 7 (E) 15. Answer B, verified in build/items/2026-12-22-r1.py (brute force).
Trick: exactly three factors means a prime squared (1, p, p^2): 4, 9, 25, 49; the next, 121, is too big.
Trap: D (7), counting every perfect square below 50. Difficulty: our estimate, medium.
Quality-log next step applied: the closing trap chat has 2 bubbles with t0 0, so both show before the outro.
Built by the Reels task 21 Dec.
Usage: python3 posts/2026-12-22-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-22-r1"
CHOICES = [("A", "3"), ("B", "4"), ("C", "6"), ("D", "7"), ("E", "15")]
nf = lambda n: sum(1 for k in range(1, n + 1) if n % k == 0)
assert [n for n in range(1, 50) if nf(n) == 3] == [4, 9, 25, 49]
assert nf(16) == 5 and 11 ** 2 == 121 > 50
assert len([n for n in range(1, 50) if int(n ** 0.5) ** 2 == n]) == 7

beats = [
    Beat(say='How many numbers below fifty have exactly three factors? One rule finds them all.',
         show='How many numbers below *50* have exactly 3 factors? One *rule* finds them all.',
         scene=('equation', {'lines': ['Below 50', 'Exactly 3 factors?'], 'at': [-0.4, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2,
                              'question': ['Positive integers below 50', 'with exactly 3 factors?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is B, four.',
         show='The answer is *B,* 4.',
         scene=('lock', {'answer': 'B', 'label': '4'})),
    Beat(say='A number with exactly three factors is a prime, squared. Its factors are one, the prime, and the square.',
         show='A number with exactly 3 factors is a *prime,* squared. Its factors are 1, the prime, and the square.',
         scene=('equation', {'lines': ['p = a prime', 'factors of p²: 1, p, p²'], 'at': [0.3, 2.6]})),
    Beat(say='Square each prime: two, then three, then five, then seven. Eleven squared is one hundred twenty one, too big.',
         show='Square each prime: 2, then 3, then 5, then 7. 11 squared is 121, too *big.*',
         scene=('equation', {'lines': ['2²  3²  5²  7²', '4, 9, 25, 49', '11² = 121 > 50'], 'at': [0.2, 1.4, 4.0]})),
    Beat(say='Seven is the trap. Sixteen has five factors, not three.',
         show='*7* is the trap. 16 has 5 factors, not 3.',
         scene=('chat', {'names': ('Study partner', 'You'), 't0': 0.0,
                         'messages': [('them', 'Below 50: 7 squares.'), ('me', '16 has 5 factors. Only prime squares.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Exactly 3 factors? One rule')
