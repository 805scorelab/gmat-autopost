"""The owner's products in carousels (owner, 31 Dec 2026): 4 product carousels and 3 university carousels a week.

    python3 build/products.py plan 2027-01-04    what the 08:00 carousel of that day must be, and which product
    python3 build/products.py check              prices and facts in products.json against the website's published files

In a post script:
    import products
    d.add(products.inside("whole-test"))     two real pages of the product
    d.add(products.what("whole-test"))       three facts
    d.add(products.offer("whole-test"))      last slide: cover, price, free sample, address
A product carousel ends with all three; a university carousel ends with offer() only.
"""
import base64
import html
import json
import pathlib
import re
import sys
import urllib.request
from datetime import date

HERE = pathlib.Path(__file__).resolve().parent
DATA = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
PRODUCTS, SITE = DATA["products"], DATA["site"]
OWN = "our own"     # the caption must say that the product is ours


def plan(day):
    """(kind, product) for an Eastern date, or None before the plan started."""
    if day < date.fromisoformat(DATA["from"]):
        return None
    return tuple(DATA["week"][("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[day.weekday()]])


def problems_with(day, kind, product, caption):
    """Why a carousel may not be queued for this day; [] when it follows the weekly plan."""
    want = plan(day)
    if want is None:
        return []
    out = []
    if (kind, product) != want:
        out.append(f"{day:%a %d %b} is a {want[0]} carousel with {want[1]}, not {kind} with {product}")
    p = PRODUCTS.get(product)
    if p:
        low = caption.lower()
        for need in (p["name"], SITE, OWN):
            if need.lower() not in low:
                out.append(f"the caption does not contain {need!r}")
        for price in re.findall(r"\$(\d+)", caption):
            if kind == "product" and int(price) != p["price"]:
                out.append(f"the caption says ${price}, {p['name']} costs ${p['price']}")
    return out


def _img(name, width, tilt=0):
    data = base64.b64encode((HERE / "products" / f"{name}.jpg").read_bytes()).decode()
    return (f'<img src="data:image/jpeg;base64,{data}" style="width:{width}px;height:{width * 1.5:.0f}px;'
            f'border-radius:18px;border:2px solid rgba(255,255,255,.35);box-shadow:0 14px 40px rgba(0,0,0,.28);transform:rotate({tilt}deg);flex:none">')


def inside(product):
    p = PRODUCTS[product]
    a, b = p["inside"]
    return (f'<div style="margin:auto 0"><span class=chip>Inside: {p["name"]}</span>'
            f'<h2 style="margin-top:26px">{p["inside_title"]}</h2>'
            f'<div style="display:flex;justify-content:space-between;margin-top:44px">{_img(a, 436)}{_img(b, 436)}</div></div>')


def what(product):
    p = PRODUCTS[product]
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:36px;padding:34px 0;border-top:4px solid var(--line)">'
        f'<div class=acc style="font:800 104px/1 Montserrat;letter-spacing:-.03em;width:260px;flex:none">{n}</div>'
        f'<div style="font:600 44px/1.25 Inter">{t}</div></div>' for n, t in p["facts"])
    return (f'<div style="margin:auto 0"><span class=chip>{p["name"]}</span>'
            f'<h2 style="margin:26px 0 44px">{p.get("what_title", p["pitch"])}</h2>{rows}</div>')


def offer(product, lead=None):
    """The closing slide. lead: a headline that ties the product to the carousel (default: the pitch)."""
    p = PRODUCTS[product]
    if len(p["cover"]) == 3:
        l, m, r = p["cover"]
        art = (f'<div style="position:relative;height:480px;width:904px">'
               f'<div style="position:absolute;left:26px;top:50px">{_img(l, 270, -5)}</div>'
               f'<div style="position:absolute;right:26px;top:50px">{_img(r, 270, 5)}</div>'
               f'<div style="position:absolute;left:302px;top:0">{_img(m, 300)}</div></div>')
        side = ""
    else:
        art = _img(p["cover"][0], 380)
        side = "column"
    price = (f'<div class=acc style="font:800 {130 if side else 104}px/1 Montserrat;letter-spacing:-.03em">${p["price"]}</div>'
             f'<div style="font:600 32px/1.35 Inter;margin-top:12px">{p.get("price_label", "one payment, " + ("PDF" if side else "3 PDFs"))}</div>')
    tax = '<div style="font:500 26px/1.35 Inter;opacity:.75;margin-top:8px">plus sales tax or VAT where due</div>'
    free = f'<span class=chip>{p["free"]}</span>'
    if side:
        mid = (f'<div style="display:flex;gap:48px;align-items:center;margin-top:40px">{art}<div>'
               f'<div style="font:800 50px/1.1 Montserrat;margin-bottom:30px">{p["name"]}</div>{price}{tax}</div></div>'
               f'<div style="margin-top:40px">{free}</div>')
    else:
        mid = (f'<div style="margin-top:30px">{art}</div><div style="display:flex;gap:40px;align-items:center;margin-top:22px">'
               f'<div style="font:800 104px/1 Montserrat" class=acc>${p["price"]}</div>'
               f'<div><div style="font:700 36px Inter">{p["name"]}, PDF</div>{tax}</div></div>'
               f'<div style="margin-top:26px">{free}</div>')
    return (f'<div style="margin:auto 0"><div style="font:700 28px Inter;opacity:.75">From 805 Score Lab</div>'
            f'<h2 style="margin-top:10px">{lead or p["pitch"]}</h2>{mid}'
            f'<div style="font:800 40px Montserrat;margin-top:26px">{SITE}</div></div>')


def _get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read().decode("utf-8")


def check():
    """Every price, fact and buy link against the files the website is published from."""
    out, cfg = [], json.loads(_get(DATA["source_config"]))["products"]
    shop = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", _get(DATA["source_shop"]))))
    for pid, p in PRODUCTS.items():
        site = cfg.get(p["price_key"], {})
        if site.get("price") != p["price"]:
            out.append(f"{pid}: products.json says ${p['price']}, the website ${site.get('price')}")
        if not site.get("checkoutUrl"):
            out.append(f"{pid}: not on sale (no buy link)")
        out += [f"{pid}: the shop page no longer says {s!r}" for s in p["on_site"] if s.lower() not in shop.lower()]
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["plan"]:
        kind, product = plan(date.fromisoformat(sys.argv[2])) or ("free choice", "none")
        print(f"{sys.argv[2]}: {kind} carousel, product {product}")
    else:
        bad = check()
        print("\n".join(bad) or "products OK: prices, facts and buy links match the website")
        sys.exit(1 if bad else 0)
