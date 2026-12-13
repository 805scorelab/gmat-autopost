"""Reel 2026-12-16-r1, series GMAT Trick: how many integers from 1 to 1,000 are divisible by both 4 and 6.
Quant (number properties, LCM; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard (was v2)
with the 4 Dec retention rules. Control for the 16 Dec experiment (r3, trick-first): question-first hook.

Original question for 805 Score Lab: how many integers from 1 to 1,000 are divisible by both 4 and 6?
(A) 41 (B) 83 (C) 166 (D) 250 (E) 333.
Answer B, verified in build/items/2026-12-16-r1.py (direct count).
Trick: divisible by both 4 and 6 means divisible by their least common multiple, 12, not by 4 x 6 = 24.
1,000 / 12 = 83.3, so 83 (12 x 83 = 996).
Trap: A (41), counting multiples of 24 and missing 12, 36, 60, ...
Difficulty: our estimate, medium.
Quality-log next steps applied: hook strip lit at frame 0 with negative animation delays (15 Dec r1 step); the trap
beat has a moving element beyond the strike (15 Dec r2 step: 12, 36, 60 pop back in).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 13 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-16-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-16-r1"
CHOICES = [("A", "41"), ("B", "83"), ("C", "166"), ("D", "250"), ("E", "333")]
assert sum(1 for n in range(1, 1001) if n % 4 == 0 and n % 6 == 0) == 83 == 1000 // 12
assert 1000 // 24 == 41 and 12 * 83 == 996

beats = [
    Beat(say='One to one thousand. How many are divisible by four and six? There is a five second trick.',
         show='1 to 1000. How many are divisible by *4 and 6?* There is a *five second trick.*',
         scene=('equation', {'lines': ['1 to 1,000', 'divisible by 4 and 6?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['How many integers from 1 to 1,000 are divisible by both 4 and 6?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is B, eighty three.',
         show='The answer is *B,* 83.',
         scene=('lock', {'answer': 'B', 'label': '83'})),
    Beat(say='Fours and sixes meet every twelve. Twelve is the smallest number both go into.',
         show='Fours and sixes meet every *12.* 12 is the *smallest* number both go into.',
         scene=('list', {'title': 'Where they meet', 'items': ['4: 4, 8, 12, 16, 20, 24', '6: 6, 12, 18, 24', 'Both: 12, 24, 36, ...']})),
    Beat(say='One thousand over twelve is just over eighty three. So eighty three numbers.',
         show='1000 over 12 is just over 83. So *83* numbers.',
         scene=('equation', {'lines': ['1000 ÷ 12 = 83.3', '12 × 83 = 996', '83 numbers'], 'at': [0.2, 1.2, 2.4]})),
    Beat(say='Forty one is the trap. Four times six is twenty four, and that skips twelve, thirty six, and sixty.',
         show='*41* is the trap. 4 times 6 is 24, and that *skips* 12, 36, and 60.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '4 × 6 = 24. So 41.'), ('me', 'That skips 12, 36, 60.'), ('them', 'Right. They meet every 12.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Divisible by 4 and 6 up to 1,000?')
