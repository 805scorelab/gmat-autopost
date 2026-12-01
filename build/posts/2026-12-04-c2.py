"""Carousel 2026-12-04-c2, series Meme: the tiny word NOT in a Critical Reasoning question. Original meme for
805 Score Lab.

Weekly plan (docs/daily/daily-run.md 0.5): Friday 18:00 carousel = meme.
Format drawn by us: "Me, reading a CR question:" chat bubbles and simple shape faces in our own SVG (same face style
as 2026-12-01-c2). No meme image, film or TV still, real person, logo or recognisable character. Nobody is mocked.
Takeaway (true by how the question is built): in "Each of the following weakens the argument EXCEPT" or "does NOT
weaken", four choices do weaken it and the answer is the one that does not. Reading the question stem first is our
advice, labelled as ours. Critical Reasoning is in the Verbal section (docs/exam-facts.md).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-04-c2"
MINT, GOLD, NAVY, RED = "#BFFBD1", "#ffd166", "#06142B", "#ff6b6b"


def face(calm=True, size=190):
    mouth = ('<path d="M70 135 q30 26 60 0" stroke="#06142B" stroke-width="9" fill="none" stroke-linecap="round"/>'
             if calm else
             '<ellipse cx="100" cy="142" rx="20" ry="24" fill="#06142B"/>')
    eyes = ('<circle cx="70" cy="85" r="10" fill="#06142B"/><circle cx="130" cy="85" r="10" fill="#06142B"/>'
            if calm else
            '<circle cx="70" cy="82" r="17" fill="#fff" stroke="#06142B" stroke-width="6"/>'
            '<circle cx="130" cy="82" r="17" fill="#fff" stroke="#06142B" stroke-width="6"/>'
            '<circle cx="70" cy="82" r="6" fill="#06142B"/><circle cx="130" cy="82" r="6" fill="#06142B"/>')
    drop = '' if calm else '<path d="M168 36 q14 22 0 34 q-14 -12 0 -34z" fill="#7aa7ff"/>'
    col = MINT if calm else GOLD
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 200 200" style="flex:none">'
            f'<circle cx="100" cy="100" r="90" fill="{col}"/>{eyes}{mouth}{drop}</svg>')


def bubble(text, col="#ffffff", ink=NAVY, size=54):
    return (f'<div style="display:inline-block;background:{col};color:{ink};border-radius:40px 40px 40px 8px;'
            f'padding:26px 36px;font:700 {size}px/1.2 Inter">{text}</div>')


def stem(highlight=False):
    w = (f'<span style="background:{RED};color:#fff;padding:0 14px;border-radius:12px">NOT</span>' if highlight
         else '<span style="font-size:30px;opacity:.75">not</span>')
    return ('<div style="background:#fff;color:#06142B;border-radius:28px;padding:34px 38px;font:600 46px/1.35 Inter;'
            f'box-shadow:0 12px 0 rgba(0,0,0,.25)">Which of the following does {w} weaken the argument?</div>')


d = Deck("Meme", ground="forest")
d.add('<div style="margin:auto 0"><span class=chip>GMAT meme</span>'
      '<h1 style="margin-top:40px;font-size:92px">Me, reading a<br>CR question:</h1>'
      f'<div style="display:flex;align-items:center;gap:32px;margin-top:44px">{face(True)}'
      f'{bubble("Easy. Find the one<br>that weakens it.")}</div>'
      f'<div style="margin-top:56px">{g.swipe_hint()}</div></div>')
d.add('<div style="margin:auto 0"><span class=chip>The actual question</span>'
      f'<div style="margin-top:44px">{stem(False)}</div>'
      f'<div style="display:flex;align-items:center;gap:32px;margin-top:50px">{face(False)}'
      f'{bubble("Wait. NOT?", GOLD)}</div>'
      f'<div style="margin-top:46px">{g.sticker("Already picked the best weakener.", "var(--red)", "#fff", -3)}</div>'
      '</div>')
d.add(parts.visual_step("Read the question line first.",
                        stem(True) + '<div style="margin-top:44px">'
                        + g.steps(["Spot NOT or EXCEPT.", "4 choices do the job.",
                                   "Pick the odd one out."]) + "</div>"))
d.add(parts.recap_v2("Flip the task.", "In an EXCEPT or NOT question, cross out every choice that weakens. "
                     "The one left standing is the answer.", "4 weaken, <span class=acc>1</span> does not",
                     "check"))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
