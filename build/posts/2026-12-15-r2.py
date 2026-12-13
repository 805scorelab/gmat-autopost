"""Reel 2026-12-15-r2, series GMAT Trick: if 2^x = 10, what is 2^(x + 2)? Quant (short algebra, exponent rules;
weekly review 7 Dec favours short algebra). Tuesday 21:00 GMAT trick (weekly review 7 Dec: tests whether 21:00 is weak
by slot or by topic). Voiced af_heart (speed 0.9), score v1, v3 standard (was v2) with the 4 Dec retention rules.

Original question for 805 Score Lab: if 2^x = 10, what is the value of 2^(x + 2)?
(A) 12 (B) 20 (C) 30 (D) 40 (E) 100.
Answer D, verified in build/items/2026-12-15-r2.py (x = log2 10, computed).
Trick: never solve for x. 2^(x + 2) = 2^x times 2^2 = 10 x 4 = 40.
Trap: A (12), adding 2 to 10. B (20) uses 2^1; E (100) squares 10.
Difficulty: our estimate, easy to medium.
Quality-log next step applied: one equation per line (14 Dec r1).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-15-r2.py
"""
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-15-r2"
CHOICES = [("A", "12"), ("B", "20"), ("C", "30"), ("D", "40"), ("E", "100")]
X = math.log2(10)
assert abs(2 ** (X + 2) - 40) < 1e-9 and abs(2 ** X * 2 ** 2 - 40) < 1e-9

beats = [
    Beat(say='Two to the x is ten. What is two to the x plus two? There is a five second trick.',
         show='2 to the x is 10. What is 2 to the x plus 2? There is a *five second trick.*',
         scene=('equation', {'lines': ['2^x = 10', '2^(x + 2) = ?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['If 2^x = 10, what is the value of 2^(x + 2)?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is D, forty.',
         show='The answer is *D,* 40.',
         scene=('lock', {'answer': 'D', 'label': '40'})),
    Beat(say='Split it. Two to the x, times two squared.',
         show='*Split* it. 2 to the x, times 2 *squared.*',
         scene=('equation', {'lines': ['2^(x + 2)', '= 2^x × 2²'], 'at': [0.2, 1.0]})),
    Beat(say='That is ten times four. Forty. You never find x.',
         show='That is 10 times 4. *40.* You never find x.',
         scene=('equation', {'lines': ['= 10 × 4', '= 40'], 'at': [0.2, 1.2]})),
    Beat(say='Twelve is the trap. It adds two instead of multiplying by four.',
         show='*12* is the trap. It *adds* 2 instead of multiplying by *4.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '10 + 2 = 12.'), ('me', 'The 2 is in the exponent.'), ('them', 'So 10 × 4 = 40.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='forest', cover_title='2^x = 10. Find 2^(x + 2)')
