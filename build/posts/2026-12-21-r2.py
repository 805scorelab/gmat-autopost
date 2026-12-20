"""Reel 2026-12-21-r2, series Grad School: guess how many undergraduate institutions the Texas McCombs Full-Time MBA
Class of 2028 came from. Voiced af_heart (speed 0.9), score v1, v3 standard. Weekly plan: Monday 21:00 Reel = grad
school. Weekly review 7 Dec: 25 to 32 s, the guess on screen at frame 0, the 10 s timer, the reveal with the source,
at most one extra fact, the follow card.

Facts read on 20 Dec 2026 (live fetch) from the primary source, Texas McCombs "Full-Time MBA Class Profile",
heading "CLASS OF 2028": https://www.mccombs.utexas.edu/graduate/mba/full-time-mba/admissions/class-profile/
Class size 220 (entering fall 2026); Institutions represented 129; Age 29 (average).
Guess options 45, 90 and 210 are labelled as guesses. No ranking, no admissions promise, no logo.
Built by the Reels task 20 Dec.
Usage: python3 posts/2026-12-21-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-21-r2"
GUESS = [("A", "45"), ("B", "90"), ("C", "129"), ("D", "210")]
CLASS, INSTITUTIONS, AGE = 220, 129, 29
assert GUESS[2][1] == str(INSTITUTIONS) and len({g for _, g in GUESS}) == 4 and INSTITUTIONS < CLASS

beats = [
    Beat(say='A class of two hundred twenty. Guess how many different colleges they came from.',
         show='A class of *220.* *Guess* how many different colleges they came from.',
         scene=('equation', {'lines': ['Texas McCombs', 'Full-Time MBA, Class of 2028', '220 students. Colleges?'], 'at': [-0.4, -0.2, -0.1]})),
    Beat(say='You have ten seconds.',
         scene=('countdown', {'seconds': 10, 'delay': 1.0, 'question': ['Texas McCombs, Full-Time MBA Class of 2028.', 'How many undergrad institutions?'], 'choices': GUESS}),
         think=10),
    Beat(say='One hundred twenty nine. So it is answer C.',
         show='*129.* So it is answer C.',
         scene=('lock', {'answer': 'C', 'label': '129', 'letters': 'ABCD'})),
    Beat(say='And their average age is twenty nine.',
         show='And their average age is *29.*',
         scene=('circles', {'left': ('Class size', '220', 170), 'right': ('Average age', '29', 120), 'gap': 110})),
    Beat(say='This comes from the official class profile.',
         show='This comes from the official class *profile.*',
         scene=('list', {'title': 'Source: Texas McCombs', 'items': ['Class profile, 2028', '129 institutions, age 29']})),
]

if __name__ == "__main__":
    main(ID, beats, series='Grad School', ground='forest', cover_title='220 students. How many colleges?')
