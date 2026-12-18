"""Reel 2026-12-19-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: CAPTION LENGTH. This Reel's caption is one line (the hook) plus only the required disclosure lines and the
same 5 hashtags as the control; the 12:30 control (r1) keeps the standard long caption (hook, search phrases,
worked trick, trap, use-it line). The video itself follows the v3 standard exactly (voiced af_heart, score v1,
10 s timer, answer right after the timer, trick, trap chat, follow card). Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: what is the sum of all two-digit positive integers?
(A) 4,860 (B) 4,895 (C) 4,905 (D) 4,950 (E) 5,050.
Answer C, verified in build/items/2026-12-19-r3.py (direct sum).
Trick: 90 evenly spaced numbers, average (10 + 99) / 2 = 54.5, so 90 x 54.5 = 4,905. Check: 1 to 99 is 4,950,
minus 1 to 9 (45).
Trap: D (4,950), the sum from 1 to 99, which still holds the one-digit numbers.
Difficulty: our estimate, medium.
Built by the Reels task 18 Dec.
Usage: python3 posts/2026-12-19-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-19-r3"
CHOICES = [("A", "4,860"), ("B", "4,895"), ("C", "4,905"), ("D", "4,950"), ("E", "5,050")]
assert sum(range(10, 100)) == 4905 == 90 * (10 + 99) // 2
assert len(range(10, 100)) == 90 and (10 + 99) / 2 == 54.5
assert sum(range(1, 100)) == 4950 and sum(range(1, 10)) == 45 and 4950 - 45 == 4905

beats = [
    Beat(say='Add up every two digit number, from ten to ninety nine. No calculator. One move does it.',
         show='Add up every *two digit* number, from 10 to 99. No calculator. *One move* does it.',
         scene=('equation', {'lines': ['10 + 11 + 12 + … + 99', '= ?'], 'at': [-0.4, -0.1]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['Sum of all two-digit', 'positive integers?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, four thousand nine hundred five.',
         show='The answer is *C,* 4,905.',
         scene=('lock', {'answer': 'C', 'label': '4,905'})),
    Beat(say='Pair the ends. Ten and ninety nine make one hundred nine. Every pair does the same.',
         show='Pair the *ends.* 10 and 99 make 109. Every pair does the *same.*',
         scene=('arrows', {'mode': 'match', 'lanes': [('10', '99', 'both'), ('11', '98', 'both'), ('12', '97', 'both')]})),
    Beat(say='There are ninety of them, so forty five pairs. That gives four thousand nine hundred five.',
         show='There are 90 of them, so *45 pairs.* That gives *4,905.*',
         scene=('equation', {'lines': ['99 − 10 + 1 = 90', '90 ÷ 2 = 45 pairs', '45 × 109 = 4,905'], 'at': [0.2, 1.6, 3.2]})),
    Beat(say='Four thousand nine hundred fifty is the trap. That sum starts at one, not ten.',
         show='*4,950* is the trap. That sum starts at *1,* not 10.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '1 to 99 is 4,950. Done.'), ('me', 'Take out 1 to 9 first.'), ('them', '4,950 − 45 = 4,905.')]})),
]
assert 45 * 109 == 4905

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Add 10 to 99 fast')
