"""Decorative SVG for Sky Uposatha, after early Indian Buddhist art (2nd century BCE - 3rd century CE).

* torana - the gateway of the Great Stupa at Sanchi (1st century BCE): two square pillars carrying three
  architraves whose ends roll into spiral volutes, with small upright struts between them; a wheel stands on
  the top beam, and the dome of a stupa (anda, harmika and parasol) shows through the gate.
* vedika - the stone railing round the stupas of Bharhut, Sanchi and Amaravati: upright posts joined by three
  lens-shaped crossbars, with a lotus roundel on each crossbar, under a rounded coping (the CSS frieze tile).
* dharmachakra - the Wheel of the Teaching, the aniconic sign of the first sermon on the early stupas, with
  knobs at the ends of its spokes as on the Sanchi reliefs and a lotus at the hub.
* lotus medallion - the full-blown lotus of the Bharhut and Amaravati roundels.
* Bodhi leaf - the heart-shaped leaf of the pipal (Ficus religiosa) with its long drip tip.
* the Moon, drawn as the astronomical Moon (lit part and earthshine).
The early schools showed the Buddha by signs (wheel, tree, footprints, empty seat, stupa) rather than in
human form; these ornaments keep to such signs. All are drawn from simple geometry (no copied images).
"""
from __future__ import annotations

import base64
import math

GOLD = "#e9c46a"          # saffron gold
GOLD_DEEP = "#a97a2c"     # gold in shade
SANDSTONE = "#d9b48a"     # Sanchi buff sandstone (lit face)
SANDSTONE_DEEP = "#9c7752"
SAFFRON = "#e08a2e"
LOTUS = "#e9a3b4"         # lotus pink
LOTUS_DEEP = "#b35d76"
BODHI = "#6fae7a"         # pipal-leaf green
NACRE = "#f3ecda"         # the lit Moon
IVORY = "#f7eedc"
NIGHT = "#0f1230"         # indigo night
CARD = "#1a1f45"
EARTHSHINE = "#2a2f5e"


def _svg(w, h, body, vw=None, vh=None, extra="") -> str:
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {vw or w} {vh or h}'"
            f"{extra}>{body}</svg>")


def data_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


# --------------------------------------------------------------------------------------------- wheel
def wheel(cx, cy, r, spokes=24, color=GOLD, line=NIGHT, hub=SAFFRON, knobs=True, w=None) -> str:
    """The Dharmachakra centred at (cx, cy) with outer radius r."""
    w = w or max(r * 0.075, 0.8)
    out = [f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r * 0.93:.2f}' fill='none' stroke='{line}' stroke-width='{w * 2.6:.2f}'/>",
           f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r * 0.93:.2f}' fill='none' stroke='{color}' stroke-width='{w * 1.6:.2f}'/>"]
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        x0, y0 = cx + r * 0.22 * math.cos(a), cy + r * 0.22 * math.sin(a)
        x1, y1 = cx + r * 0.86 * math.cos(a), cy + r * 0.86 * math.sin(a)
        out.append(f"<line x1='{x0:.2f}' y1='{y0:.2f}' x2='{x1:.2f}' y2='{y1:.2f}' stroke='{color}' "
                   f"stroke-width='{w * 0.75:.2f}' stroke-linecap='round'/>")
        if knobs:
            kx, ky = cx + r * 1.0 * math.cos(a), cy + r * 1.0 * math.sin(a)
            out.append(f"<circle cx='{kx:.2f}' cy='{ky:.2f}' r='{w * 0.85:.2f}' fill='{color}' stroke='{line}' "
                       f"stroke-width='{w * 0.3:.2f}'/>")
    out.append(f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r * 0.24:.2f}' fill='{line}'/>")
    out.append(lotus(cx, cy, r * 0.21, 8, color, hub, line))
    return "".join(out)


def dharmachakra_svg(size=28, color=GOLD, hub=SAFFRON, line=NIGHT, spokes=24) -> str:
    return _svg(size, size, wheel(50, 50, 44, spokes, color, line, hub), 100, 100, extra=" role='presentation'")


# --------------------------------------------------------------------------------------------- lotus
def _petal(cx, cy, r_in, r_out, a, half_w, fill, line, lw) -> str:
    """One pointed petal from radius r_in to r_out along angle a (radians)."""
    tip = (cx + r_out * math.cos(a), cy + r_out * math.sin(a))
    base = (cx + r_in * math.cos(a), cy + r_in * math.sin(a))
    nx, ny = -math.sin(a), math.cos(a)
    mid_r = r_in + (r_out - r_in) * 0.45
    m = (cx + mid_r * math.cos(a), cy + mid_r * math.sin(a))
    left = (m[0] + nx * half_w, m[1] + ny * half_w)
    right = (m[0] - nx * half_w, m[1] - ny * half_w)
    return (f"<path d='M{base[0]:.2f},{base[1]:.2f} Q{left[0]:.2f},{left[1]:.2f} {tip[0]:.2f},{tip[1]:.2f} "
            f"Q{right[0]:.2f},{right[1]:.2f} {base[0]:.2f},{base[1]:.2f} Z' fill='{fill}' stroke='{line}' "
            f"stroke-width='{lw:.2f}' stroke-linejoin='round'/>")


def lotus(cx, cy, r, petals=8, outer=LOTUS, inner=GOLD, line=NIGHT) -> str:
    """A full-blown lotus seen from above: two rings of pointed petals and a seed-pod with dots."""
    lw = max(r * 0.05, 0.4)
    out = []
    for i in range(petals):
        a = 2 * math.pi * (i + 0.5) / petals
        out.append(_petal(cx, cy, r * 0.25, r, a, r * 0.32, outer, line, lw))
    for i in range(petals):
        a = 2 * math.pi * i / petals
        out.append(_petal(cx, cy, r * 0.2, r * 0.78, a, r * 0.26, inner, line, lw))
    out.append(f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r * 0.3:.2f}' fill='{GOLD_DEEP}' stroke='{line}' stroke-width='{lw:.2f}'/>")
    for i in range(6):
        a = 2 * math.pi * i / 6
        out.append(f"<circle cx='{cx + r * 0.16 * math.cos(a):.2f}' cy='{cy + r * 0.16 * math.sin(a):.2f}' "
                   f"r='{r * 0.045:.2f}' fill='{IVORY}'/>")
    return "".join(out)


def lotus_svg(size=28) -> str:
    return _svg(size, size, lotus(50, 50, 46, 8), 100, 100, extra=" role='presentation'")


# --------------------------------------------------------------------------------------------- Bodhi leaf
def bodhi_leaf(cx, cy, s, fill=BODHI, line=NIGHT, vein=IVORY) -> str:
    """The pipal leaf, stem up, drip tip down; s = height of the leaf body."""
    top, bot = cy - s * 0.42, cy + s * 0.58
    w = s * 0.46
    d = (f"M{cx:.2f},{top + s * 0.08:.2f} C{cx - w * 0.55:.2f},{top - s * 0.06:.2f} {cx - w * 1.15:.2f},{top + s * 0.18:.2f} "
         f"{cx - w * 0.9:.2f},{cy + s * 0.12:.2f} C{cx - w * 0.7:.2f},{cy + s * 0.32:.2f} {cx - w * 0.18:.2f},{bot - s * 0.2:.2f} "
         f"{cx:.2f},{bot:.2f} C{cx + w * 0.18:.2f},{bot - s * 0.2:.2f} {cx + w * 0.7:.2f},{cy + s * 0.32:.2f} "
         f"{cx + w * 0.9:.2f},{cy + s * 0.12:.2f} C{cx + w * 1.15:.2f},{top + s * 0.18:.2f} {cx + w * 0.55:.2f},{top - s * 0.06:.2f} "
         f"{cx:.2f},{top + s * 0.08:.2f} Z")
    lw = max(s * 0.03, 0.5)
    out = [f"<path d='{d}' fill='{fill}' stroke='{line}' stroke-width='{lw:.2f}'/>",
           f"<line x1='{cx:.2f}' y1='{top - s * 0.1:.2f}' x2='{cx:.2f}' y2='{bot - s * 0.1:.2f}' stroke='{vein}' stroke-width='{lw:.2f}'/>"]
    for k in range(1, 5):
        y = top + s * 0.12 * k + s * 0.02
        for sg in (-1, 1):
            out.append(f"<path d='M{cx:.2f},{y:.2f} Q{cx + sg * w * 0.35:.2f},{y - s * 0.02:.2f} {cx + sg * w * 0.62:.2f},{y + s * 0.07:.2f}' "
                       f"fill='none' stroke='{vein}' stroke-width='{lw * 0.7:.2f}' stroke-opacity='.75'/>")
    return "".join(out)


def bodhi_leaf_svg(size=28) -> str:
    return _svg(size, size, bodhi_leaf(50, 50, 82), 100, 100, extra=" role='presentation'")


# --------------------------------------------------------------------------------------------- stupa and torana
def stupa(cx, base_y, r, face=SANDSTONE, line=NIGHT, accent=GOLD) -> str:
    """A Sanchi-type stupa: drum, hemispherical dome (anda), square harmika and a three-tier parasol."""
    lw = max(r * 0.05, 0.5)
    out = [f"<rect x='{cx - r * 1.15:.2f}' y='{base_y - r * 0.22:.2f}' width='{r * 2.3:.2f}' height='{r * 0.22:.2f}' "
           f"fill='{SANDSTONE_DEEP}' stroke='{line}' stroke-width='{lw:.2f}'/>",
           f"<path d='M{cx - r:.2f},{base_y - r * 0.22:.2f} A{r:.2f},{r * 0.92:.2f} 0 0 1 {cx + r:.2f},{base_y - r * 0.22:.2f} Z' "
           f"fill='{face}' stroke='{line}' stroke-width='{lw:.2f}'/>"]
    top = base_y - r * 0.22 - r * 0.92
    out.append(f"<rect x='{cx - r * 0.22:.2f}' y='{top - r * 0.22:.2f}' width='{r * 0.44:.2f}' height='{r * 0.22:.2f}' "
               f"fill='{accent}' stroke='{line}' stroke-width='{lw:.2f}'/>")
    out.append(f"<line x1='{cx:.2f}' y1='{top - r * 0.22:.2f}' x2='{cx:.2f}' y2='{top - r * 0.75:.2f}' stroke='{accent}' stroke-width='{lw * 1.4:.2f}'/>")
    for k, wd in enumerate((0.42, 0.32, 0.22)):
        y = top - r * (0.36 + 0.15 * k)
        out.append(f"<path d='M{cx - r * wd:.2f},{y:.2f} Q{cx:.2f},{y - r * 0.1:.2f} {cx + r * wd:.2f},{y:.2f}' "
                   f"fill='none' stroke='{accent}' stroke-width='{lw * 1.3:.2f}' stroke-linecap='round'/>")
    # band of the railing round the dome's base
    for k in range(-4, 5):
        x = cx + k * r * 0.24
        out.append(f"<line x1='{x:.2f}' y1='{base_y - r * 0.22:.2f}' x2='{x:.2f}' y2='{base_y:.2f}' stroke='{line}' stroke-width='{lw * 0.6:.2f}'/>")
    return "".join(out)


def _volute(x, y, r, sign, color, line, lw) -> str:
    """A spiral end of an architrave (sign -1 = left end, +1 = right end)."""
    pts = []
    for i in range(40):
        t = i / 39 * 2.2 * math.pi
        rr = r * (1 - i / 46)
        pts.append((x + sign * rr * math.cos(t + math.pi / 2), y - rr * math.sin(t + math.pi / 2)))
    d = "M" + " L".join(f"{px:.2f},{py:.2f}" for px, py in pts)
    return (f"<circle cx='{x:.2f}' cy='{y:.2f}' r='{r:.2f}' fill='{color}' stroke='{line}' stroke-width='{lw:.2f}'/>"
            f"<path d='{d}' fill='none' stroke='{line}' stroke-width='{lw * 0.8:.2f}'/>")


def torana(x0, y0, s=1.0, face=SANDSTONE, line=NIGHT, accent=GOLD) -> str:
    """The Sanchi gateway in a 66 x 80 box at (x0, y0), scaled by s, with a stupa seen through it."""
    lw = 0.9 * s

    def X(v):
        return x0 + v * s

    def Y(v):
        return y0 + v * s
    out = [stupa(X(33), Y(80), 12.5 * s, face, line, accent)]
    for px in (12, 50):          # pillars
        out.append(f"<rect x='{X(px):.2f}' y='{Y(30):.2f}' width='{4 * s:.2f}' height='{50 * s:.2f}' fill='{face}' "
                   f"stroke='{line}' stroke-width='{lw:.2f}'/>")
        out.append(f"<rect x='{X(px - 1):.2f}' y='{Y(27.5):.2f}' width='{6 * s:.2f}' height='{3 * s:.2f}' fill='{accent}' "
                   f"stroke='{line}' stroke-width='{lw * 0.8:.2f}'/>")
    for k, yy in enumerate((11, 19, 27)):  # architraves, slightly bowed, with volutes
        sag = 1.6
        d = (f"M{X(5):.2f},{Y(yy):.2f} Q{X(33):.2f},{Y(yy + sag):.2f} {X(61):.2f},{Y(yy):.2f} "
             f"L{X(61):.2f},{Y(yy - 3.4):.2f} Q{X(33):.2f},{Y(yy - 3.4 + sag):.2f} {X(5):.2f},{Y(yy - 3.4):.2f} Z")
        out.append(f"<path d='{d}' fill='{face}' stroke='{line}' stroke-width='{lw:.2f}'/>")
        out.append(_volute(X(4.2), Y(yy - 1.7), 2.6 * s, -1, face, line, lw * 0.8))
        out.append(_volute(X(61.8), Y(yy - 1.7), 2.6 * s, 1, face, line, lw * 0.8))
        if k < 2:   # small struts between the beams
            for sx in (20, 26, 33, 40, 46):
                out.append(f"<rect x='{X(sx - 0.8):.2f}' y='{Y(yy + 1):.2f}' width='{1.6 * s:.2f}' height='{3.8 * s:.2f}' "
                           f"fill='{accent}' stroke='{line}' stroke-width='{lw * 0.5:.2f}'/>")
    # the wheel on the top beam, between two small triratna-like finials
    out.append(wheel(X(33), Y(3.2), 5.2 * s, 16, accent, line, SAFFRON, knobs=False, w=0.55 * s))
    for fx in (15, 51):
        out.append(f"<circle cx='{X(fx):.2f}' cy='{Y(5.4):.2f}' r='{1.6 * s:.2f}' fill='{accent}' stroke='{line}' stroke-width='{lw * 0.6:.2f}'/>")
    return "".join(out)


def torana_svg(w=56, h=68) -> str:
    return _svg(w, h, torana(0, 0, 1.0), 66, 80, extra=" role='presentation'")


# --------------------------------------------------------------------------------------------- vedika frieze
def vedika_tile_svg(h=34) -> str:
    """One repeat of the stupa railing: a post, three crossbars with lotus roundels, a rounded coping."""
    W, H = 48, 34
    out = [f"<rect x='0' y='0' width='{W}' height='7' rx='3.5' fill='{SANDSTONE}' stroke='{NIGHT}' stroke-width='.8'/>",
           f"<line x1='0' y1='3.5' x2='{W}' y2='3.5' stroke='{SANDSTONE_DEEP}' stroke-width='.8'/>"]
    for y in (12.0, 20.5, 29.0):
        out.append(f"<path d='M8,{y} Q28,{y - 7.2} {W},{y} Q28,{y + 7.2} 8,{y} Z' fill='{SANDSTONE}' stroke='{NIGHT}' stroke-width='.7'/>")
        out.append(lotus(28, y, 3.4, 8, LOTUS, GOLD, NIGHT))
    out.append(f"<rect x='1.5' y='7' width='7' height='{H - 7}' fill='{SANDSTONE}' stroke='{NIGHT}' stroke-width='.8'/>")
    out.append(f"<circle cx='5' cy='19.5' r='2.6' fill='{GOLD}' stroke='{NIGHT}' stroke-width='.6'/>")
    return _svg(round(W * h / H), h, "".join(out), W, H, extra=" preserveAspectRatio='none'")


# --------------------------------------------------------------------------------------------- the Moon
def moon_body(cx, cy, r, illum, waxing=True, tilt=0.0, lit=NACRE, dark=EARTHSHINE, rim=None, dark_opacity=1.0) -> str:
    """The Moon's disc: the dark part (earthshine) and the lit part. illum 0..1 is the lit fraction;
    waxing=True puts the lit limb on the right (northern-hemisphere view)."""
    k = min(max(float(illum), 0.0), 1.0)
    out = [f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r:.2f}' fill='{dark}' fill-opacity='{dark_opacity:g}'/>"]
    if k > 0.003:
        rx = r * abs(1 - 2 * k)
        sweep = 0 if k < 0.5 else 1
        d = (f"M{cx:.2f},{cy - r:.2f} A{r:.2f},{r:.2f} 0 0 1 {cx:.2f},{cy + r:.2f} "
             f"A{rx:.2f},{r:.2f} 0 0 {sweep} {cx:.2f},{cy - r:.2f} Z")
        tf = f"rotate({tilt:.2f} {cx:.2f} {cy:.2f})"
        if not waxing:
            tf += f" translate({2 * cx:.2f} 0) scale(-1 1)"
        out.append(f"<path d='{d}' fill='{lit}' transform='{tf}'/>")
    if rim:
        out.append(f"<circle cx='{cx:.2f}' cy='{cy:.2f}' r='{r:.2f}' fill='none' stroke='{rim}' stroke-width='{max(r * 0.04, 0.6):.2f}'/>")
    return "".join(out)


def moon_phase_svg(illum: float, waxing: bool = True, size: int = 40, tilt: float = 0.0,
                   lit: str = NACRE, dark: str = EARTHSHINE, rim: str | None = "#6a6fa0") -> str:
    pct = round(100 * min(max(illum, 0.0), 1.0))
    return _svg(size, size, moon_body(50, 50, 46, illum, waxing, tilt, lit, dark, rim), 100, 100,
                extra=f" role='img' aria-label='Moon {pct}% lit, {'waxing' if waxing else 'waning'}'")


# --------------------------------------------------------------------------------------------- app icon
def icon_svg(size: int = 512, maskable: bool = False, rounded: bool = False) -> str:
    """The app icon: the Wheel of the Teaching in gold against the full Moon of the uposatha, in an indigo
    night, on a lotus. maskable=True keeps all art inside the central circle of radius 40%."""
    S = 512
    rx = " rx='96'" if rounded else ""
    bg = f"<rect width='{S}' height='{S}'{rx} fill='{NIGHT}'/>"
    defs = ("<defs><radialGradient id='halo' cx='0.5' cy='0.5' r='0.5'>"
            f"<stop offset='0.62' stop-color='{NACRE}' stop-opacity='0.55'/>"
            f"<stop offset='1' stop-color='{NACRE}' stop-opacity='0'/></radialGradient></defs>")
    art = [f"<circle cx='256' cy='236' r='232' fill='url(#halo)'/>" if not maskable else "",
           f"<circle cx='256' cy='236' r='168' fill='{NACRE}'/>",
           wheel(256, 236, 150, 24, GOLD_DEEP, NIGHT, SAFFRON, knobs=True, w=12),
           lotus(256, 452, 52, 10, LOTUS, GOLD, NIGHT) if not maskable else ""]
    body = "".join(art)
    if maskable:
        sc = 0.72
        body = f"<g transform='translate({256 * (1 - sc):.2f} {256 * (1 - sc) + 14:.2f}) scale({sc})'>{body}</g>"
    return _svg(size, size, defs + bg + body, S, S)


def icon_small_svg(size: int = 32) -> str:
    """A simpler icon for 16-48 px: the full Moon with an eight-spoked wheel."""
    S = 512
    body = (f"<rect width='{S}' height='{S}' fill='{NIGHT}'/><circle cx='256' cy='256' r='230' fill='{NACRE}'/>"
            + wheel(256, 256, 206, 8, GOLD_DEEP, NIGHT, SAFFRON, knobs=False, w=26))
    return _svg(size, size, body, S, S)
