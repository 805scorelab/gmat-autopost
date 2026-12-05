"""Reel 2026-12-06-r1, series 60-Second Challenge: handshakes in a group of 6. Quant. Voiced af_heart (rebuilt 5 Dec), score v1,
v2 style.

Original question for 805 Score Lab: in a group of 6 people, each person shakes hands exactly once with every other
person. How many handshakes take place?  (A) 12 (B) 15 (C) 21 (D) 30 (E) 36.
Answer B, verified in build/items/2026-12-06-r1.py (brute force over pairs).
Solve: person 1 shakes 5 hands, person 2 has 4 new ones, then 3, 2, 1: 5 + 4 + 3 + 2 + 1 = 15.
Trap: D (30), 6 x 5 without halving; every handshake gets counted from both sides.
Shortcut: handshakes = n x (n - 1) / 2.
Difficulty: our estimate, easy to medium.
Quality-log next step applied (5 Dec r1: rider dots 84 px, try 110 px): the people dots in this Reel are 104 px
with a person icon inside. Early follow line in the solving note (VP, 2 Dec test).
Usage: python3 posts/2026-12-06-r1.py
"""
import json
import math
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from itertools import combinations
from brand import bubbles
from reel import Beat, build
from reelkit import MINT, RED, choice_list, cover, follow_card, strike, think_scene

ID = "2026-12-06-r1"
CHOICES = [("A", "12"), ("B", "15"), ("C", "21"), ("D", "30"), ("E", "36")]
GOLD = "#ffd166"
N = 6
assert len(list(combinations(range(N), 2))) == 15 == 5 + 4 + 3 + 2 + 1 == N * (N - 1) // 2 and N * (N - 1) == 30
COLS = [MINT, GOLD, "#7aa7ff", "#ff9f7a", "#c9a7ff", "#7ae0ff"]
W, H, R = 760, 640, 250
PTS = [(W / 2 + R * math.cos(math.radians(-90 + 60 * k)), H / 2 + R * math.sin(math.radians(-90 + 60 * k)))
       for k in range(N)]
DRAW = ('<style>@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
        '@keyframes popn{0%{transform:scale(.2);opacity:0}70%{transform:scale(1.12);opacity:1}100%{transform:scale(1);opacity:1}}</style>')


def graph(edges=(), node_delay=0.0, node_step=0.15, scale=1.0):
    """edges: [(i, j, colour, delay)] lines drawn in; nodes pop in after node_delay."""
    s = [DRAW, f'<svg width="{W * scale:.0f}" height="{H * scale:.0f}" viewBox="0 0 {W} {H}" style="overflow:visible">']
    for i, j, c, dl in edges:
        (x1, y1), (x2, y2) = PTS[i], PTS[j]
        s.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{c}" stroke-width="9" '
                 f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" class=a '
                 f'style="animation:draw .45s {dl:.2f}s ease-out forwards"/>')
    for k, (x, y) in enumerate(PTS):
        s.append(f'<g class=a style="transform-box:fill-box;transform-origin:center;'
                 f'animation:popn .35s {node_delay + k * node_step:.2f}s both">'
                 f'<circle cx="{x:.0f}" cy="{y:.0f}" r="52" fill="{COLS[k]}" stroke="#000" stroke-width="6"/>'
                 f'<circle cx="{x:.0f}" cy="{y - 14:.0f}" r="13" fill="#06142B"/>'
                 f'<path d="M{x - 24:.0f} {y + 28:.0f}c0-18 11-28 24-28s24 10 24 28z" fill="#06142B"/></g>')
    s.append('</svg>')
    return "".join(s)


def chip(text, colour, delay, size=60):
    return (f'<div class=a style="padding:14px 28px;border-radius:22px;background:{colour};color:#06142B;'
            f'font:800 {size}px Montserrat;animation:pop .35s {delay:.2f}s both">{text}</div>')


HOOK = ('<div class=big style="font-size:100px">6 people.<br>How many <span class=mint>handshakes</span>?</div>'
        '<div style="margin-top:30px">' + graph(node_delay=0.2, scale=0.9) + '</div>')

QUESTION = ('<div style="font:700 54px/1.3 Inter">In a group of 6 people, each person shakes hands exactly once with '
            'every other person. How many handshakes take place?</div>'
            '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px 40px;margin-top:20px">'
            + "".join(f'<div style="font:800 62px Montserrat">({k}) {v}</div>' for k, v in CHOICES) + '</div>')

TRAP = ('<div class="big a" style="animation:in .4s both"><span style="position:relative">30' + strike(0.9, 14)
        + '</span></div>'
        '<div class="mid a" style="margin-top:50px;animation:in .4s 1.3s both">6 × 5 = 30</div>'
        f'<div class="mid a" style="margin-top:40px;animation:in .4s 2.6s both;color:{RED}">Counts every handshake<br>'
        'twice: A with B, B with A.</div>')

E1 = [(0, j, COLS[0], 0.8 + 0.35 * (j - 1)) for j in range(1, N)]
FIRST = ('<div class="mid mint a" style="animation:in .4s both">Person 1</div>'
         + graph(E1, node_step=0, scale=0.9)
         + '<div style="display:flex;gap:24px;margin-top:20px">' + chip("5 handshakes", MINT, 2.6) + '</div>')

REST, t = [], 0.6
for i in range(1, N - 1):
    for j in range(i + 1, N):
        REST.append((i, j, COLS[i], t))
        t += 0.22
    t += 0.35
COUNTS = [(4, 0.9), (3, 2.3), (2, 3.3), (1, 3.9)]
ALL = ('<div class="mid a" style="animation:in .4s both">Then only <span class=mint>new</span> ones</div>'
       + graph([(a, b, "#555", 0) for a, b, _, _ in E1] + REST, node_step=0, scale=0.9)
       + '<div style="display:flex;gap:18px;margin-top:20px">' + chip("5", MINT, 0.1, 56)
       + "".join(chip(f"+{n}", COLS[k + 1], d, 56) for k, (n, d) in enumerate(COUNTS)) + '</div>')

TOTAL = ('<div class="big a" style="animation:in .4s both">5 + 4 + 3 + 2 + 1</div>'
         '<div class="big a" style="margin-top:30px;font-size:200px;animation:pop .45s 1.4s both">= <span class=mint>15</span></div>'
         f'<div class=a style="margin-top:60px;animation:pop .4s 3.0s both">{bubbles("B")}</div>')

SHORT = ('<div class="mid mint a" style="animation:in .4s both">Shortcut</div>'
         '<div class="big a" style="margin-top:50px;animation:pop .4s .8s both">n × (n − 1) ÷ 2</div>'
         '<div class="mid a" style="margin-top:60px;animation:in .4s 2.2s both">6 × 5 = 30</div>'
         '<div class="big a" style="margin-top:20px;animation:pop .4s 3.4s both">30 ÷ 2 = <span class=mint>15</span></div>')

NOTE = "Answer right after the timer. New question daily: @805scorelab."

beats = [
    Beat("In a group of six, everyone shakes hands once with everyone else. Count every handshake. What is the total?",
         HOOK, sfx=[("pop", 0.2 + 0.15 * k) for k in range(6)]),
    Beat("Pick your answer.", '<div class="mid a" style="animation:in .4s both">Pick your answer</div>'
         + choice_list(CHOICES, font="800 92px Montserrat", gap=24),
         sfx=[("pop", t) for t in (0, .18, .36, .54, .72)], min_len=1.8),
    Beat("You have ten seconds. Go.", think_scene(QUESTION, 10, delay=1.6, note=NOTE), think=10),
    Beat("Thirty is the trap. Six times five counts every handshake twice.", TRAP,
         sfx=[("thump", 0.9), ("pop", 1.3), ("pop", 2.6)], min_len=3.6),
    Beat("The first person shakes hands with everyone else. That is five so far.", FIRST,
         sfx=[("pop", 0.8 + 0.35 * k) for k in range(5)] + [("ding", 2.6)], min_len=3.4),
    Beat("The next person has four new ones, then three, then two, then one.", ALL,
         sfx=[("pop", d) for _, d in COUNTS], min_len=4.8),
    Beat("Five plus four plus three plus two plus one is fifteen. So it is answer B.", TOTAL,
         sfx=[("ding", 1.4), ("pop", 3.0)], min_len=3.8),
    Beat("Shortcut. Multiply the group size by one less, then cut it in half.", SHORT,
         sfx=[("pop", 0.8), ("pop", 2.2), ("ding", 3.4)], min_len=4.2),
    Beat("Follow for a new question every day.", follow_card("B"), sfx=[("pop", 0.6), ("ding", 2.3)],
         pad_after=1.2),
]

COVER = cover("paper", "60-Second Challenge", "6 people.<br>How many<br>handshakes?", 118)

if __name__ == "__main__":
    res = build(ID, beats, COVER, voiced=True, seed=203)
    print(json.dumps({k: v for k, v in res["measures"].items() if k != "takes"}, default=float))
