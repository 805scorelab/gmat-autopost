"""Carousel 2026-12-01-c2, series Meme: "just one more minute" on a Quant question. Original meme for 805 Score Lab.

Weekly plan (docs/daily/daily-run.md 0.5): Tuesday 18:00 carousel = meme. First meme carousel.
Format drawn by us: "Nobody: / Me on Quant question 4:" text panel, chat bubble, simple shape faces and clocks in our
own SVG. No meme image, film or TV still, real person, logo or recognisable character. Nobody is mocked for a score.
Takeaway (true, from docs/exam-facts.md): Quant is 21 questions in 45 minutes, about 2 minutes 8 seconds each
(arithmetic from the official counts, not a GMAC recommendation); you may review and change up to 3 answers per
section. The "about 2 minutes" cut-off is our advice, labelled as ours.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts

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
d.add('<div style="margin-top:110px"><span class=chip>GMAT meme</span>'
      '<h2 style="margin-top:44px;opacity:.7">Nobody:</h2>'
      '<h1 style="margin-top:30px;font-size:96px">Me on Quant<br>question 4:</h1>'
      f'<div style="display:flex;align-items:center;gap:36px;margin-top:40px">{face(True)}'
      f'{bubble("Just one more<br>minute.")}</div></div>')
d.add('<div style="margin-top:110px"><span class=chip>7 minutes later</span>'
      f'<div style="margin-top:50px">{clock("7:00", 250, "#ff6b6b")}</div>'
      f'<div style="display:flex;align-items:center;gap:36px;margin-top:40px">{face(False)}'
      f'{bubble("Okay, ONE more<br>minute.", GOLD)}</div>'
      '<p style="margin-top:50px;opacity:.85">Questions 5 to 21: still waiting.</p></div>')
d.add('<div style="margin-top:110px"><span class=chip>The real takeaway</span>'
      '<h2 style="margin-top:40px">45 minutes, 21 questions.</h2>'
      f'<div style="margin-top:40px">{clock("≈ 2:08", 75, MINT, 150)}</div>'
      '<p style="margin-top:30px">That is the average per Quant question.</p>'
      '<p style="margin-top:30px"><b>Our rule:</b> no plan after about 2 minutes? Make your best guess, note the '
      'number and move on.</p></div>')
d.add('<div style="margin-top:150px"><span class=chip>Save this</span>'
      '<h2 style="margin-top:40px">A guess now is not final.</h2>'
      '<p style="margin-top:44px">On the GMAT you can review your answers and change <b>up to 3</b> per section, '
      'if time is left at the end.</p>'
      '<p style="margin-top:44px">So spend the minutes where you have a plan. Follow for a new question every day.</p>'
      '</div>')

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
