"""Carousel graphics (owner, 28 Nov: "carousels with more graphics and more engaging"). Our own SVG/HTML drawings
only: no stock, no AI images, no logos. Every function returns an HTML fragment for a Deck slide body and uses the
slide's colour variables (--ink, --acc, --soft, --line, --c1 blue, --c2 gold, --red, --good), so it works on every
ground. Sizes assume the 904 px wide body of a 1080 x 1350 slide.

Pick graphics that ACT OUT the idea: people for counts and groups, bars for comparisons, a number line for ranges,
remainders and averages, a Venn for overlapping sets, a table for Data Insights, a pie for parts of a whole, a
balance for weighted averages, steps for a method, vs panels for traps and comparisons.
"""

ICONS = {
    "person": '<circle cx="20" cy="12" r="8"/><path d="M5 39c0-9 7-15 15-15s15 6 15 15z"/>',
    "clock": '<circle cx="20" cy="20" r="16" fill="none" stroke-width="4"/><path d="M20 10v11l7 5" fill="none" stroke-width="4" stroke-linecap="round"/>',
    "check": '<path d="M7 21l9 9 17-19" fill="none" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>',
    "cross": '<path d="M9 9l22 22M31 9L9 31" fill="none" stroke-width="6" stroke-linecap="round"/>',
    "bulb": '<path d="M20 4a12 12 0 0 0-7 22v5h14v-5A12 12 0 0 0 20 4z"/><rect x="14" y="33" width="12" height="4" rx="2"/>',
    "target": '<circle cx="20" cy="20" r="16" fill="none" stroke-width="4"/><circle cx="20" cy="20" r="9" fill="none" stroke-width="4"/><circle cx="20" cy="20" r="3"/>',
    "cap": '<path d="M2 15L20 7l18 8-18 8z"/><path d="M9 19v8c0 3 5 6 11 6s11-3 11-6v-8l-11 5z"/>',
    "book": '<path d="M4 8c6-2 11-1 16 3v24c-5-4-10-5-16-3zM36 8c-6-2-11-1-16 3v24c5-4 10-5 16-3z"/>',
    "chart": '<rect x="5" y="22" width="7" height="13" rx="1"/><rect x="16" y="14" width="7" height="21" rx="1"/><rect x="27" y="6" width="7" height="29" rx="1"/>',
    "bookmark": '<path d="M10 4h20v32l-10-7-10 7z"/>',
    "share": '<path d="M5 20l30-14-9 30-6-12z"/>',
    "calendar": '<rect x="4" y="8" width="32" height="28" rx="4" fill="none" stroke-width="4"/><path d="M4 16h32M12 4v8M28 4v8" stroke-width="4"/>',
    "coin": '<circle cx="20" cy="20" r="16"/><text x="20" y="27" text-anchor="middle" font-size="20" font-weight="800" fill="var(--bg)">$</text>',
    "warning": '<path d="M20 4l17 31H3z"/><rect x="18" y="14" width="4" height="11" rx="2" fill="var(--bg)"/><circle cx="20" cy="30" r="2.5" fill="var(--bg)"/>',
}


def icon(name, size=64, colour="var(--ink)"):
    body = ICONS[name]
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 40 40" style="flex:none;fill:{colour};stroke:{colour}">'
            f'{body}</svg>')


def people(n, colour="var(--c1)", cols=10, size=56, highlight=0, highlight_colour="var(--acc)", gap=10):
    """n person icons in a grid; the last `highlight` ones in a second colour (e.g. the 4 left over)."""
    cells = "".join(icon("person", size, highlight_colour if i >= n - highlight else colour) for i in range(n))
    return f'<div style="display:grid;grid-template-columns:repeat({cols},{size}px);gap:{gap}px">{cells}</div>'


def bars(values, labels, highlight=None, unit="", height=420, colours=None, max_value=None):
    """Vertical bars with value labels on top. highlight: index drawn in the accent colour."""
    top = max_value or max(values)
    cols = ""
    for i, (v, lab) in enumerate(zip(values, labels)):
        c = (colours or [])[i] if colours else ("var(--acc)" if i == highlight else "var(--line)")
        h = max(6, v / top * height)
        cols += (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end">'
                 f'<div style="font:800 46px Montserrat;margin-bottom:12px">{v}{unit}</div>'
                 f'<div style="width:100%;height:{h:.0f}px;background:{c};border-radius:18px 18px 6px 6px"></div>'
                 f'<div style="font:600 34px Inter;margin-top:14px;text-align:center">{lab}</div></div>')
    return f'<div style="display:flex;gap:28px;align-items:flex-end;height:{height + 140}px">{cols}</div>'


def number_line(lo, hi, marks=(), points=(), span=None, ticks=None, width=880):
    """A number line from lo to hi. marks: [(value, label)] under the line; points: [(value, colour, label)] dots
    above it; span: (a, b, colour) a highlighted range; ticks: step between small ticks."""
    def x(v):
        return 30 + (v - lo) / (hi - lo) * (width - 60)
    svg = [f'<line x1="20" y1="120" x2="{width - 20}" y2="120" stroke="var(--ink)" stroke-width="6" stroke-linecap="round"/>']
    if span:
        a, b, c = span
        svg.append(f'<rect x="{x(a):.0f}" y="108" width="{x(b) - x(a):.0f}" height="24" rx="12" fill="{c}"/>')
    if ticks:
        v = lo
        while v <= hi + 1e-9:
            svg.append(f'<line x1="{x(v):.0f}" y1="106" x2="{x(v):.0f}" y2="134" stroke="var(--ink)" stroke-width="4"/>')
            v += ticks
    for v, lab in marks:
        svg.append(f'<line x1="{x(v):.0f}" y1="100" x2="{x(v):.0f}" y2="140" stroke="var(--ink)" stroke-width="5"/>'
                   f'<text x="{x(v):.0f}" y="196" text-anchor="middle" font-family="Montserrat" font-weight="800" '
                   f'font-size="46" fill="var(--ink)">{lab}</text>')
    for k, pt in enumerate(points):
        v, c, lab = pt[:3]
        below = pt[3] if len(pt) > 3 else (k % 2 == 1)        # alternate labels above/below so close points don't clash
        svg.append(f'<circle cx="{x(v):.0f}" cy="120" r="22" fill="{c}" stroke="var(--bg)" stroke-width="6"/>'
                   f'<text x="{x(v):.0f}" y="{196 if below else 70}" text-anchor="middle" font-family="Montserrat" '
                   f'font-weight="800" font-size="44" fill="{c}">{lab}</text>')
    return f'<svg width="{width}" height="220" viewBox="0 0 {width} 220">{"".join(svg)}</svg>'


def venn(left, right, a_only, both, b_only, total=None, width=880):
    """Two overlapping sets with counts. total: shown in the corner as the universe size."""
    t = (f'<text x="{width - 20}" y="44" text-anchor="end" font-family="Inter" font-weight="700" font-size="34" '
         f'fill="var(--ink)">Total {total}</text>') if total is not None else ""
    return (f'<svg width="{width}" height="470" viewBox="0 0 {width} 470">{t}'
            f'<circle cx="{width / 2 - 135}" cy="255" r="200" fill="var(--c1)" fill-opacity=".28" stroke="var(--c1)" stroke-width="6"/>'
            f'<circle cx="{width / 2 + 135}" cy="255" r="200" fill="var(--c2)" fill-opacity=".28" stroke="var(--c2)" stroke-width="6"/>'
            f'<text x="{width / 2 - 135}" y="40" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="40" fill="var(--c1)">{left}</text>'
            f'<text x="{width / 2 + 135}" y="40" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="40" fill="var(--c2)">{right}</text>'
            f'<text x="{width / 2 - 230}" y="275" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="64" fill="var(--ink)">{a_only}</text>'
            f'<text x="{width / 2}" y="275" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="64" fill="var(--ink)">{both}</text>'
            f'<text x="{width / 2 + 230}" y="275" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="64" fill="var(--ink)">{b_only}</text></svg>')


def table(headers, rows, highlight_rows=(), highlight_cols=(), font=36):
    """A Data Insights style table. highlight_rows / highlight_cols: indexes filled in the accent colour."""
    th = "".join(f'<th style="padding:16px 18px;text-align:left;font:800 {font}px Montserrat;'
                 f'border-bottom:5px solid var(--ink)">{h}</th>' for h in headers)
    trs = ""
    for r, row in enumerate(rows):
        tds = ""
        for c, cell in enumerate(row):
            on = r in highlight_rows or c in highlight_cols
            style = "background:var(--acc);color:var(--acc-ink);font-weight:700;" if on else ""
            tds += f'<td style="padding:14px 18px;font:500 {font}px Inter;{style}">{cell}</td>'
        trs += f'<tr style="border-bottom:2px solid var(--line)">{tds}</tr>'
    return (f'<table style="width:100%;border-collapse:collapse;background:var(--soft);border-radius:18px;'
            f'overflow:hidden"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>')


def pie(parts, size=360, hole=0.55):
    """A donut chart. parts: [(fraction, colour, label)] summing to 1; labels go in a legend on the right."""
    import math
    r, cx = size / 2, size / 2
    rin = r * hole
    a0, paths, legend = -math.pi / 2, "", ""
    for frac, colour, label in parts:
        a1 = a0 + frac * 2 * math.pi
        large = 1 if frac > 0.5 else 0
        p = (f"M{cx + r * math.cos(a0):.1f},{cx + r * math.sin(a0):.1f} A{r},{r} 0 {large} 1 "
             f"{cx + r * math.cos(a1):.1f},{cx + r * math.sin(a1):.1f} L{cx + rin * math.cos(a1):.1f},"
             f"{cx + rin * math.sin(a1):.1f} A{rin},{rin} 0 {large} 0 {cx + rin * math.cos(a0):.1f},"
             f"{cx + rin * math.sin(a0):.1f} Z")
        paths += f'<path d="{p}" fill="{colour}"/>'
        legend += (f'<div style="display:flex;align-items:center;gap:16px;margin:10px 0">'
                   f'<span style="width:36px;height:36px;border-radius:9px;background:{colour}"></span>'
                   f'<span style="font:700 40px Inter">{label}</span></div>')
        a0 = a1
    return (f'<div style="display:flex;align-items:center;gap:50px"><svg width="{size}" height="{size}">{paths}</svg>'
            f'<div>{legend}</div></div>')


def balance(left_label, left_weight, right_label, right_weight, tilt_to=None):
    """A seesaw: heavier side sinks. tilt_to: 'left' or 'right' (defaults to the heavier side)."""
    side = tilt_to or ("right" if right_weight > left_weight else "left")
    deg = 7 if side == "right" else -7
    lw, rw = 90 + left_weight * 2, 90 + right_weight * 2
    return (f'<div style="position:relative;height:400px">'
            f'<div style="position:absolute;left:50%;bottom:20px;width:0;height:0;border-left:70px solid transparent;'
            f'border-right:70px solid transparent;border-bottom:120px solid var(--ink);transform:translateX(-70px)"></div>'
            f'<div style="position:absolute;left:30px;right:30px;bottom:140px;height:16px;border-radius:8px;'
            f'background:var(--ink);transform:rotate({deg}deg);transform-origin:50% 50%">'
            f'<div style="position:absolute;left:0;bottom:16px;width:{lw}px;height:{lw}px;border-radius:20px;'
            f'background:var(--c1);display:flex;align-items:center;justify-content:center;font:800 {min(60, lw // 3)}px Montserrat;'
            f'color:#fff;flex-direction:column">{left_label}</div>'
            f'<div style="position:absolute;right:0;bottom:16px;width:{rw}px;height:{rw}px;border-radius:20px;'
            f'background:var(--c2);display:flex;align-items:center;justify-content:center;font:800 {min(60, rw // 3)}px Montserrat;'
            f'color:#111">{right_label}</div></div></div>')


def steps(items, start=1):
    """A numbered method: big number badges joined by a line, one short line each."""
    rows = ""
    for i, text in enumerate(items):
        last = i == len(items) - 1
        line = "" if last else ('<div style="position:absolute;left:46px;top:96px;bottom:-26px;width:6px;'
                                'background:var(--line)"></div>')
        rows += (f'<div style="position:relative;display:flex;gap:34px;align-items:flex-start;margin-bottom:26px">{line}'
                 f'<div style="flex:none;width:98px;height:98px;border-radius:50%;background:var(--acc);'
                 f'color:var(--acc-ink);display:flex;align-items:center;justify-content:center;font:800 50px Montserrat">'
                 f'{start + i}</div><div style="font:600 44px/1.3 Inter;padding-top:18px">{text}</div></div>')
    return rows


def vs(left_title, left_body, right_title, right_body, left_bad=True):
    """Two panels side by side: the trap (crossed) and the right way (checked)."""
    def panel(title, body, good):
        colour = "var(--good)" if good else "var(--red)"
        return (f'<div style="flex:1;background:var(--soft);border:5px solid {colour};border-radius:28px;padding:30px">'
                f'<div style="display:flex;align-items:center;gap:16px">{icon("check" if good else "cross", 54, colour)}'
                f'<span style="font:800 46px Montserrat;color:{colour}">{title}</span></div>'
                f'<div style="font:600 40px/1.35 Inter;margin-top:20px">{body}</div></div>')
    return (f'<div style="display:flex;gap:26px">{panel(left_title, left_body, not left_bad)}'
            f'{panel(right_title, right_body, left_bad)}</div>')


def big_number(value, label, colour="var(--acc)", size=220):
    return (f'<div style="font:800 {size}px/1 Montserrat;color:{colour};letter-spacing:-.04em">{value}</div>'
            f'<div style="font:700 44px Inter;margin-top:14px">{label}</div>')


def sticker(text, colour="var(--acc)", ink="var(--acc-ink)", rotate=-4):
    """A tilted note for a tip or a warning."""
    return (f'<div style="display:inline-block;background:{colour};color:{ink};font:800 42px/1.2 Montserrat;'
            f'padding:22px 32px;border-radius:20px;transform:rotate({rotate}deg);box-shadow:0 10px 0 var(--line)">'
            f'{text}</div>')


def swipe_hint(text="Swipe"):
    return (f'<div style="display:inline-flex;align-items:center;gap:18px;font:800 40px Montserrat">{text}'
            f'<svg width="90" height="40" viewBox="0 0 90 40"><path d="M4 20h74M62 6l16 14-16 14" fill="none" '
            f'stroke="var(--ink)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
