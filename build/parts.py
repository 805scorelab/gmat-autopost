"""Slide bodies for carousels. Each function returns the HTML that goes inside a Deck slide (brand.Deck.add).
Text rules: headline 3 to 7 words, at most ~25 words of body per slide, digits on screen, no em dashes."""

from brand import bubbles


def cover(hook, chip):
    """Slide 1: the hook (6 words or fewer) and the empty bubble row. Kept inside the grid's 3:4 crop."""
    return (f'<div style="margin-top:200px"><span class=chip>{chip}</span>'
            f'<h1 style="margin-top:40px">{hook}</h1><div style="margin-top:70px">{bubbles()}</div></div>')


def stake(headline, body):
    """Slide 2: why it matters. Also works as a second cover if Instagram re-shows the carousel from slide 2."""
    return f'<div style="margin-top:210px"><h2>{headline}</h2><p style="margin-top:44px">{body}</p></div>'


def question(stem_paragraphs, choices):
    paras = "".join(f'<p style="margin-top:{0 if i == 0 else 30}px">{p}</p>' for i, p in enumerate(stem_paragraphs))
    opts = "<br>".join(f"({l}) {v}" for l, v in choices.items())
    return (f'<div style="margin-top:90px">{paras}<div class=choices style="margin-top:44px">{opts}</div>'
            f'<p style="margin-top:36px;font-size:32px;opacity:.75">Pick one before you swipe.</p></div>')


def solve(headline, lines, note=None):
    """One idea per slide: a headline and up to 4 lines of working."""
    math = "<br>".join(lines)
    extra = f'<p style="margin-top:44px">{note}</p>' if note else ""
    return (f'<div style="margin-top:120px"><h2>{headline}</h2>'
            f'<div class=math style="margin-top:56px">{math}</div>{extra}</div>')


def answer(headline, letter, note):
    return (f'<div style="margin-top:150px"><h2>{headline}</h2><div style="margin-top:60px">{bubbles(letter)}</div>'
            f'<p style="margin-top:56px">{note}</p></div>')


def trap(letter, headline, body):
    return (f'<div style="margin-top:150px"><span class=chip>Trap answer: {letter}</span>'
            f'<h2 style="margin-top:40px">{headline}</h2><p style="margin-top:44px">{body}</p></div>')


def recap(headline, rule, example):
    """The screenshot slide: readable with no context."""
    return (f'<div style="margin-top:150px"><span class=chip>Save this</span><h2 style="margin-top:40px">{headline}</h2>'
            f'<p style="margin-top:44px"><b>{rule}</b></p><div class=math style="margin-top:44px">{example}</div></div>')


def cta(headline, body):
    return (f'<div style="margin-top:260px"><h1 style="font-size:96px">{headline}</h1>'
            f'<p style="margin-top:50px">{body}</p></div>')


# ---------------------------------------------------------------------------------------------------------------
# v2 slides (owner, 28 Nov: "carousels with more graphics and more engaging"). Every content slide carries a
# graphic from graphics.py; text is shorter and bigger. Use these for all new decks.
import graphics as g


def cover_v3(hook, visual):
    """The carousel cover standard (owner, 31 Dec 2026: "better, cleaner covers"). One hook (2 to 6 words, <br> for a
    line break, class acc for one accented word) and ONE big picture that fills the space under it: a graphic from
    graphics.py or a plain drawn shape, at most 3 short words of text in it. The frame adds the series name, the handle
    and one arrow. No chip, no difficulty, no sticker, no sentence under the picture: those go on later slides."""
    import re
    from brand import CLEAN_COVER
    n = len(re.sub(r"<[^>]+>", " ", re.sub(r"</?(sup|sub|b|span)[^>]*>", "", hook)).split())
    assert 2 <= n <= 6, f"cover hook has {n} words; 2 to 6 allowed"
    assert visual and "rotate(" not in visual, "one big picture, no sticker"
    return (f'{CLEAN_COVER}<h1 style="font-size:112px;text-wrap:balance">{hook}</h1>'
            f'<div style="flex:1;min-height:0;display:flex;align-items:center;justify-content:center;'
            f'padding-top:44px"><div style="width:100%">{visual}</div></div>')


def cover_v2(*_, **__):
    raise RuntimeError("cover_v2 was retired on 31 Dec 2026 (owner: cleaner covers): use parts.cover_v3(hook, visual)")


def question_v2(stem_html, choices, visual="", ask="Comment your letter"):
    """The question as a card, an optional graphic, the choices as option tiles, and the ask chip."""
    tiles = "".join(
        f'<div style="display:flex;align-items:center;gap:22px;background:var(--soft);border-radius:22px;'
        f'padding:12px 20px"><div class=bubble style="width:72px;height:72px;font-size:36px;border-width:5px">{l}'
        f'</div><span style="font:700 42px Inter">{v}</span></div>' for l, v in choices.items())
    return (f'<div style="font:500 40px/1.38 Inter">{stem_html}</div>'
            + (f'<div style="margin-top:24px">{visual}</div>' if visual else "")
            + f'<div style="margin-top:26px;display:grid;grid-template-columns:1fr 1fr;gap:14px">{tiles}</div>'
            f'<div style="margin-top:24px"><span class=chip>{ask}</span></div>')


def visual_step(headline, visual, caption=""):
    """One idea per slide: a 3 to 7 word headline, the graphic that shows it, one short line."""
    cap = f'<div style="font:600 42px/1.35 Inter;margin-top:30px">{caption}</div>' if caption else ""
    return (f'<div style="margin:auto 0"><h2>{headline}</h2><div style="margin-top:40px">{visual}</div>{cap}</div>')


def answer_v2(letter, value, note):
    from brand import bubbles as _b
    return (f'<div style="margin:auto 0"><div style="display:flex;align-items:center;gap:40px">'
            f'<div class="bubble on" style="width:220px;height:220px;font-size:120px;border-width:10px">{letter}</div>'
            f'<div>{g.big_number(value, "The answer", size=170)}</div></div>'
            f'<div style="margin-top:46px">{_b(letter)}</div>'
            f'<div style="font:600 44px/1.35 Inter;margin-top:44px">{note}</div></div>')


def trap_v2(letter, value, why, right_title="Right way", right_body=""):
    return (f'<div style="margin:auto 0"><div>{g.sticker("Trap answer", "var(--red)", "#fff", -3)}</div>'
            f'<div style="margin-top:44px">{g.vs(f"({letter}) {value}", why, right_title, right_body)}</div></div>')


def recap_v2(title, rule, example, icon_name="bulb"):
    """The screenshot slide: an index card with an icon, the rule in bold, one worked line."""
    return (f'<div style="margin:auto 0;background:var(--soft);border:5px solid var(--acc);border-radius:32px;'
            f'padding:44px"><div style="display:flex;align-items:center;gap:24px">{g.icon(icon_name, 80, "var(--acc)")}'
            f'<span class=chip>Save this</span></div><h2 style="margin-top:30px">{title}</h2>'
            f'<div style="font:700 46px/1.35 Inter;margin-top:24px">{rule}</div>'
            f'<div class=math style="margin-top:26px">{example}</div></div>')


def cta_v2(headline="Save it.", body="New question every day.", handle="@805scorelab"):
    """Last slide: one big ask plus the follow line, with drawn icons (no logos)."""
    row = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px;flex:1">'
                  f'<div style="width:150px;height:150px;border-radius:40px;background:var(--soft);display:flex;'
                  f'align-items:center;justify-content:center">{g.icon(n, 80, c)}</div>'
                  f'<span style="font:700 34px Inter">{t}</span></div>'
                  for n, c, t in (("bookmark", "var(--acc)", "Save"), ("share", "var(--ink)", "Send to a friend"),
                                  ("person", "var(--ink)", "Follow")))
    return (f'<div style="margin:auto 0"><h1 style="font-size:120px">{headline}</h1>'
            f'<div style="font:600 46px Inter;margin-top:24px">{body}</div>'
            f'<div style="display:flex;gap:20px;margin-top:80px">{row}</div>'
            f'<div style="font:800 52px Montserrat;margin-top:70px">{handle}</div></div>')
