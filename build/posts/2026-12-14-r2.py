"""Reel 2026-12-14-r2, series Grad School: guess the average age of the NYU Stern Full-time MBA Class of 2028.
Voiced af_heart (speed 0.9), score v1, v3 standard (was v2).
Weekly plan: Monday 21:00 Reel = grad school. Weekly review 7 Dec: 25 to 32 s, the guess on screen at frame 0 as
lettered answer tiles with the question, no intro line; then the 10 s timer, the reveal with the source, at most one
extra fact, the follow card.

Facts read on 11 Dec 2026 from the primary source,
https://www.stern.nyu.edu/programs-admissions/full-time-mba/community/class-profile , heading "Class of 2028"
(Full-time MBA), read twice: "Average Age: 28 years", "100% Age Range: 23 - 37 years".
Guess options 24, 26 and 31 are labelled as guesses. No ranking, no admissions promise, no logo, no percentile
claim. Spoken lines avoid the school name (on screen "NYU Stern").
Built by the 3-day buffer run 11 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-14-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-14-r2"
GUESS = [("A", "24"), ("B", "26"), ("C", "28"), ("D", "31")]
AVG, LO, HI = 28, 23, 37
assert HI - LO == 14
assert GUESS[2][1] == str(AVG) and LO < AVG < HI

beats = [
    Beat(say='How old is the average student in this business school class? Guess.',
         show='How old is the *average* student in this business school class? *Guess.*',
         scene=('equation', {'lines': ['NYU Stern', 'Full-time MBA, Class of 2028', 'Average age?'], 'at': [0.0, 0.2, 0.4]})),
    Beat(say='You have ten seconds.',
         scene=('countdown', {'seconds': 10, 'delay': 1.0, 'question': ['NYU Stern, Full-time MBA Class of 2028.', 'What is the average age?'], 'choices': GUESS}),
         think=10),
    Beat(say='Twenty eight years old. So it is answer C.',
         show='*28* years old. So it is answer C.',
         scene=('lock', {'answer': 'C', 'label': '28', 'letters': 'ABCD'})),
    Beat(say='And the class runs from age twenty three all the way to thirty seven.',
         show='And the class runs from age *23* all the way to *37.*',
         scene=('circles', {'left': ('Youngest', '23', 150), 'right': ('Oldest', '37', 185), 'gap': 100})),
    Beat(say="That is from the school's own class profile.",
         show="That is from the school's own *class profile.*",
         scene=('list', {'title': 'Class of 2028', 'items': ['Average age: 28', 'Age range: 23 to 37', 'Source: NYU Stern class profile']})),
]

if __name__ == "__main__":
    main(ID, beats, series='Grad School', ground='forest', cover_title='Guess the average MBA age')
