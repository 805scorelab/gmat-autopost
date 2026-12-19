"""Reel 2026-12-20-r1, series GMAT Trick: remainder of n squared by 5 when n leaves 3. Quant (remainders, number
properties; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard.
Control for the 20 Dec experiment (r3: larger, shorter caption phrases; this Reel keeps the default captions).

Original question for 805 Score Lab: when the positive integer n is divided by 5, the remainder is 3. What is the
remainder when n squared is divided by 5? (A) 1 (B) 2 (C) 3 (D) 4 (E) 9.
Answer D, verified in build/items/2026-12-20-r1.py (every n up to 5,000 with remainder 3).
Trick: pick the smallest n that works, n = 3. 3 squared is 9, and 9 leaves 4. Check with n = 8: 64 leaves 4.
Trap: E (9), squaring the remainder and forgetting to divide by 5 again (a remainder by 5 is always 0 to 4).
Difficulty: our estimate, easy to medium.
Quality-log next steps applied: list scene items each matter on their own (19 Dec r1); every spoken line tested with
voice.say before the full render, no plural noun right after "how many" (19 Dec r2).
Built by the Reels task 19 Dec.
Usage: python3 posts/2026-12-20-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-20-r1"
CHOICES = [("A", "1"), ("B", "2"), ("C", "3"), ("D", "4"), ("E", "9")]
assert 3 % 5 == 3 and 9 % 5 == 4 and 8 % 5 == 3 and 64 % 5 == 4
assert {(n * n) % 5 for n in range(3, 5000, 5)} == {4}

beats = [
    Beat(say='A number leaves three when you divide by five. What does its square leave? Skip the algebra. Pick a number.',
         show='A number leaves *3* when you divide by 5. What does its *square* leave? Skip the algebra. *Pick* a number.',
         scene=('equation', {'lines': ['n ÷ 5 → remainder 3', 'n² ÷ 5 → remainder ?'], 'at': [-0.4, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['n ÷ 5 leaves 3.', 'What does n² ÷ 5 leave?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is D, four.',
         show='The answer is *D,* 4.',
         scene=('lock', {'answer': 'D', 'label': '4'})),
    Beat(say='Pick the smallest number that works. Three. Three squared is nine. Nine divided by five leaves four.',
         show='Pick the *smallest* number that works. 3. 3 squared is 9. 9 divided by 5 leaves *4.*',
         scene=('equation', {'lines': ['n = 3', '3² = 9', '9 = 5 + 4'], 'at': [0.2, 1.6, 2.8]})),
    Beat(say='Check with eight. It also leaves three. Eight squared is sixty four. That leaves four again.',
         show='Check with *8.* It also leaves 3. 8 squared is 64. That leaves *4* again.',
         scene=('circles', {'left': ('n = 3', '9', 150), 'right': ('n = 8', '64', 175), 'gap': 120})),
    Beat(say='Nine is the trap. A remainder from five must be smaller than five.',
         show='*9* is the trap. A remainder from 5 must be *smaller* than 5.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '3 squared is 9. So 9.'), ('me', 'Divide by 5 again.'), ('them', 'Oh. 4.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Remainder trick: pick a number')
