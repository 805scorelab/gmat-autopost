"""805 Score Lab: Eight Perfect Shuffles (studio-shuffle-v1). Pillar A, counterintuitive mathematics.

Question: what do eight perfect shuffles do to a 52-card deck?
Signature mechanism (the mathematics is the spectacle, shown as motion of the counted objects): the deck lies in a
ribbon spread on a velvet close-up mat, every card enamelled in its own colour so the starting order reads as one
spectrum. A perfect out-shuffle is acted out literally: the deck is cut into two halves of 26 that slide apart and
spread to double spacing, then zip together card by card (top card stays on top). Seven shuffles scatter the
spectrum; the eighth zips it back into perfect order, and the counter of cards in their starting place jumps from
2 or 4 straight to 52 on that frame.
Second, bigger reveal in a new representation: the spread flies into a ring of 51 seats (seat 0 at the top, the
bottom card fixed in the middle). Every card hops from seat p to seat 2p (minus 51 when it passes 50) at once, eight
times, each leaving a thread in its colour; the threads weave a string figure and after the eighth hop every card is
home: 2^8 = 256 = 5 x 51 + 1.

One authoritative model: position(card, k) = card x 2^k mod 51 (card 51 fixed), checked against a literal
interleaving simulation; drawing, HUD counters and sound events all read it. Verified in
docs/studio/verification/studio-shuffle-v1.md.
Environment: a midnight-blue velvet close-up mat under a warm spotlight, ivory-edged enamel cards with gilt frames.
All art and sound procedural and original.
"""
import functools
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kit import gfx as G, typo as Ty, motion as M, sound as S  # noqa: E402
from kit.production import produce, word_t  # noqa: E402
import reel3 as R  # noqa: E402

ID = "studio-shuffle-v1"
W, H = G.W, G.H
SX = 512.0
IVORY, GOLD, LIGHT = (246, 240, 226), (242, 200, 112), (214, 222, 236)
N = 52
CW, CH = 560, 400            # card sprite (landscape: the cards lie sideways on the mat)
SQ = 0.42                    # the mat is seen at an angle: cards foreshortened vertically
TOP, PITCH = 488.0, 16.0     # ribbon spread: card at position p has its top edge at TOP + PITCH p
SPLIT = 230.0                # half-deck offset during a shuffle (halves never overlap, both inside the frame)
HALF = .8                    # the halves shrink while apart
RC = (540.0, 934.0)          # ring centre
RR = 356.0                   # ring radius
TILE = 0.11                  # card scale in the ring


# ---------------------------------------------------------------- the model (exact integers)
def out_shuffle(deck):
    top, bot = deck[:N // 2], deck[N // 2:]
    return [c for pair in zip(top, bot) for c in pair]


def pos_after(card, k):
    """position of `card` (= its starting position, 0 = top) after k perfect out-shuffles"""
    return card if card == N - 1 else (card * pow(2, k, N - 1)) % (N - 1)


def deck_after(k):
    d = [0] * N
    for c in range(N):
        d[pos_after(c, k)] = c
    return d


_d = list(range(N))
for _k in range(1, 9):
    _d = out_shuffle(_d)
    assert _d == deck_after(_k)
    assert (_d == list(range(N))) == (_k == 8)
FIXED = [sum(deck_after(k)[p] == p for p in range(N)) for k in range(9)]
assert FIXED == [52, 2, 4, 2, 4, 2, 4, 2, 52]
assert pow(2, 8) == 5 * 51 + 1
ORBIT1 = [pow(2, h, 51) for h in range(9)]
assert ORBIT1 == [1, 2, 4, 8, 16, 32, 13, 26, 1]


def seat_after(card, h):
    """ring: card in seat p hops to 2p mod 51; card 51 sits in the middle"""
    return pos_after(card, h)


# ---------------------------------------------------------------- narration
beats = [R.Beat(say="What do eight perfect shuffles do to a deck?", show="What do *eight* perfect shuffles do to a deck?"),
         R.Beat(say="Each one cuts the deck in half, and weaves it back together.",
                show="Each one *cuts* the deck in half, and *weaves* it back together."),
         R.Beat(say="The colors scatter, again and again.", show="The colors *scatter,* again and again."),
         R.Beat(say="Shuffle eight: every card is back.", show="Shuffle *eight:* every card is *back.*"),
         R.Beat(say="Why? Every card doubles its seat on a loop of fifty-one.",
                show="Why? Every card *doubles* its seat on a loop of 51."),
         R.Beat(say="Two to the eighth is five laps plus one. Home.", show="2 to the 8th is *5 laps plus 1.* *Home.*"),
         R.Beat(say="Send this to a card player.", show="Send this to a card player.")]


def times(tl):
    q = [b["start"] for b in tl]
    T = {"q": q}
    T["unfurl"] = -.8           # frame 0 already shows half the spread falling into place
    T["unfurld"] = .9
    # shuffle 1, slow: split on "cuts", weave on "weaves"
    s1a = min(word_t(tl, 1, "cuts") - .12, 1.35)     # the cut starts during the question
    s1w = word_t(tl, 1, "weaves") - .1
    sh = [(s1a, s1w - s1a, .8)]                      # (start, split duration, weave duration)
    s8_land = word_t(tl, 3, "back") - .05
    s8_start = s8_land - .9
    t0 = s1w + .8 + .06
    span = s8_start - .06 - t0
    ws = [1.25, 1.12, 1.0, .9, .82, .76]              # shuffles 2..7 accelerate
    u = span / sum(ws)
    for w in ws:
        d = w * u
        sh.append((t0, .42 * d, .58 * d - .04))
        t0 += d
    sh.append((s8_start, .36, .54))                       # shuffle 8 lands on "back"
    T["sh"] = sh
    T["home8"] = s8_land
    T["why"] = q[4]
    T["ring"] = q[4] + .3        # the "back in order" headline holds about 1.4 s before the ring
    T["ringd"] = 1.15
    h1 = max(word_t(tl, 4, "doubles") - .08, T["ring"] + T["ringd"] + .05)
    hend = word_t(tl, 5, "home") - .05
    hw = [1.35, 1.2, 1.08, 1.0, .95, .92, .9, 1.05]
    u = (hend - h1) / sum(hw)
    hops, t0 = [], h1
    for w in hw:
        hops.append((t0, .72 * w * u))
        t0 += w * u
    T["hops"] = hops
    T["hend"] = hops[-1][0] + hops[-1][1]
    T["laps"] = word_t(tl, 5, "laps") - .15
    T["cta"] = q[6]
    assert all(d > .15 for _, d, _ in sh[1:7]), sh
    assert sh[0][0] > T["unfurld"] + .2 and sh[1][0] >= sh[0][0] + sh[0][1] + sh[0][2]
    assert h1 + .4 < T["laps"] < T["hend"]
    return T


# ---------------------------------------------------------------- deck state over time
def shuffles_done(t, T):
    return sum(1 for a, sd, wd in T["sh"] if t >= a + sd + wd)


def spread_y(p):
    return TOP + PITCH * p


def deck_cards(t, T):
    """list of (card, x, ytop, squash, scale, rot_deg, layer) in drawing order, or ring placements"""
    k = shuffles_done(t, T)
    cur = None
    for i, (a, sd, wd) in enumerate(T["sh"]):
        if a <= t < a + sd + wd:
            cur = (i, a, sd, wd)
    out = []
    if cur is None:
        d = deck_after(k)
        for p, c in enumerate(d):
            y = spread_y(p)
            if t < T["unfurld"]:                        # the squared deck unfurls into the ribbon spread
                kk = M.prog(t, T["unfurl"] + .012 * p, .5, M.NATURAL)
                y = TOP + (y - TOP) * kk
            out.append((c, 540.0, y, SQ, 1.0, 0.0))
        return out, k, None
    i, a, sd, wd = cur
    d = deck_after(i)
    half = N // 2
    ks = M.prog(t, a, sd, M.CONTROL)
    kw = M.prog(t, a + sd, wd, M.CONTROL)
    items = []
    for p, c in enumerate(d):
        if p < half:
            tgt, side = 2 * p, -1
        else:
            tgt, side = 2 * (p - half) + 1, 1
        y = spread_y(p) + (spread_y(tgt) - spread_y(p)) * ks
        x = 540 + side * SPLIT * ks
        sc = 1 - (1 - HALF) * ks
        if kw > 0:                                      # the zip: halves slide home, alternate cards interleave
            stag = .5 * (tgt / (N - 1))
            kz = M.prog(t, a + sd + stag * wd * .45, wd * .55 + .001, M.CONTROL) if wd > .3 else kw
            x = 540 + side * SPLIT * (1 - kz)
            sc = 1 - (1 - HALF) * (1 - kz)
        order = tgt if kw > 0 else p
        items.append((order, (c, x, y, SQ, sc, 0.0)))
    items.sort(key=lambda z: z[0])
    return [it for _, it in items], k, (i, ks, kw)


SPIN = [0.0]                 # finale: the finished ring turns slowly (degrees), set per frame


def ring_xy(seat, r=RR):
    a = math.radians(-90 + SPIN[0] + 360.0 * seat / (N - 1))
    return RC[0] + r * math.cos(a), RC[1] + r * math.sin(a), a


def hop_state(t, T):
    """(hops completed, current hop index or None, eased progress)"""
    done = 0
    for j, (a, d) in enumerate(T["hops"]):
        if t >= a + d:
            done = j + 1
        elif t >= a:
            return done, j, M.prog(t, a, d, M.CONTROL)
    return done, None, 0.0


def ring_cards(t, T):
    """cards flying from the spread into the ring, then hopping seat p -> 2p mod 51"""
    kr0 = T["ring"]
    done, cur, kh = hop_state(t, T)
    out = []
    for c in range(N):
        stg = .011 * c
        kr = M.prog(t, kr0 + stg, T["ringd"] - .011 * 51, M.CONTROL)
        if c == N - 1:
            tx, ty, ang = RC[0], RC[1], -math.pi / 2 + math.radians(SPIN[0])
            sc_r = TILE * 1.35
        else:
            s0 = seat_after(c, done)
            if cur is not None:
                s1 = seat_after(c, done + 1)
                x0, y0, a0 = ring_xy(s0)
                x1, y1, a1 = ring_xy(s1)
                tx, ty = x0 + (x1 - x0) * kh, y0 + (y1 - y0) * kh
                da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
                ang = a0 + da * kh
            else:
                tx, ty, ang = ring_xy(s0)
            sc_r = TILE
        if kr < 1:
            sx_, sy_ = 540.0, spread_y(c) + SQ * CH / 2
            x = sx_ + (tx - sx_) * kr
            y = sy_ + (ty - sy_) * kr - 160 * math.sin(math.pi * kr) * (1 - c / 60)
            sc = 1.0 + (sc_r - 1.0) * kr
            sq = SQ + (1 - SQ) * kr
            rot = math.degrees(-(ang + math.pi / 2)) * kr
            out.append((c, x, y, sq, sc, rot, True))
        else:
            out.append((c, tx, ty, 1.0, sc_r, math.degrees(-(ang + math.pi / 2)), True))
    return out, done, cur, kh


# ---------------------------------------------------------------- art
def hue_col(c):
    h = (c / N) * 179.0
    hsv = np.uint8([[[int(h) % 180, 190, 236]]])
    r, g, b = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[0, 0]
    return int(r), int(g), int(b)


@functools.lru_cache(N)
def card_sprite(c):
    s = np.zeros((CH, CW, 4), np.uint8)
    rgbm = np.zeros((CH, CW, 3), np.uint8)
    m3 = np.zeros((CH, CW, 3), np.uint8)
    G.rrect(m3, (1, 1, CW - 2, CH - 2), 26, (255, 255, 255))
    mask = m3[..., 0]
    rgbm[:] = (240, 233, 214)                                       # ivory stock
    col = np.array(hue_col(c), np.float32)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    inner = np.zeros((CH, CW, 3), np.uint8)
    G.rrect(inner, (16, 14, CW - 17, CH - 15), 18, (255, 255, 255))
    im = inner[..., 0:1].astype(np.float32) / 255
    # enamel: the card's colour, a soft top light and a fine engraved guilloche (two crossing wave families)
    light = 1.08 - .22 * (yy / CH) - .06 * ((xx - CW * .3) / CW) ** 2
    g1 = .5 + .5 * np.cos(2 * np.pi * (xx + 9 * np.sin(yy / 23.0)) / 11.0)
    g2 = .5 + .5 * np.cos(2 * np.pi * (yy + 7 * np.sin(xx / 31.0)) / 13.0)
    eng = 1 - .1 * (g1 * g2) ** 3
    rose = np.hypot(xx - CW / 2, (yy - CH / 2) * 1.25)
    ring = .5 + .5 * np.cos(rose / 5.5)
    medal = np.where(rose < 128, 1 - .12 * ring ** 4, 1.0)
    enamel = col[None, None, :] * (light * eng * medal)[..., None]
    out = rgbm.astype(np.float32) * (1 - im) + enamel * im
    # gilt hairline frames and a central rosette outline
    gilt = np.zeros((CH, CW, 3), np.uint8)
    G.rrect(gilt, (24, 22, CW - 25, CH - 23), 14, (255, 255, 255))
    G.rrect(gilt, (27, 25, CW - 28, CH - 26), 12, (0, 0, 0))
    out = np.where(gilt[..., :1] > 127, np.array([224, 186, 104], np.float32), out)
    cv2.circle(out, (CW // 2, CH // 2), 128, (226, 190, 110), 2, cv2.LINE_AA)
    cv2.circle(out, (CW // 2, CH // 2), 118, (226, 190, 110), 1, cv2.LINE_AA)
    # top edge: card thickness (a bright edge over a dark line) so each card in the spread reads separately
    out[2:5, :] = out[2:5, :] * .55 + 255 * .45
    out[0:2, :] = out[0:2, :] * .35
    s[..., :3] = np.clip(out, 0, 255).astype(np.uint8)
    s[..., 3] = mask
    return s


_SQ_CACHE = {}


def card_view(c, sq, sc, rot):
    key = (c, round(sq, 2), round(sc, 3), round(rot, 1))
    if key in _SQ_CACHE:
        return _SQ_CACHE[key]
    s = card_sprite(c)
    w = max(2, int(round(CW * sc)))
    h = max(2, int(round(CH * sc * sq)))
    v = cv2.resize(s, (w, h), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    if rot:
        v = G.transform(v, 1.0, rot)
    if len(_SQ_CACHE) > 4000:
        _SQ_CACHE.clear()
    _SQ_CACHE[key] = v
    return v


@functools.lru_cache(1)
def velvet():
    rng = np.random.default_rng(805)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array((14, 22, 52), np.float32)
    # pile: long soft streaks with a brushed direction, plus fine grain
    n = rng.standard_normal((H // 8, W // 8)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 3)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    streak = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=9)
    spot = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 930) / 820) ** 2))
    sheen = 1 + .1 * n / (np.abs(n).max() + 1e-6) + .05 * streak / (np.abs(streak).max() + 1e-6)
    img = base[None, None, :] * (0.5 + 1.15 * spot)[..., None] * sheen[..., None]
    img += np.array((44, 34, 18), np.float32)[None, None, :] * (spot ** 3)[..., None]     # warm spotlight
    img += rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    # stitched gilt border of the close-up mat
    out = np.clip(img, 0, 255).astype(np.uint8)
    for inset, col, w in ((30, (70, 58, 36), 2),):
        G.polyline(out, [(inset, inset + 140), (W - inset, inset + 140), (W - inset, H - inset - 100),
                         (inset, H - inset - 100)], col, w, closed=True)
    return out


@functools.lru_cache(1)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip(1.1 - .4 * np.hypot((xx - 540) / 820, (yy - 940) / 1200) ** 2, .45, 1.0)
    band = 1 - .42 * np.exp(-((yy - 380) / 150) ** 2) - .4 * np.exp(-((yy - 1490) / 110) ** 2)
    return (v * band).astype(np.float32)


def draw_card(img, light, c, x, y, sq, sc, rot, centre=False, rim=None, alpha=1.0):
    v = card_view(c, sq, sc, rot)
    h, w = v.shape[:2]
    if centre:
        x0, y0 = x - w / 2, y - h / 2
    else:
        x0, y0 = x - w / 2, y
    G.over(img, v, x0, y0, alpha)
    if rim is not None and light is not None:
        G.circle(light, (x, y + (0 if centre else h / 2)), max(w, h) * .55, rim)


# ---------------------------------------------------------------- HUD
def hud_rows(t, T):
    sh = T["sh"]
    k = shuffles_done(t, T)
    s1a, s1s, s1w = sh[0]
    if t < s1a:
        return [("52 CARDS: A 68-DIGIT NUMBER OF ORDERS", 34, LIGHT, 800), ("8 perfect shuffles. Then?", 56, GOLD, 900)], "q"
    if t < T["ring"]:
        cur = next((i for i, (a, sd, wd) in enumerate(sh) if a <= t < a + sd + wd), None)
        n = (cur + 1) if cur is not None else k
        if k == 8:
            return [("SHUFFLES DONE: 8", 60, GOLD, 900), ("all 52 cards back in order", 46, GOLD, 900)], "s8"
        if cur == 0 and t < s1a + s1s:
            second = ("cut exactly in half: 26 and 26", 42, LIGHT, 800)
        elif cur == 0:
            second = ("zip together, top card stays on top", 40, LIGHT, 800)
        else:
            second = (f"cards in their starting place: {FIXED[k]}", 42, LIGHT, 800)
            return [(f"SHUFFLES DONE: {k}", 60, IVORY, 900), second], f"d{k}"
        return [(f"SHUFFLE {n}", 60, IVORY, 900), second], f"s{n}{second[0][:4]}"
    done, cur, kh = hop_state(t, T)
    if t < T["hops"][0][0]:
        return [("card in seat p hops to seat 2p", 42, IVORY, 800), ("past 50? count on round the loop", 40, LIGHT, 800)], "r"
    if t < T["hend"]:
        path = " \u2192 ".join(str(s) for s in ORBIT1[:done + 1])
        v = 2 ** done
        q, r = divmod(v, 51)
        second = (f"counted round: {v} seats = {q} lap{'s' if q != 1 else ''} + {r}" if q else
                  f"counted round: {v} seat{'s' if v > 1 else ''}, no lap yet", 42 if q else 40, GOLD if q else LIGHT, 900)
        return [(f"gold card: seat {path}", 36, IVORY, 800), second], f"h{done}"
    return [("256 = 5 \u00d7 51 + 1", 44, IVORY, 900), ("every card home", 56, GOLD, 900)], "home"


def hud(img, t, T):
    rows, key = hud_rows(t, T)
    if not hasattr(hud, "keys"):
        hud.keys = {}
    if key not in hud.keys or hud.keys[key] > t:
        hud.keys[key] = t
    k = 1.0 if key == "q" else M.prog(t, hud.keys[key], .2)
    lay = img.copy()
    G.rrect(lay, (70, 262, 954, 476), 28, (8, 12, 28))
    img[:] = G.mix(img, lay, .86)
    y = 326
    for i, (s, px, col, wt) in enumerate(rows):
        tag = "fixcount" if "starting place" in s else f"h{i}"     # the count truly alternates 2, 4, 2 (display() checks it)
        Ty.put(img, s, SX, y + 12 * (1 - k), px, wt, col, "mm", .55 + .45 * k, tag=tag)
        y += px * .9 + 50
    hud.state = rows


# ---------------------------------------------------------------- frame
def frame(t, T, tl, end):
    if not hasattr(frame, "cap") or frame.cap_end != end:
        frame.cap = Ty.Caption(tl, end, y=1500, ink=IVORY, accent=GOLD, px=46, maxw=820, cx=SX)
        frame.cap.hide = [(T["cta"] - .05, end + 1)]
        frame.cap_end = end
    img = velvet().copy()
    light = np.zeros((H, W, 3), np.uint8)
    ring_on = t >= T["ring"]
    SPIN[0] = 0.0 if t < T["hend"] else 14.0 * (t - T["hend"]) ** 1.15
    st = {}
    if not ring_on:
        cards, k, cur = deck_cards(t, T)
        st["k"] = k
        st["positions"] = {}
        # contact shadow under the spread
        if cur is None:
            G.shadow(img, 540, (TOP + spread_y(N - 1) + SQ * CH) / 2 + 20, CW * .52, (spread_y(N - 1) - TOP + SQ * CH) * .55, .5, .4)
        else:
            _, ks, kw = cur
            off = SPLIT * ks * (1 - kw)
            for sx in (-1, 1):
                G.shadow(img, 540 + sx * off, (TOP + spread_y(N - 1) + SQ * CH) / 2 + 20, CW * .52 * (1 - (1 - HALF) * ks * (1 - kw)),
                         (spread_y(N - 1) - TOP + SQ * CH) * .55, .38, .4)
        for c, x, y, sq, sc, rot in cards:
            draw_card(img, None, c, x, y, sq, sc, rot)
        if cur is None:
            d = deck_after(k)
            st["positions"] = {c: p for p, c in enumerate(d)}
            if k > 0:                                    # gold markers beside every card in its starting place
                for p_, c in enumerate(d):
                    if c == p_:
                        y = spread_y(p_) + 8
                        x = 540 - CW / 2 - 22
                        G.poly(img, [(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], GOLD)
                        G.circle(light, (x, y), 10, (70, 54, 20))
        # the return to order: a light wave runs down the spread
        h8 = T["home8"]
        if h8 <= t < h8 + .9:
            yw = TOP + (spread_y(N - 1) + SQ * CH - TOP) * M.prog(t, h8, .7, M.NATURAL)
            for c in range(N):
                yc = spread_y(c) + 6
                a = math.exp(-((yc - yw) / 60) ** 2)
                if a > .02:
                    G.line(light, (540 - CW / 2 + 20, yc), (540 + CW / 2 - 20, yc), tuple(int(v * .7 * a) for v in hue_col(c)), 6)
    else:
        cards, done, cur, kh = ring_cards(t, T)
        st["hops"] = done
        threads = np.zeros_like(light)
        tk = M.prog(t, T["ring"] + T["ringd"] - .2, .35) * (1 - M.prog(t, T["hend"] + .05, .3))
        # the seat ring: a gilt circle with 51 ticks
        cv2.circle(img, (int(RC[0]), int(RC[1])), int(RR), (120, 98, 56), 2, cv2.LINE_AA)
        for s in range(N - 1):
            x0, y0, _ = ring_xy(s, RR - 44)
            x1, y1, _ = ring_xy(s, RR - 54)
            G.line(img, (x0, y0), (x1, y1), (150, 124, 70), 2)
        for c in range(N - 1):                           # threads of every completed (and current) hop
            for h in range(done + (1 if cur is not None else 0)):
                s0, s1 = seat_after(c, h), seat_after(c, h + 1)
                if s0 == s1:
                    continue
                x0, y0, _ = ring_xy(s0, RR - 36)
                x1, y1, _ = ring_xy(s1, RR - 36)
                kk = 1.0 if h < done else kh
                col = tuple(int(v * .42) for v in hue_col(c))
                G.line(threads, (x0, y0), (x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk), col, 2)
        G.glow(img, threads, sigma=10, gain=.8)
        if t < T["hend"]:                                # the gold card's own path, drawn on top
            ga = 1.0
            for h in range(done + (1 if cur is not None else 0)):
                x0, y0, _ = ring_xy(seat_after(1, h), RR - 36)
                x1, y1, _ = ring_xy(seat_after(1, h + 1), RR - 36)
                kk = 1.0 if h < done else kh
                G.line(img, (x0, y0), (x0 + (x1 - x0) * kk, y0 + (y1 - y0) * kk), tuple(int(v * ga + 0 * (1 - ga)) for v in GOLD), 5)
        for c, x, y, sq, sc, rot, cen in cards:
            rim = (60, 46, 14) if c == 1 else None
            draw_card(img, light, c, x, y, sq, sc, rot, centre=True, rim=rim)
            if c == 1 and t >= T["ring"] + T["ringd"] - .3:
                G.circle(img, (x, y), CW * sc * .62, GOLD, 4)
        if tk > .02:
            for s in [0] + ORBIT1[:8]:
                x, y, a = ring_xy(s, RR + 46)
                Ty.put(img, str(s) if s else "top 0", x + (12 if s == 0 else 0), y, 34, 900, GOLD if s else LIGHT, "rm" if s == 0 else "mm", tk,
                       tag=f"seat{s}")
            lay = img.copy()
            G.rrect(lay, (RC[0] - 200, RC[1] + 36, RC[0] + 200, RC[1] + 84), 22, (8, 12, 28))
            img[:] = G.mix(img, lay, .8 * tk)
            Ty.put(img, "bottom card never moves", RC[0], RC[1] + 60, 32, 800, LIGHT, "mm", tk, tag="fixed")
        st["seats"] = {c: seat_after(c, done) for c in range(N - 1)} if cur is None else None
        hend = T["hend"]
        if t >= hend:
            G.circle(light, RC, RR * (1 + .25 * M.prog(t, hend, .6)), (40, 32, 14), 6)
            for c in range(N - 1):                       # a spark runs once round each card's closed loop
                ph = ((t - hend) * .9 + c / 51.0) % 1.0
                hh = int(ph * 8)
                s0, s1 = seat_after(c, hh), seat_after(c, hh + 1)
                if s0 == s1:
                    continue
                u = ph * 8 - hh
                x0, y0, _ = ring_xy(s0, RR - 36)
                x1, y1, _ = ring_xy(s1, RR - 36)
                G.circle(light, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u), 5, tuple(int(v * .8) for v in hue_col(c)))
    G.glow(img, light, sigma=26, gain=1.0)
    img[:] = (img.astype(np.float32) * vignette()[..., None]).astype(np.uint8)
    hud(img, t, T)
    frame.state = st
    frame.cap.draw(img, t)
    if t >= T["cta"] - .05:
        Ty.cta_block(img, ("Send this to", "a card player."), 1405, t, T["cta"],
                     ink=IVORY, accent=GOLD, px1=42, px2=58, gap=68)
    Ty.put(img, "@805scorelab", SX, 1572, 26, 700, (170, 176, 196), "mm", tag="handle")
    return img


def display(t, T):
    st = frame.state
    rows = getattr(hud, "state", [])
    out = []
    if "k" in st and st.get("positions"):
        k = st["k"]
        home = sum(1 for c, p in st["positions"].items() if c == p)
        out.append(("deck matches model", st["positions"] == {c: pos_after(c, k) for c in range(N)}, True))
        txt = " ".join(r[0] for r in rows)
        if "starting place" in txt:
            out.append(("home counter = cards at home", f"starting place: {home}" in txt, True))
        if "all 52 cards back" in txt:
            out.append(("all home when claimed", home == 52, True))
    if st.get("seats"):
        h = st["hops"]
        out.append(("ring seats = 2^h mod 51", all(st["seats"][c] == (c * pow(2, h, 51)) % 51 for c in st["seats"]), True))
        if "every card home" in " ".join(r[0] for r in rows):
            out.append(("home claimed after 8 hops", h == 8 and all(st["seats"][c] == c for c in st["seats"]), True))
    return out


# ---------------------------------------------------------------- sound (original synthesis, events from the model)
_REG = {}


def reg(name, fn):
    if name not in _REG:
        S.register(name, fn)
        _REG[name] = 1
    return name


def _flick(g=.32, f0=3200):
    t = np.arange(int(.035 * S.SR)) / S.SR
    rng = np.random.default_rng(f0)
    x = S._bp(rng.standard_normal(len(t)), f0 * .5, f0 * 1.6) * np.exp(-t * 160)
    return S._norm(x, g)


def _riffle(dur, g=.5, n=N):
    """a burst of n card flicks over dur seconds (the zip), slightly accelerating"""
    out = np.zeros(int((dur + .1) * S.SR), np.float32)
    rng = np.random.default_rng(int(dur * 997))
    for i in range(n):
        tt = dur * (i / n) ** .9
        f = _flick(.25 + .1 * rng.random(), int(2600 + 1400 * rng.random()))
        a = int(tt * S.SR)
        out[a:a + len(f)] += f[:len(out) - a]
    return S._norm(out, g)


def _whoosh(dur=.5, g=.3, lo=300, hi=2600):
    t = np.arange(int(dur * S.SR)) / S.SR
    rng = np.random.default_rng(int(dur * 1000) + lo)
    x = S._bp(rng.standard_normal(len(t)), lo, hi)
    return S._norm(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6, g)


def _bell(f=2093.0, g=.7):
    a = S.glass(f, 1.8)
    b = S.glass(f * 1.5, 1.2)
    n = min(len(a), len(b))
    x = a.copy()
    x[:n] += .5 * b[:n]
    return S._norm(x, g)


def events(T):
    ev = []
    reg("sh_unfurl", lambda: _riffle(.9, .42))
    reg("sh_bell", lambda: _bell(2093.0, .75))
    reg("sh_bell2", lambda: _bell(2637.0, .6))
    reg("sh_thud", lambda: (S.thud() * .55).astype(np.float32))
    reg("sh_rise", lambda: (S.riser(1.0) * .45).astype(np.float32))
    reg("sh_glass", lambda: (S.glass(1568.0, 1.8) * .8).astype(np.float32))
    ev.append(("sh_unfurl", .02))
    for i, (a, sd, wd) in enumerate(T["sh"]):
        reg(f"sh_split{i}", lambda sd=sd: _whoosh(max(.25, sd), .22))
        reg(f"sh_zip{i}", lambda wd=wd: _riffle(max(.25, wd * .9), .5 if wd > .5 else .42))
        ev.append((f"sh_split{i}", a))
        ev.append((f"sh_zip{i}", a + sd))
    ev.append(("sh_thud", T["home8"]))
    ev.append(("sh_bell", T["home8"] + .02))
    ev.append(("sh_rise", T["ring"]))
    for j, (a, d) in enumerate(T["hops"]):
        f = (523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 987.8, 1046.5)[j]
        reg(f"sh_pl{j}", lambda f=f: (S.pluck(f, .9) * .7).astype(np.float32))
        ev.append((f"sh_pl{j}", a + d))
    ev.append(("sh_glass", T["hend"]))
    ev.append(("sh_bell2", T["hend"] + .05))
    ev.append(("outro_swell", T["cta"]))
    return ev


def end_at(T, tl):
    return tl[-1]["end"] + .55


def stills(T, end):
    sh = T["sh"]
    return [0, .5, 1.2, sh[0][0] + .5, sh[0][0] + sh[0][1] + .4, sh[1][0] + .3, sh[3][0] + .2, sh[6][0] + .3,
            T["home8"] - .3, T["home8"] + .2, T["ring"] + .5, T["ring"] + 1.1, T["hops"][0][0] + .3, T["hops"][3][0] + .2,
            T["laps"] + .2, T["hend"] + .2, T["cta"] + .5, end - .05]


if __name__ == "__main__":
    test = "test" in sys.argv[1:]
    mp4, rep, tl, T = produce(ID, beats, times, frame, events,
                              dips=lambda T: [(T["home8"] - .1, T["home8"] + .9, .6), (T["cta"], T["end"], .7)],
                              lead=0.0, gap=.05, tail=.5, display=display, end_at=end_at, seed=7601,
                              tests=lambda T: [(0, 3.0), (T["sh"][0][0], T["home8"] + 1.0)], tests_only=test,
                              stills=stills, allow=("fixcount",))
    print({k: v for k, v in rep.items() if k not in ("times", "words", "sync")} if rep else ("motion test", T))
