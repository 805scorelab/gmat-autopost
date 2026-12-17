"""Reel 2026-12-18-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: first frame and cover as ONE big expression ("4²¹ ÷ 5", no other stage text at frame 0; cover title the
same expression) vs the 12:30 control (r1), whose frame 0 has the expression plus a question line in words and whose
cover is a text title. Everything else follows the v3 standard: voiced af_heart, score v1, 10 s timer, answer right
after the timer, trick, trap chat, follow card. Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: what is the remainder when 4^21 is divided by 5?
(A) 0 (B) 1 (C) 2 (D) 3 (E) 4.
Answer E, verified in build/items/2026-12-18-r3.py (direct computation).
Trick: 4 is one less than 5. Odd powers of 4 leave 4, even powers leave 1 (4, 16, 64, 256: 4, 1, 4, 1). 21 is odd.
Trap: B (1), the even-power remainder.
Difficulty: our estimate, medium.
Built by the Reels task 17 Dec.
Usage: python3 posts/2026-12-18-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-18-r3"
CHOICES = [("A", "0"), ("B", "1"), ("C", "2"), ("D", "3"), ("E", "4")]
assert pow(4, 21, 5) == 4
assert [4 ** k % 5 for k in range(1, 9)] == [4, 1] * 4
assert [4, 16, 64, 256] == [4 ** k for k in range(1, 5)]

beats = [
    Beat(say='Four to the power of twenty one, divided by five. What is left over? One pattern does it.',
         show='4 to the power of 21, divided by 5. What is *left over?* One *pattern* does it.',
         scene=('equation', {'lines': ['4²¹ ÷ 5'], 'at': [-0.4], 'big': 230})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['Remainder when 4²¹ is divided by 5?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is E, four.',
         show='The answer is *E,* 4.',
         scene=('lock', {'answer': 'E', 'label': '4'})),
    Beat(say='Four leaves four. Sixteen leaves one. Sixty four leaves four again.',
         show='4 leaves 4. 16 leaves 1. 64 leaves *4 again.*',
         scene=('list', {'title': 'Divide by 5', 'items': ['4 → 4', '16 → 1', '64 → 4', '256 → 1']})),
    Beat(say='Odd powers leave four. Even powers leave one. Twenty one is odd, so four.',
         show='*Odd* powers leave 4. *Even* powers leave 1. 21 is odd, so *4.*',
         scene=('arrows', {'mode': 'match', 'lanes': [('odd power', '4', 'right'), ('even power', '1', 'right'), ('21: odd', '4', 'right')]})),
    Beat(say='One is the trap. That is the answer for even powers only.',
         show='*1* is the trap. That is the answer for *even* powers only.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '16 leaves 1. So 1.'), ('me', '16 is an even power.'), ('them', '21 is odd. So 4.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='4²¹ ÷ 5', cover_px=210)
