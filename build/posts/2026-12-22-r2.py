"""Reel 2026-12-22-r2, series GMAT Trick: x - y = 3 and x^2 - y^2 = 33, find x + y. Quant (short algebra; weekly
review 7 Dec favours it). Voiced af_heart (speed 0.9), score v1, v3 standard. Tuesday plan: 21:00 = GMAT trick.

Original question for 805 Score Lab: x - y = 3 and x^2 - y^2 = 33. What is x + y?
(A) 3 (B) 9 (C) 11 (D) 30 (E) 36. Answer C, verified in build/items/2026-12-22-r2.py (search over a grid of y).
Trick: x^2 - y^2 = (x + y)(x - y), so 33 = 3(x + y) and x + y = 11. Check: x = 7, y = 4, 49 - 16 = 33.
Trap: D (30), subtracting 33 - 3 instead of dividing. Difficulty: our estimate, easy to medium.
Quality-log next step applied: closing trap chat with 2 bubbles and t0 0.
Built by the Reels task 21 Dec.
Usage: python3 posts/2026-12-22-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-22-r2"
CHOICES = [("A", "3"), ("B", "9"), ("C", "11"), ("D", "30"), ("E", "36")]
x, y = 7, 4
assert x - y == 3 and x * x - y * y == 33 == (x + y) * (x - y) and x + y == 11 == 33 // 3

beats = [
    Beat(say='Find x plus y without solving for x or y. One identity does it.',
         show='Find x plus y without solving for x or y. One *identity* does it.',
         scene=('equation', {'lines': ['x − y = 3', 'x² − y² = 33', 'x + y = ?'], 'at': [-0.4, -0.3, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2,
                              'question': ['x − y = 3 and x² − y² = 33', 'What is x + y?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, eleven.',
         show='The answer is *C,* 11.',
         scene=('lock', {'answer': 'C', 'label': '11'})),
    Beat(say='x squared minus y squared splits into x plus y, times x minus y.',
         show='x squared minus y squared *splits* into x plus y, times x minus y.',
         scene=('equation', {'lines': ['x² − y²', '= (x + y)(x − y)'], 'at': [0.2, 1.6]})),
    Beat(say='So thirty three is three times x plus y. Divide by three, and you get eleven.',
         show='So 33 is 3 times x plus y. *Divide* by 3, and you get 11.',
         scene=('equation', {'lines': ['33 = 3 × (x + y)', 'x + y = 11'], 'at': [0.2, 2.6]})),
    Beat(say='Check it with seven and four. Forty nine minus sixteen is thirty three.',
         show='Check it with 7 and 4. 49 minus 16 is *33.*',
         scene=('circles', {'left': ('x', '7', 150), 'right': ('y', '4', 120), 'gap': 120})),
    Beat(say='Thirty is the trap. Divide by three, do not subtract.',
         show='*30* is the trap. Divide by 3, do not subtract.',
         scene=('chat', {'names': ('Study partner', 'You'), 't0': 0.0,
                         'messages': [('them', '33 minus 3. So 30.'), ('me', 'No. 33 ÷ 3 = 11.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='forest', cover_title='Find x + y without solving')
