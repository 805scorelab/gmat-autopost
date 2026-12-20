"""Reel 2026-12-21-r1, series GMAT Trick: trailing zeros of 2^10 x 5^12. Quant (number properties; weekly review
7 Dec favours these). Voiced af_heart (speed 0.9), score v1, v3 standard.
Control for the 21 Dec experiment (r3: situation hook; this Reel keeps the question-first hook with a promise).

Original question for 805 Score Lab: how many zeros are at the end of 2^10 x 5^12?
(A) 2 (B) 10 (C) 12 (D) 22 (E) 120. Answer B, verified in build/items/2026-12-21-r1.py.
Trick: every trailing zero is a 2 times a 5. Ten 2s and twelve 5s make ten pairs; the two extra 5s give 25 in front.
Trap: C (12), counting the fives only. Difficulty: our estimate, easy to medium.
Quality-log next steps applied: no list scene (20 Dec r1: list items run on a fixed clock); single-word emphasis
only, none at the end of the last beat (20 Dec r2); every line tested with voice.say first ("zeros" was dropped in
every take: voice.PRONOUNCE now spells it "zee-rows" for the synthesiser only).
Built by the Reels task 20 Dec.
Usage: python3 posts/2026-12-21-r1.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-21-r1"
CHOICES = [("A", "2"), ("B", "10"), ("C", "12"), ("D", "22"), ("E", "120")]
N = 2 ** 10 * 5 ** 12
assert N == 250_000_000_000 == 25 * 10 ** 10
assert len(str(N)) - len(str(N).rstrip("0")) == 10

beats = [
    Beat(say='Count the zeros at the end of this number. There is a three second trick.',
         show='Count the *zeros* at the end of this number. There is a *3* second trick.',
         scene=('equation', {'lines': ['2¹⁰ × 5¹²', 'How many 0s at the end?'], 'at': [-0.4, -0.2]})),
    Beat(say='You have ten seconds. Go.',
         scene=('countdown', {'seconds': 10, 'delay': 1.2, 'question': ['How many zeros end', '2¹⁰ × 5¹² ?'], 'choices': CHOICES}),
         think=10),
    Beat(say='The answer is B, ten.',
         show='The answer is *B,* 10.',
         scene=('lock', {'answer': 'B', 'label': '10'})),
    Beat(say='Every zero at the end needs a two and a five. Two times five is ten.',
         show='Every zero at the end needs a *2* and a *5.* 2 times 5 is 10.',
         scene=('equation', {'lines': ['2 × 5 = 10', 'each 0 needs a 2 and a 5'], 'at': [0.3, 2.0]})),
    Beat(say='We pair each two with a five. The twos run out first, at ten.',
         show='We pair each 2 with a 5. The 2s run out *first,* at 10.',
         scene=('circles', {'left': ('2s', '10', 150), 'right': ('5s', '12', 175), 'gap': 120})),
    Beat(say='Ten pairs, so ten zeros at the end. The two extra fives just give twenty five in front.',
         show='*10* pairs, so 10 zeros at the end. The two extra fives just give *25* in front.',
         scene=('equation', {'lines': ['10 pairs → 10¹⁰', '5 × 5 = 25', '250 000 000 000'], 'at': [0.2, 2.4, 3.6]})),
    Beat(say='Twelve is the trap. Each zero also needs a two.',
         show='*12* is the trap. Each zero also needs a 2.',
         scene=('chat', {'names': ('Study partner', 'You'), 't0': 0.0, 'messages': [('them', '12 fives, so 12 zeros.'), ('me', 'Each 0 needs a 2 too. Only 10.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='GMAT Trick', ground='mint', cover_title='Count the zeros in 3 seconds')
