"""Reel 2026-12-17-r2, series Grad School: guess how many languages the UVA Darden Full-Time MBA Class of 2028 speaks.
Voiced af_heart (speed 0.9), score v1, v3 standard. Weekly plan: Thursday 21:00 Reel = grad school. Weekly review
7 Dec: 25 to 32 s, the guess on screen at frame 0, then the 10 s timer, the reveal with the source, at most one extra
fact, the follow card.

Facts read on 16 Dec 2026 from the primary source, two pages of the school's site that agree:
https://www.darden.virginia.edu/mba/admissions/class-profile and
https://www.darden.virginia.edu/mba/community/class-profile , "Class of 2028 (as of Fall 2026)", Full-Time MBA:
"collectively speak 44 languages", "represent 194 undergraduate institutions and 38 countries".
Guess options 18, 60 and 80 are labelled as guesses. No ranking, no admissions promise, no logo.
Spoken lines avoid the school name (on screen "UVA Darden").
Built by the Reels task 16 Dec.
Usage: python3 posts/2026-12-17-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-17-r2"
GUESS = [("A", "18"), ("B", "44"), ("C", "60"), ("D", "80")]
LANGUAGES, COUNTRIES = 44, 38
assert GUESS[1][1] == str(LANGUAGES) and len({g for _, g in GUESS}) == 4

beats = [
    Beat(say='Guess how many languages this business school class speaks.',
         show='*Guess* how many *languages* this business school class speaks.',
         scene=('equation', {'lines': ['UVA Darden', 'Full-Time MBA, Class of 2028', 'Languages spoken?'], 'at': [0.0, 0.2, 0.4]})),
    Beat(say='You have ten seconds.',
         scene=('countdown', {'seconds': 10, 'delay': 1.0, 'question': ['UVA Darden, Full-Time MBA Class of 2028.', 'How many languages does the class speak?'], 'choices': GUESS}),
         think=10),
    Beat(say='Forty four languages. So it is answer B.',
         show='*44* languages. So it is answer B.',
         scene=('lock', {'answer': 'B', 'label': '44', 'letters': 'ABCD'})),
    Beat(say='And the class comes from thirty eight nations.',
         show='And the class comes from *38* nations.',
         scene=('circles', {'left': ('Languages', '44', 170), 'right': ('Nations', '38', 155), 'gap': 100})),
    Beat(say='This comes from the official class profile.',
         show='This comes from the official *class profile.*',
         scene=('list', {'title': 'Source: UVA Darden', 'items': ['Class profile, 2028', '44 languages, 38 countries']})),
]

if __name__ == "__main__":
    main(ID, beats, series='Grad School', ground='forest', cover_title='How many languages in one class?')
