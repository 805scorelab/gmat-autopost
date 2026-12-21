"""Reel 2026-12-22-r3, series GMAT Trick: (2 + 4 + ... + 100) - (1 + 3 + ... + 99). Quant (number patterns).
Voiced af_heart (speed 0.9), score v1, v3 standard. EXPERIMENT (docs/daily/experiments.md, 22 Dec): trick scene kind.
Control r1 tells its trick in equation scenes; this Reel shows the trick only as moving pictures (arrows pairing
2 with 1, 4 with 3, ..., 100 with 99, then circles "50 pairs" and "1 each"). No equation scene after the hook.
Everything else as the v3 standard (hook with a promise at frame 0, 10 s countdown, lock, 2-bubble trap chat, outro).

Original question for 805 Score Lab: (2 + 4 + 6 + ... + 100) - (1 + 3 + 5 + ... + 99) = ?
(A) 0 (B) 1 (C) 50 (D) 100 (E) 2,550. Answer C, verified in build/items/2026-12-22-r3.py (brute force).
Trick: pair each even number with the odd number just below it: 50 pairs, each worth 1, so 50.
Trap: A (0), thinking the two lists cancel. Difficulty: our estimate, easy to medium.
Built by the Reels task 21 Dec.
Usage: python3 posts/2026-12-22-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-22-r3"
CHOICES = [("A", "0"), ("B", "1"), ("C", "50"), ("D", "100"), ("E", "2,550")]
assert sum(range(2, 101, 2)) - sum(range(1, 100, 2)) == 50 == len(range(2, 101, 2))
assert sum(range(2, 101, 2)) == 2550 and sum(range(1, 100, 2)) == 2500
assert all(e - (e - 1) == 1 for e in range(2, 101, 2))

beats = [
    Beat(say='Even numbers minus odd numbers, up to one hundred. There is a two second trick.',
         show='Even numbers minus odd numbers, up to *100.* There is a *2* second trick.',
         scene=('equation', {'lines': ['(2 + 4 + … + 100)', '− (1 + 3 + … + 99)'], 'at': [-0.4, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2,
                              'question': ['(2 + 4 + … + 100)', '− (1 + 3 + … + 99) = ?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, fifty.',
         show='The answer is *C,* 50.',
         scene=('lock', {'answer': 'C', 'label': '50'})),
    Beat(say='Pair them up. Two minus one is one. Four minus three is one.',
         show='Pair them up. 2 minus 1 is 1. 4 minus 3 is *1.*',
         scene=('arrows', {'mode': 'pairs', 'lanes': [('2 − 1', '1', 'right'), ('4 − 3', '1', 'right'), ('6 − 5', '1', 'right')]})),
    Beat(say='All the way to one hundred minus ninety nine. Every pair is worth one.',
         show='All the way to 100 minus 99. Every pair is worth *1.*',
         scene=('arrows', {'mode': 'pairs', 'lanes': [('8 − 7', '1', 'right'), ('…', '…', 'right'), ('100 − 99', '1', 'right')]})),
    Beat(say='Fifty pairs, one each. So the total is fifty.',
         show='*50* pairs, 1 each. So the total is 50.',
         scene=('circles', {'left': ('Pairs', '50', 170), 'right': ('Each', '1', 120), 'gap': 110})),
    Beat(say='Zero is the trap. The two lists do not cancel.',
         show='*0* is the trap. The two lists do not cancel.',
         scene=('chat', {'names': ('Study partner', 'You'), 't0': 0.0,
                         'messages': [('them', 'Evens minus odds. They cancel: 0.'), ('me', 'Each even is 1 bigger. 50 pairs: 50.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Evens minus odds in 2 seconds')
