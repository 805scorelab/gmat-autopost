"""Reel 2026-12-18-r2, series GMAT Trick (Friday 21:00 is a GMAT trick: slot vs topic test, weekly review 7 Dec).
Quant short algebra. Voiced af_heart (speed 0.9), score v1, v3 standard.

Original question for 805 Score Lab: if x + 1/x = 3, what is x^2 + 1/x^2?
(A) 6 (B) 7 (C) 8 (D) 9 (E) 11.
Answer B, verified in build/items/2026-12-18-r2.py (both roots evaluated directly).
Trick: square both sides. The middle term is 2 times x times 1/x = 2, so x^2 + 2 + 1/x^2 = 9, and the answer is 7.
Trap: D (9), squaring each term and forgetting the middle 2.
Difficulty: our estimate, medium.
Built by the Reels task 17 Dec.
Usage: python3 posts/2026-12-18-r2.py
"""
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-18-r2"
CHOICES = [("A", "6"), ("B", "7"), ("C", "8"), ("D", "9"), ("E", "11")]
for _x in ((3 + math.sqrt(5)) / 2, (3 - math.sqrt(5)) / 2):
    assert math.isclose(_x + 1 / _x, 3) and math.isclose(_x ** 2 + 1 / _x ** 2, 7)
assert 3 ** 2 - 2 == 7

beats = [
    Beat(say='x plus one over x is three. Find x squared plus one over x squared. Do not solve for x.',
         show='x plus 1 over x is 3. Find x squared plus 1 over x squared. Do *not* solve for x.',
         scene=('equation', {'lines': ['x + 1/x = 3', 'x² + 1/x² = ?'], 'at': [-0.4, -0.1]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['If x + 1/x = 3,', 'what is x² + 1/x²?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is B, seven.',
         show='The answer is *B,* 7.',
         scene=('lock', {'answer': 'B', 'label': '7'})),
    Beat(say='Square both sides. Three squared is nine.',
         show='*Square* both sides. 3 squared is *9.*',
         scene=('equation', {'lines': ['(x + 1/x)² = 3²', 'x² + 2 + 1/x² = 9'], 'at': [0.2, 1.4]})),
    Beat(say='The middle term is two, because x times one over x is one. Nine minus two leaves seven.',
         show='The *middle* term is 2, because x times 1 over x is 1. 9 minus 2 leaves *7.*',
         scene=('circles', {'left': ('x²+1/x²', '7', 150), 'right': ('middle', '2', 110), 'gap': 60})),
    Beat(say='Nine is the trap. It drops the middle two.',
         show='*9* is the trap. It drops the *middle 2.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', 'Square it: x² + 1/x² = 9.'), ('me', 'You lost the middle 2.'), ('them', '9 − 2. So 7.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='forest', cover_title='Do not solve for x')
