"""Reel 2026-12-16-r3, series GMAT Trick, daily EXPERIMENT Reel (18:00, no grid position; owner 10 Dec).
Variable: answer-first (the trick is on screen and spoken at frame 0, then the question that uses it) vs the 12:30
control (r1), which is question-first with the "5-second trick" chip. Everything else follows the same standard:
voiced af_heart, score v1, 10 s timer (ticks in the last 5 s), answer right after the timer, follow card.
Logged in docs/daily/experiments.md.

Original question for 805 Score Lab: what is 31 x 29? (A) 869 (B) 891 (C) 899 (D) 900 (E) 901.
Answer C, verified in build/items/2026-12-16-r3.py.
Trick: two numbers the same distance from a round number: (30 + 1)(30 - 1) = 30^2 - 1^2 = 900 - 1 = 899.
Trap: D (900), squaring the middle and forgetting to subtract 1.
Difficulty: our estimate, easy to medium (short algebra, mental arithmetic).
Quality-log next step applied (15 Dec r3): no "divides" in spoken lines; frame 0 fully drawn (negative delays).
Early follow line in the solving note (VP, 2 Dec test). Built by the 3-day buffer run 13 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-16-r3.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-16-r3"
CHOICES = [("A", "869"), ("B", "891"), ("C", "899"), ("D", "900"), ("E", "901")]
assert 31 * 29 == 30 ** 2 - 1 == 899
assert all((m + d) * (m - d) == m * m - d * d for m in range(1, 200) for d in range(0, 50))

beats = [
    Beat(say='The trick first. Two numbers the same distance from a round number? Square the middle, minus the gap squared.',
         show='The *trick* first. 2 numbers the same distance from a round number? Square the *middle,* minus the *gap* squared.',
         scene=('equation', {'lines': ['(m + d)(m − d)', '= m² − d²'], 'at': [0.0, 0.3]})),
    Beat(say='Now use it. Thirty one times twenty nine. Pick your answer.',
         show='Now use it. *31 times 29.* Pick your answer.',
         scene=('circles', {'left': ('30 + 1', '31', 160), 'right': ('30 − 1', '29', 160), 'gap': 100})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['What is 31 × 29?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is C, eight hundred ninety nine.',
         show='The answer is *C,* 899.',
         scene=('lock', {'answer': 'C', 'label': '899'})),
    Beat(say='Thirty squared is nine hundred. One squared is one. Nine hundred minus one is eight hundred ninety nine.',
         show='30 squared is 900. 1 squared is 1. 900 minus 1 is *899.*',
         scene=('equation', {'lines': ['30² = 900', '1² = 1', '900 − 1 = 899'], 'at': [0.2, 1.6, 2.8]})),
    Beat(say='Nine hundred is the trap. You still take away the one.',
         show='*900* is the trap. You still *take away* the one.',
         scene=('chat', {'names': ('Study partner', 'You'), 'messages': [('them', 'Just square 30. 900.'), ('me', 'Minus 1 squared.'), ('them', 'So 899.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='paper', cover_title='31 × 29 in 3 seconds')
