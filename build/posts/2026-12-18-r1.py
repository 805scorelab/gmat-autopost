"""Reel 2026-12-18-r1, series GMAT Trick: the sum of the digits of 10^20 - 1.
Quant (digit patterns; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard.
Control for the 18 Dec experiment (r3: first frame and cover as one big expression; here frame 0 has the expression
plus a question line, and the cover is a text title).

Original question for 805 Score Lab: what is the sum of the digits of 10^20 - 1?
(A) 20 (B) 171 (C) 180 (D) 189 (E) 200.
Answer C, verified in build/items/2026-12-18-r1.py (direct digit sum).
Trick: 10^20 - 1 is twenty 9s, so the digit sum is 20 x 9 = 180.
Trap: D (189), counting 21 digits (10^20 has 21) instead of 20 nines.
Difficulty: our estimate, easy to medium.
Quality-log next steps applied: products said as "that gives" (17 Dec r1 step); no "countries" in spoken lines
(17 Dec r2 step); hook lines already drawn at frame 0 (negative "at"); no Verbal countdown here, so cols stays 2 (17 Dec r3 step applies to Verbal only).
Built by the Reels task 17 Dec.
Usage: python3 posts/2026-12-18-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-18-r1"
CHOICES = [("A", "20"), ("B", "171"), ("C", "180"), ("D", "189"), ("E", "200")]
assert sum(int(c) for c in str(10 ** 20 - 1)) == 180 == 20 * 9
assert str(10 ** 20 - 1) == "9" * 20 and len(str(10 ** 20)) == 21 and 21 * 9 == 189
assert str(10 ** 3 - 1) == "999" and 3 * 9 == 27

beats = [
    Beat(say='Take ten to the power of twenty, minus one. Add up every digit. No calculator. It takes three seconds.',
         show='Take 10 to the power of 20, minus 1. Add up every *digit.* No calculator. It takes *3 seconds.*',
         scene=('equation', {'lines': ['10²⁰ − 1', 'sum of the digits?'], 'at': [-0.4, -0.1]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['Sum of the digits of 10²⁰ − 1?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, one hundred eighty.',
         show='The answer is *C,* 180.',
         scene=('lock', {'answer': 'C', 'label': '180'})),
    Beat(say='Start small. One thousand minus one is nine hundred ninety nine. Every zero turns into a nine.',
         show='Start *small.* 1,000 minus 1 is 999. Every zero turns into a *9.*',
         scene=('equation', {'lines': ['10³ − 1 = 999', '10⁴ − 1 = 9,999', '10²⁰ − 1 = 99…9'], 'at': [0.2, 1.8, 3.2]})),
    Beat(say='Here you get a nine in twenty places. That gives one hundred eighty.',
         show='Here you get a 9 in *20 places.* That gives *180.*',
         scene=('list', {'title': 'Twenty 9s', 'items': ['20 zeros', '20 nines', '20 × 9 = 180']})),
    Beat(say='One hundred eighty nine is the trap. It adds a nine for the leading one, but that one is gone.',
         show='*189* is the trap. It adds a 9 for the leading 1, but that 1 is *gone.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '10²⁰ has 21 digits. 21 × 9 = 189.'), ('me', 'The 1 disappears. Only 20 nines.'), ('them', 'Oh. 180.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Digit sum in 3 seconds')
