"""Reel 2026-12-19-r1, series GMAT Trick: the largest of 7 consecutive even integers whose average is 40.
Quant (averages; weekly review 7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard.
Control for the 19 Dec experiment (r3: one-line caption; this Reel keeps the standard long caption).

Original question for 805 Score Lab: the average of 7 consecutive even integers is 40. What is the largest?
(A) 43 (B) 44 (C) 46 (D) 47 (E) 52.
Answer C, verified in build/items/2026-12-19-r1.py (brute force over starting values).
Trick: with an odd count of evenly spaced numbers, the average IS the middle number. 40 is 4th of 7; the largest is
3 steps of 2 higher: 46.
Trap: A (43), three steps of 1, forgetting the numbers are even.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (18 Dec r1/r3): powers not needed; no plural noun right after a spoken number
("seven even numbers in a row" is avoided on its own at line end); no comma list of numbers read aloud, each number
gets its own short sentence.
Built by the Reels task 18 Dec.
Usage: python3 posts/2026-12-19-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-19-r1"
CHOICES = [("A", "43"), ("B", "44"), ("C", "46"), ("D", "47"), ("E", "52")]
NUMS = [34, 36, 38, 40, 42, 44, 46]
assert sum(NUMS) / 7 == 40 and all(b - a == 2 for a, b in zip(NUMS, NUMS[1:])) and max(NUMS) == 46
assert NUMS[3] == 40 and 40 + 3 * 2 == 46 and 40 + 3 == 43

beats = [
    Beat(say='Seven even numbers in a row have an average of forty. Find the biggest one. You can skip the algebra.',
         show='7 even numbers in a row have an average of *40.* Find the *biggest* one. You can skip the *algebra.*',
         scene=('equation', {'lines': ['7 consecutive even integers', 'average = 40', 'largest = ?'], 'at': [-0.4, -0.2, -0.1]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['7 consecutive even integers.', 'Average 40. Largest?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, forty six.',
         show='The answer is *C,* 46.',
         scene=('lock', {'answer': 'C', 'label': '46'})),
    Beat(say='Evenly spaced numbers balance around the middle. So forty sits right in the middle.',
         show='Evenly spaced numbers *balance* around the middle. So 40 sits right in the *middle.*',
         scene=('equation', {'lines': ['34   36   38', '42   44   46', 'middle = 40'], 'at': [0.2, 1.4, 3.0]})),
    Beat(say='Three numbers sit above it. Each step adds two. Forty plus six gives forty six.',
         show='3 numbers sit *above* it. Each step adds *2.* 40 plus 6 gives *46.*',
         scene=('list', {'title': '3 steps of 2', 'items': ['40 → 42', '42 → 44', '44 → 46']})),
    Beat(say='Forty three is the trap. It steps up by one, but these numbers are even.',
         show='*43* is the trap. It steps up by 1, but these numbers are *even.*',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', '40, 41, 42, 43. So 43.'), ('me', 'Even: steps of 2.'), ('them', 'Oh. 46.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Biggest number in 5 seconds')
