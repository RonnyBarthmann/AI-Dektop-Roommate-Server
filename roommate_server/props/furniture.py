"""Furniture: chair, bench, sofa, bed, table, ... (drawn facing LEFT; the server mirrors when needed)."""
from __future__ import annotations

from typing import List

from .base import register


@register("chair", tags={"seat"}, gap_px=20)
def chair(variant: str) -> List[str]:
    return [
        "rect -22 0 7 56 fill=#7a4a22",
        "rect 15 0 7 56 fill=#7a4a22",
        "rect 15 56 9 75 r=3 fill=#8a5a2b stroke=#4a2c14 sw=2",
        "rect -30 50 56 10 r=4 fill=#a56b34 stroke=#4a2c14 sw=2",
        "anchor seat -2 60",
        "facing left",
    ]


O = "stroke=#3a2a1a sw=2"


@register("bench", tags={"seat"}, gap_px=20)
def bench(variant: str) -> List[str]:
    return [
        f"rect -58 0 9 44 r=2 fill=#8a5a2b {O}",
        f"rect 49 0 9 44 r=2 fill=#8a5a2b {O}",
        f"rect -48 14 96 6 fill=#7a4a22 {O}",
        f"rect -65 40 130 10 r=4 lin=#c58a4a,#a56b34,90 {O}",
        "line -58 46 56 46 stroke=#e0b070 sw=1.5 alpha=0.7",
        "anchor seat 0 50",
        "facing left",
    ]


@register("sofa", tags={"seat"}, gap_px=25)
def sofa(variant: str) -> List[str]:
    return [
        f"rect -86 0 8 16 fill=#5a3a1c {O}",
        f"rect 78 0 8 16 fill=#5a3a1c {O}",
        # backrest (right side)
        f"rect 40 20 54 110 r=16 fill=#c8705a {O}",
        f"rect 49 80 6 40 r=3 fill=#d98a74 stroke=none",
        # base
        f"rect -92 14 184 38 r=10 fill=#d4806a {O}",
        # seat cushions
        f"rect -66 40 60 20 r=9 lin=#e8a08a,#d4806a,90 {O}",
        f"rect -4 40 56 20 r=9 lin=#e8a08a,#d4806a,90 {O}",
        # left armrest
        f"rect -95 14 30 56 r=13 fill=#c8705a {O}",
        f"line -88 60 -72 60 stroke=#e8a08a sw=3",
        # throw pillow
        f"rect 22 58 24 26 r=8 rot=-12 fill=#f2d27a pattern=dots,#e8b84a,6 stroke=#8a6a1a sw=2",
        "anchor seat -20 60",
        "facing left",
    ]


@register("bed", tags={"bed"}, gap_px=30)
def bed(variant: str) -> List[str]:
    return [
        # frame + feet
        f"rect -133 0 8 12 fill=#5a3a1c {O}",
        f"rect 125 0 8 12 fill=#5a3a1c {O}",
        f"rect -135 8 270 16 r=4 lin=#a56b34,#7a4a22,90 {O}",
        # footboard (right) and headboard (left)
        f"rect 123 0 12 60 r=4 fill=#8a5a2b {O}",
        f"rect -139 0 14 96 r=6 fill=#8a5a2b {O}",
        f"rect -136 70 8 20 r=3 fill=#a56b34 stroke=none",
        # mattress
        f"rect -127 20 252 16 r=7 fill=#f4f0e6 {O}",
        f"line -115 24 115 24 stroke=#d8d0c0 sw=1.5",
        # sheet fold
        f"rect -30 22 155 12 r=5 fill=#9ec3e6 pattern=stripes,#b8d6f0,8 stroke=#4a6a8f sw=1.5",
        # pillow
        f"rect -123 32 56 16 r=8 lin=#ffffff,#e6e0f0,90 {O}",
        f"line -113 42 -79 42 stroke=#cfc8de sw=1.5",
        "anchor lie -3 36",
        "facing left",
    ]


@register("blanket", tags={"cover"}, gap_px=10)
def blanket(variant: str) -> List[str]:
    return [
        "layer front",
        f"rect -105 0 210 40 r=16 fill=#e8886a pattern=plaid,#f4c8a0,14 stroke=#8f4a34 sw=2",
        f"rect -105 26 210 12 r=6 fill=#fff0dc pattern=dots,#e8886a,5 stroke=#8f4a34 sw=2",
        f"rect -96 6 190 4 r=2 fill=#8f4a34 alpha=0.35 stroke=none",
        f"curve -100 8 -90 -4 -78 8 stroke=#8f4a34 sw=1.5 fill=none",
        f"line 95 6 100 0 stroke=#8f4a34 sw=1.5",
        "anchor hold 0 30",
    ]


@register("table", tags={"decor"}, gap_px=25)
def table(variant: str) -> List[str]:
    return [
        f"rect -62 0 9 94 fill=#7a4a22 {O}",
        f"rect 53 0 9 94 fill=#7a4a22 {O}",
        f"rect -53 56 106 8 fill=#8a5a2b {O}",
        f"rect -72 90 144 12 r=4 lin=#c58a4a,#a56b34,90 {O}",
        "line -64 98 62 98 stroke=#e0b070 sw=1.5 alpha=0.7",
        # cloth runner
        f"rect -24 101 48 4 fill=#f4f0e6 pattern=check,#e8886a,6 stroke=#8f4a34 sw=1",
        # fruit bowl
        f"poly -18 106 18 106 12 96 -12 96 fill=#6aa3b8 {O}",
        f"circle -8 114 7 fill=#d9534f {O}",
        f"circle 7 113 7 fill=#f0b030 {O}",
        f"circle 0 120 7 fill=#7ab648 {O}",
        f"line 0 126 2 130 stroke=#3a2a1a sw=1.5",
        "anchor top 0 102",
    ]


@register("rug", tags={"decor"}, placement="flat", gap_px=5)
def rug(variant: str) -> List[str]:
    return [
        f"ellipse 0 8 130 12 fill=#c8705a {O}",
        f"ellipse 0 8 112 9 fill=#f4e6c8 pattern=stripes,#e8c890,8 stroke=#8f4a34 sw=1.5",
        f"ellipse 0 8 88 6.5 fill=#7aa8a0 stroke=#3a6a64 sw=1.5",
        f"ellipse 0 8 60 4.5 fill=#f2d27a stroke=#a8801a sw=1.5",
        f"ellipse 0 8 30 2.5 fill=#c8705a stroke=none",
        "line -132 8 -142 8 stroke=#8f4a34 sw=1.5",
        "line 132 8 142 8 stroke=#8f4a34 sw=1.5",
        "line -128 3 -136 -1 stroke=#8f4a34 sw=1.5",
        "line 128 3 136 -1 stroke=#8f4a34 sw=1.5",
    ]


_BOOK_COLORS = ["#d9534f", "#4a90b8", "#f0b030", "#7ab648", "#9a6ac0", "#e8886a", "#3a7a6a"]


@register("bookshelf", tags={"decor"}, gap_px=25)
def bookshelf(variant: str) -> List[str]:
    out = [f"rect -65 0 130 200 r=4 fill=#a56b34 {O}"]
    # shelf interior
    out.append("rect -58 6 116 56 fill=#5a3a1c stroke=none")
    out.append("rect -58 70 116 56 fill=#5a3a1c stroke=none")
    out.append("rect -58 134 116 56 fill=#5a3a1c stroke=none")
    rows = [
        (6, [(10, 44, 0), (8, 50, 1), (12, 40, 2), (None, 0, 0), (9, 48, 3), (11, 36, 4)]),
        (70, [(9, 46, 5), (12, 52, 6), (8, 40, 0), (10, 48, 1), (None, 0, 0), (None, 0, 0)]),
        (134, [(11, 50, 2), (9, 44, 3), (12, 52, 4), (8, 38, 5), (10, 48, 6), (9, 42, 0)]),
    ]
    for y, books in rows:
        x = -54
        for w, h, c in books:
            if w is None:
                x += 14
                continue
            out.append(f"rect {x} {y} {w} {h} fill={_BOOK_COLORS[c]} stroke=#3a2a1a sw=1.5")
            x += w
    # shelf planks
    for y in (62, 126):
        out.append(f"rect -65 {y} 130 8 fill=#8a5a2b {O}")
    out.append(f"rect -65 190 130 12 r=3 fill=#8a5a2b {O}")
    # tilted book + clock/plant on top
    out.append("rect 20 134 8 40 rot=-15 fill=#f0b030 stroke=#3a2a1a sw=1.5")
    out.append(f"poly -48 202 -22 202 -26 214 -44 214 fill=#c8705a {O}")
    out.append(f"ellipse -35 222 9 8 fill=#5aa05a {O}")
    out.append(f"ellipse -42 220 5 9 rot=30 fill=#4a8a4a {O}")
    out.append(f"ellipse -28 220 5 9 rot=-30 fill=#4a8a4a {O}")
    out.append(f"circle 28 214 12 fill=#fffaf0 {O}")
    out.append("line 28 214 28 221 stroke=#3a2a1a sw=1.5")
    out.append("line 28 214 33 212 stroke=#3a2a1a sw=1.5")
    return out


@register("lamp", tags={"light", "decor"}, variants=("on", "off"), gap_px=25)
def lamp(variant: str) -> List[str]:
    on = variant != "off"
    out = []
    if on:
        out += ["ellipse 0 150 70 80 fill=#ffe9a0 alpha=0.12 stroke=none",
                "ellipse 0 150 48 56 fill=#ffe9a0 alpha=0.18 stroke=none",
                "ellipse 0 8 50 8 fill=#ffe9a0 alpha=0.25 stroke=none"]
    out += [
        f"ellipse 0 5 24 6 fill=#5a3a1c {O}",
        f"rect -3 8 6 150 fill=#7a4a22 {O}",
        f"circle 0 70 5 fill=#a56b34 {O}",
        f"poly -34 158 34 158 20 206 -20 206 "
        + ("lin=#ffe9a0,#f0b040,90 " if on else "fill=#d8b890 ") + O,
        "line -20 206 -25 158 stroke=#fff5cc sw=3 alpha=0.6" if on else "line -20 206 -25 158 stroke=#f0dcc0 sw=3 alpha=0.6",
        f"ellipse 0 207 20 3 fill=#fff5cc {O}" if on else f"ellipse 0 207 20 3 fill=#b89a70 {O}",
        "circle 0 210 2 fill=#a56b34 stroke=none",
    ]
    return out


_SKY = {
    "": ("#8ec8f0", "#d4ecfa"), "day": ("#8ec8f0", "#d4ecfa"),
    "night": ("#14204a", "#2a3a78"), "rain": ("#7a8694", "#a8b2bc"),
    "snow": ("#b8c4d0", "#e4eaf0"), "sunset": ("#f0708a", "#f8b060"),
}


@register("window", tags={"wall", "decor", "light"}, placement="wall",
          variants=("day", "night", "rain", "snow", "sunset"), gap_px=20)
def window(variant: str) -> List[str]:
    v = variant or "day"
    top, bot = _SKY.get(v, _SKY["day"])
    out = [
        f"rect -72 120 144 146 r=4 fill=#8a5a2b {O}",
        f"rect -62 130 124 126 lin={top},{bot},90 stroke=#3a2a1a sw=1.5",
    ]
    if v == "day":
        out += ["circle 34 226 14 fill=#ffd84a stroke=#e0a820 sw=2",
                "ellipse -30 196 16 7 fill=#ffffff stroke=none", "ellipse -18 201 12 7 fill=#ffffff stroke=none",
                "ellipse -42 200 10 5 fill=#ffffff stroke=none",
                "ellipse 28 180 12 5 fill=#ffffff stroke=none", "ellipse 38 183 9 5 fill=#ffffff stroke=none"]
    elif v == "night":
        out += ["circle 30 226 15 fill=#f8f0c0 stroke=none", "circle 38 230 13 fill=#1c2a62 stroke=none"]
        for x, y in [(-40, 236), (-20, 214), (-45, 190), (0, 240), (10, 200), (45, 190), (-10, 170), (-30, 150), (40, 150)]:
            out.append(f"circle {x} {y} 1.8 fill=#fff8d0 stroke=none")
    elif v == "rain":
        out += ["ellipse -25 238 26 10 fill=#8a929e stroke=none", "ellipse 20 240 28 10 fill=#8a929e stroke=none"]
        for i, (x, y) in enumerate([(-45, 222), (-30, 200), (-12, 220), (4, 196), (20, 218), (38, 198), (50, 220),
                                     (-40, 168), (-20, 160), (0, 172), (22, 158), (42, 170), (-5, 140), (30, 140)]):
            out.append(f"line {x} {y} {x - 3} {y - 12} stroke=#5a8ac0 sw=2")
    elif v == "snow":
        out += ["ellipse 0 134 60 8 fill=#ffffff stroke=none"]
        for x, y in [(-45, 236), (-25, 214), (-48, 190), (-5, 238), (10, 204), (35, 230), (50, 192), (-18, 172),
                     (25, 168), (-40, 150), (0, 150), (45, 150), (-8, 192), (20, 246)]:
            out.append(f"circle {x} {y} 3 fill=#ffffff stroke=none")
    elif v == "sunset":
        out += ["circle -10 150 22 fill=#ffe070 stroke=none", "rect -62 130 124 18 fill=#7a3a5a alpha=0.8 stroke=none",
                "ellipse 30 214 22 5 fill=#f8a0a0 stroke=none", "ellipse -30 190 20 4 fill=#f8c0a0 stroke=none"]
    out += [
        f"rect -3 130 6 126 fill=#8a5a2b {O}",
        f"rect -62 190 124 6 fill=#8a5a2b {O}",
        f"rect -80 114 160 10 r=3 fill=#a56b34 {O}",
        # curtains
        f"poly -76 270 -34 270 -42 200 -50 150 -62 118 -76 118 fill=#e8886a {O}",
        f"poly 76 270 34 270 42 200 50 150 62 118 76 118 fill=#e8886a {O}",
        "line -58 268 -56 160 stroke=#c8604a sw=1.5", "line -46 268 -50 170 stroke=#c8604a sw=1.5",
        "line 58 268 56 160 stroke=#c8604a sw=1.5", "line 46 268 50 170 stroke=#c8604a sw=1.5",
        f"rect -82 266 164 7 r=3 fill=#5a3a1c {O}",
    ]
    return out


@register("poster", tags={"wall", "decor"}, placement="wall", gap_px=15)
def poster(variant: str) -> List[str]:
    return [
        f"rect -36 160 72 104 r=3 fill=#fffaf0 {O}",
        "rect -30 166 60 92 lin=#a8d8f0,#fdeccc,90 stroke=#3a2a1a sw=1.5",
        "circle 12 232 10 fill=#ffd84a stroke=#e0a820 sw=1.5",
        f"poly -30 166 -10 214 4 190 14 204 30 166 fill=#5a8a7a {O}",
        f"poly -20 166 -2 196 16 166 fill=#7ab6a0 {O}",
        "poly -10 214 -5 206 -10 204 -14 207 fill=#ffffff stroke=none",
        "ellipse -16 240 9 4 fill=#ffffff stroke=none",
        "line -4 192 6 176 stroke=#3a2a1a sw=1",
        f"circle 0 262 2.5 fill=#d9534f {O}",
    ]


@register("clock", tags={"wall", "decor"}, placement="wall", gap_px=10)
def clock(variant: str) -> List[str]:
    out = [
        f"circle 0 240 31 fill=#a56b34 {O}",
        f"circle 0 240 25 lin=#ffffff,#f0e8d8,90 {O}",
    ]
    for k in range(12):
        import math
        a = math.radians(k * 30)
        r1, r2 = (21, 25 - 1) if k % 3 else (19, 24)
        out.append(f"line {r1 * math.sin(a):.1f} {240 + r1 * math.cos(a):.1f} "
                   f"{r2 * math.sin(a):.1f} {240 + r2 * math.cos(a):.1f} stroke=#3a2a1a sw={2 if k % 3 == 0 else 1}")
    # 10:10 -> hour hand toward 10 (-60deg from 12), minute toward 2 (+60deg)
    out += [
        "line 0 240 -10 255 stroke=#3a2a1a sw=3",
        "line 0 240 17 250 stroke=#3a2a1a sw=2",
        "circle 0 240 2.5 fill=#d9534f stroke=none",
    ]
    return out
