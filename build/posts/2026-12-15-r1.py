"""Reel 2026-12-15-r1, series GMAT Trick: how many integers from 1 to 100 contain the digit 7. Quant (counting and
digit patterns; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard (was v2) with the 4 Dec
retention rules. Control for the 15 Dec experiment (r3, music off): same standard, music on.

Original question for 805 Score Lab: how many integers from 1 to 100 contain the digit 7 at least once?
(A) 10 (B) 19 (C) 20 (D) 21 (E) 28.
Answer B, verified in build/items/2026-12-15-r1.py (direct count).
Trick: 7 in the units place: 7, 17, ..., 97 (10 numbers, one column of the 1 to 100 grid); 7 in the tens place:
70 to 79 (10 numbers, one row). The row and the column cross at 77, so 10 + 10 - 1 = 19.
Trap: C (20), counting 77 twice.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (14 Dec r1): one equation per line from the start.
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 12 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-15-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-15-r1"
CHOICES = [("A", "10"), ("B", "19"), ("C", "20"), ("D", "21"), ("E", "28")]
UNITS = [n for n in range(1, 101) if n % 10 == 7]
TENS = [n for n in range(1, 101) if n // 10 == 7]
assert len(UNITS) == 10 and len(TENS) == 10 and set(UNITS) & set(TENS) == {77}
assert sum("7" in str(n) for n in range(1, 101)) == 19 == len(set(UNITS) | set(TENS))

beats = [
    Beat(say='One to one hundred. How many have a seven in them? There is a five second trick.',
         show='1 to 100. How many have a *7* in them? There is a *five second trick.*',
         scene=('equation', {'lines': ['1, 2, 3, ..., 100', 'How many have a 7?'], 'at': [0.0, 0.3]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['How many integers from 1 to 100 contain the digit 7 at least once?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is B, nineteen.',
         show='The answer is *B,* 19.',
         scene=('lock', {'answer': 'B', 'label': '19'})),
    Beat(say='Ten numbers end in seven. Ten more are in the seventies.',
         show='10 numbers *end* in 7. 10 more are in the *seventies.*',
         scene=('circles', {'left': ('Ends in 7', '10', 160), 'right': ('In the 70s', '10', 160), 'gap': 60})),
    Beat(say='But seventy seven is in both lists. So ten plus ten minus one. Nineteen.',
         show='But 77 is in *both* lists. So 10 plus 10 minus 1. *19.*',
         scene=('circles', {'left': ('Ends in 7', '10', 160), 'right': ('In the 70s', '10', 160), 'gap': -90})),
    Beat(say='Twenty is the trap. It counts seventy seven twice.',
         show='*20* is the trap. It counts 77 *twice.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '10 + 10 = 20.'), ('me', '77 is in both.'), ('them', 'So 10 + 10 − 1 = 19.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='How many have a 7? 1 to 100')
