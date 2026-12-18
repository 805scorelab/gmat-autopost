"""Reel 2026-12-19-r2, series Grad School: guess how many different employers the Duke Fuqua Daytime MBA Class of 2028
came from. Voiced af_heart (speed 0.9), score v1, v3 standard. Weekly plan: Saturday 21:00 Reel = grad school.
Weekly review 7 Dec: 25 to 32 s, the guess on screen at frame 0, then the 10 s timer, the reveal with the source,
at most one extra fact, the follow card.

Facts read twice on 18 Dec 2026 from the primary source, Duke Fuqua "Daytime MBA Class Profile", "Class of 2028":
https://fuqua.duke.edu/programs/daytime-mba/class-profile (also served at www.fuqua.duke.edu): Class Size 359;
Employers 253; Undergraduate Institutions Represented 244; Average Age 29.
Guess options 60, 150 and 340 are labelled as guesses. No ranking, no admissions promise, no logo.
Spoken lines avoid the school name (on screen "Duke Fuqua").
Built by the Reels task 18 Dec.
Usage: python3 posts/2026-12-19-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-19-r2"
GUESS = [("A", "60"), ("B", "150"), ("C", "253"), ("D", "340")]
CLASS, EMPLOYERS, SCHOOLS = 359, 253, 244
assert GUESS[2][1] == str(EMPLOYERS) and len({g for _, g in GUESS}) == 4 and EMPLOYERS < CLASS

beats = [
    Beat(say='A class of three hundred fifty nine. Guess how many different places they worked before school.',
         show='A class of *359.* *Guess* how many different places they worked before *school.*',
         scene=('equation', {'lines': ['Duke Fuqua', 'Daytime MBA, Class of 2028', '359 students. Employers?'], 'at': [-0.4, -0.2, -0.1]})),
    Beat(say='You have ten seconds.',
         scene=('countdown', {'seconds': 10, 'delay': 1.0, 'question': ['Duke Fuqua, Daytime MBA Class of 2028.', 'How many different employers?'], 'choices': GUESS}),
         think=10),
    Beat(say='Two hundred fifty three. So it is answer C.',
         show='*253.* So it is answer C.',
         scene=('lock', {'answer': 'C', 'label': '253', 'letters': 'ABCD'})),
    Beat(say='And they studied at two hundred forty four different colleges.',
         show='And they studied at *244* different colleges.',
         scene=('circles', {'left': ('Employers', '253', 170), 'right': ('Colleges', '244', 165), 'gap': 100})),
    Beat(say='This comes from the official class profile.',
         show='This comes from the official *class profile.*',
         scene=('list', {'title': 'Source: Duke Fuqua', 'items': ['Class profile, 2028', '253 employers, 244 colleges']})),
]

if __name__ == "__main__":
    main(ID, beats, series='Grad School', ground='forest', cover_title='359 students. How many employers?')
