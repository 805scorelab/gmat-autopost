"""Carousel 2026-12-01-c2, series Meme: "just one more minute" on a Quant question. Original meme for 805 Score Lab.

Weekly plan (docs/daily/daily-run.md 0.5): Tuesday 18:00 carousel = meme. First meme carousel.
Format drawn by us: "Nobody: / Me on Quant question 4:" text panel, chat bubble, simple shape faces and clocks in our
own SVG. No meme image, film or TV still, real person, logo or recognisable character. Nobody is mocked for a score.
Takeaway (true, from docs/exam-facts.md): Quant is 21 questions in 45 minutes, about 2 minutes 8 seconds each
(arithmetic from the official counts, not a GMAC recommendation); you may review and change up to 3 answers per
section. The "about 2 minutes" cut-off is our advice, labelled as ours.
Rebuilt 29 Nov 2026 to the v2 carousel standard: graphics.py sticker on the panel, takeaway as visual_step and
recap_v2 (same id, slot and grid position 40).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-01-c2"
s = 45 * 60 / 21
assert int(s // 60) == 2   # 128.57 s = 2 min 8.57 s, shown as "about 2:08"
assert int(s % 60) == 8
MINT, GOLD, NAVY = "#BFFBD1", "#ffd166", "#06142B"


def face(calm=True, size=200):
    mouth = ('<path d="M70 135 q30 26 60 0" stroke="#06142B" stroke-width="9" fill="none" stroke-linecap="round"/>'
             if calm else
             '<path d="M62 140 q12 -14 24 0 t24 0 t24 0" stroke="#06142B" stroke-width="9" fill="none" '
             'stroke-linecap="round"/>')
    drop = '' if calm else '<path d="M165 40 q14 22 0 34 q-14 -12 0 -34z" fill="#7aa7ff"/>'
    col = MINT if calm else GOLD
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 200 200"><circle cx="100" cy="100" r="90" fill="{col}"/>'
            f'<circle cx="70" cy="85" r="10" fill="#06142B"/><circle cx="130" cy="85" r="10" fill="#06142B"/>'
            f'{mouth}{drop}</svg>')


def clock(label, angle, col, size=170):
    return (f'<div style="display:flex;align-items:center;gap:22px"><svg width="{size}" height="{size}" '
            f'viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" stroke="#fff" stroke-width="12" fill="none"/>'
            f'<line x1="100" y1="100" x2="100" y2="38" stroke="{col}" stroke-width="12" stroke-linecap="round" '
            f'transform="rotate({angle} 100 100)"/></svg>'
            f'<span style="font:800 92px Montserrat;color:{col}">{label}</span></div>')


def bubble(text, col="#ffffff", ink=NAVY, size=56):
    return (f'<div style="display:inline-block;background:{col};color:{ink};border-radius:40px 40px 40px 8px;'
            f'padding:26px 38px;font:700 {size}px/1.2 Inter;margin-top:30px">{text}</div>')


d = Deck("Meme", ground="forest")
d.add('<div style="margin:auto 0"><span class=chip>GMAT meme</span>'
      '<h2 style="margin-top:44px;opacity:.7">Nobody:</h2>'
      '<h1 style="margin-top:30px;font-size:96px">Me on Quant<br>question 4:</h1>'
      f'<div style="display:flex;align-items:center;gap:36px;margin-top:40px">{face(True)}'
      f'{bubble("Just one more<br>minute.")}</div></div>')
d.add('<div style="margin:auto 0"><span class=chip>7 minutes later</span>'
      f'<div style="margin-top:50px">{clock("7:00", 250, "#ff6b6b")}</div>'
      f'<div style="display:flex;align-items:center;gap:36px;margin-top:40px">{face(False)}'
      f'{bubble("Okay, ONE more<br>minute.", GOLD)}</div>'
      f'<div style="margin-top:50px">{g.sticker("Questions 5 to 21: still waiting.", "var(--red)", "#fff", -3)}</div>'
      '</div>')
d.add(parts.visual_step("45 minutes, 21 questions.",
                        clock("≈ 2:08", 75, "var(--acc)", 130)
                        + '<div style="font:600 42px Inter;margin-top:20px">Average per Quant question.</div>'
                        + '<div style="margin-top:40px">'
                        + g.sticker("Our rule: no plan after<br>about 2 minutes?<br>Guess, note it, move on.",
                                    "var(--acc)", "var(--acc-ink)", -2) + "</div>"))
d.add(parts.recap_v2("A guess now is not final.", "You can review and change up to 3 answers per section, if time "
                     "is left at the end.", "Up to <span class=acc>3</span> changes per section", "check"))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
