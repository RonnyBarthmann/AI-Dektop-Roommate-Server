"""Nature, plants, animals and large decor (drawn facing LEFT where directional)."""
from __future__ import annotations

from typing import List

from .base import register  # noqa: F401

OUT = "stroke=#3a2a1a sw=2"


def _petals(cx: float, cy: float, n: int, dist: float, r: float, color: str) -> List[str]:
    import math
    out = []
    for i in range(n):
        a = math.radians(90 + i * 360.0 / n)
        out.append(f"circle {cx + dist * math.cos(a):.1f} {cy + dist * math.sin(a):.1f} {r} fill={color} {OUT}")
    return out


def _flower_head(cx: float, cy: float, color: str, r: float = 7, center: str = "#ffd23f") -> List[str]:
    return _petals(cx, cy, 5, r * 0.9, r * 0.62, color) + [f"circle {cx} {cy} {r * 0.5:.1f} fill={center} {OUT}"]


FLOWER_COLORS = {"": "#ff8fb8", "pink": "#ff8fb8", "red": "#ee4b4b", "yellow": "#ffd93b", "blue": "#6aa0ff"}


# ---------------------------------------------------------------- plant
@register("plant", tags={"decor", "nature"}, gap_px=25)
def plant(variant: str) -> List[str]:
    L = []
    # leaves behind the pot rim
    leaves = [(-26, 78, 12, 32, 35), (26, 78, 12, 32, -35), (-12, 100, 11, 34, 15),
              (14, 102, 11, 34, -15), (0, 112, 10, 30, 0), (-34, 62, 9, 24, 60), (34, 62, 9, 24, -60)]
    for x, y, rx, ry, rot in leaves:
        L.append(f"ellipse {x} {y} {rx} {ry} rot={rot} fill=#5fae4a lin=#7bd05c,#3f8a3a {OUT}")
        L.append(f"line {x} {y - ry * 0.6:.0f} {x} {y + ry * 0.6:.0f} stroke=#2f6a2e sw=1 rot={rot}")
    L += [
        "poly -28 40 28 40 22 0 -22 0 fill=#c9683a lin=#e08a55,#b4552b,0 " + OUT,
        "rrect -32 36 64 12 r=4 fill=#d97a45 " + OUT,
        "rect -26 38 52 3 fill=#6b4a2a",
        "line -16 8 -12 30 stroke=#e8a77a sw=2",
    ]
    return L


# ---------------------------------------------------------------- flowerbed
@register("flowerbed", tags={"decor", "nature"}, variants=("", "bloom"), gap_px=20)
def flowerbed(variant: str) -> List[str]:
    L = []
    xs = [-52, -36, -18, 0, 18, 36, 52] if variant == "bloom" else [-48, -26, 0, 26, 48]
    cols = ["#ff8fb8", "#ffd93b", "#ee4b4b", "#b48cff", "#ffffff", "#ff9a3c", "#6aa0ff"]
    for i, x in enumerate(xs):
        h = 26 + (i * 7) % 20
        L.append(f"line {x} 12 {x} {h + 10} stroke=#3f8a3a sw=3")
    for x, rot in [(-40, 40), (-12, -40), (14, 40), (42, -40)]:
        L.append(f"ellipse {x} 20 5 12 rot={rot} fill=#5fae4a {OUT}")
    L.append(f"rrect -66 0 132 18 r=7 fill=#7a4a22 lin=#8f5a2a,#5c3718 {OUT}")
    L.append("rect -58 10 116 3 fill=#4a2c14 alpha=0.5")
    for i, x in enumerate(xs):
        h = 26 + (i * 7) % 20
        L += _flower_head(x, h + 14, cols[i % len(cols)], 8 if variant != "bloom" else 7)
    return L


# ---------------------------------------------------------------- flower
@register("flower", tags={"small", "nature"}, unique=False, variants=("", "red", "yellow", "blue", "pink"), gap_px=15)
def flower(variant: str) -> List[str]:
    col = FLOWER_COLORS.get(variant, FLOWER_COLORS[""])
    L = [
        "curve 0 0 -3 18 3 30 0 40 stroke=#3f8a3a sw=3",
        f"ellipse -10 14 9 4 rot=30 fill=#5fae4a {OUT}",
        f"ellipse 10 22 9 4 rot=-30 fill=#5fae4a {OUT}",
    ]
    L += _flower_head(0, 44, col, 11)
    L.append("circle -2 46 2 fill=#ffffff alpha=0.7")
    return L


# ---------------------------------------------------------------- mushroom
@register("mushroom", tags={"small", "nature"}, unique=False, gap_px=15)
def mushroom(variant: str) -> List[str]:
    return [
        f"rrect -9 0 18 26 r=7 fill=#f6e8d0 lin=#fff6e6,#e3cfae,0 {OUT}",
        f"poly -24 24 -20 36 -8 44 8 44 20 36 24 24 fill=#e0443a lin=#f26a5a,#c8322c {OUT}",
        f"ellipse 0 26 25 6 fill=#d63a30 {OUT}",
        f"circle -9 34 4 fill=#ffffff {OUT.replace('sw=2', 'sw=1')}",
        f"circle 7 38 3.5 fill=#ffffff {OUT.replace('sw=2', 'sw=1')}",
        f"circle 15 30 3 fill=#ffffff {OUT.replace('sw=2', 'sw=1')}",
        f"circle -17 28 2.5 fill=#ffffff {OUT.replace('sw=2', 'sw=1')}",
        "line -4 2 -4 18 stroke=#ffffff sw=1.5 alpha=0.6",
    ]


# ---------------------------------------------------------------- snail
@register("snail", tags={"small", "nature"}, gap_px=15)
def snail(variant: str) -> List[str]:
    return [
        f"rrect -16 0 36 9 r=4 fill=#e8c27a {OUT}",
        f"poly -14 7 -16 22 -13 22 -10 8 fill=#e8c27a {OUT}",
        f"poly -20 7 -23 20 -20 20 -17 8 fill=#e8c27a {OUT}",
        "circle -22 21 1.5 fill=#3a2a1a",
        "circle -15 21 1.5 fill=#3a2a1a",
        f"circle 6 18 13 fill=#c98a4e lin=#e3a96c,#a86a35 {OUT}",
        "circle 6 18 8.5 fill=none stroke=#6b4423 sw=1.6",
        "circle 6 18 4.5 fill=none stroke=#6b4423 sw=1.6",
        "circle 6 18 1 fill=#6b4423",
        "line 12 25 16 23 stroke=#ffe3b8 sw=1.5 alpha=0.8",
    ]


# ---------------------------------------------------------------- butterfly
@register("butterfly", tags={"small", "nature"}, placement="wall", unique=False, variants=("", "blue", "orange"), gap_px=20)
def butterfly(variant: str) -> List[str]:
    a, b = {"blue": ("#5b9bff", "#a9d0ff"), "orange": ("#ff9a2e", "#ffd27a")}.get(variant, ("#ff7ab8", "#ffc4e0"))
    return [
        f"ellipse -10 116 11 9 rot=25 fill={a} lin={b},{a} {OUT}",
        f"ellipse 10 116 11 9 rot=-25 fill={a} lin={b},{a} {OUT}",
        f"ellipse -8 101 8 7 rot=-25 fill={b} {OUT}",
        f"ellipse 8 101 8 7 rot=25 fill={b} {OUT}",
        "circle -10 117 2.5 fill=#ffffff alpha=0.8",
        "circle 10 117 2.5 fill=#ffffff alpha=0.8",
        f"ellipse 0 108 2.5 13 fill=#3a2a1a {OUT}",
        "curve 0 121 -3 127 -6 129 -6 129 stroke=#3a2a1a sw=1.2",
        "curve 0 121 3 127 6 129 6 129 stroke=#3a2a1a sw=1.2",
    ]


# ---------------------------------------------------------------- rainbow
@register("rainbow", tags={"decor", "nature"}, placement="wall", gap_px=40)
def rainbow(variant: str) -> List[str]:
    L = []
    cols = ["#ff5a5a", "#ff9a3c", "#ffe14a", "#6cd05a", "#4aa8ff", "#8a6aff"]
    base = 100
    for i, c in enumerate(cols):
        R = 148 - i * 11
        k = 1.33 * R
        L.append(f"curve {-R} {base} {-R} {base + k:.0f} {R} {base + k:.0f} {R} {base} stroke={c} sw=11 alpha=0.55")
    # clouds at the ends
    for x in (-146, 146):
        L += [f"circle {x - 14} {base + 6} 14 fill=#ffffff alpha=0.8", f"circle {x + 4} {base + 10} 18 fill=#ffffff alpha=0.8",
              f"circle {x + 20} {base + 5} 12 fill=#ffffff alpha=0.8"]
    return L


# ---------------------------------------------------------------- campfire
@register("campfire", tags={"decor", "light"}, gap_px=40)
def campfire(variant: str) -> List[str]:
    L = ["ellipse 0 30 52 40 fill=#ffd27a alpha=0.1"]
    for x in (-34, -22, -10, 2, 14, 26, 36):
        L.append(f"circle {x} 4 5 fill=#9a9aa0 {OUT}" if False else f"circle {x} 5 5 fill=#9a9aa0 stroke=#3a2a1a sw=1.5")
    L += [
        f"rrect -36 6 72 12 r=5 rot=-12 fill=#7a4a22 {OUT}",
        f"rrect -36 6 72 12 r=5 rot=12 fill=#a56b34 {OUT}",
        "circle -31 20 4 fill=#c99560 stroke=#3a2a1a sw=1.5",
        "circle 31 20 4 fill=#c99560 stroke=#3a2a1a sw=1.5",
        f"poly -22 14 -26 34 -14 44 -12 28 -6 52 4 66 8 46 20 54 22 34 28 28 22 14 fill=#ff7a1a lin=#ffb02e,#e8431a {OUT}",
        "poly -10 14 -12 28 -4 38 0 52 8 36 14 28 12 14 fill=#ffd23f lin=#fff08a,#ffb02e",
        "poly -4 14 -4 26 2 34 8 24 6 14 fill=#fff6c0",
    ]
    return L


# ---------------------------------------------------------------- fishtank
@register("fishtank", tags={"decor"}, variants=("", "dark"), gap_px=30)
def fishtank(variant: str) -> List[str]:
    dark = variant == "dark"
    w1, w2 = ("#2a4a78", "#142848") if dark else ("#8fe0ff", "#3a9ad8")
    L = [
        # cabinet
        f"rrect -62 0 124 58 r=4 fill=#a56b34 lin=#b87a40,#7a4a22 {OUT}",
        f"rrect -54 6 50 44 r=3 fill=#8a5a2b {OUT}",
        f"rrect 4 6 50 44 r=3 fill=#8a5a2b {OUT}",
        "circle -12 28 3 fill=#ffd27a stroke=#3a2a1a sw=1.5",
        "circle 12 28 3 fill=#ffd27a stroke=#3a2a1a sw=1.5",
        # tank
        f"rrect -65 58 130 92 r=6 fill={w1} lin={w1},{w2} {OUT}",
        f"rect -60 62 120 70 fill={w2} alpha=0.25",
        f"rect -60 62 120 14 fill=#e8d29a stroke=none sw=0",
        "rect -60 132 120 14 fill=#ffffff alpha=0.18",
        "line -60 132 60 132 stroke=#ffffff sw=1.5 alpha=0.7",
    ]
    for x, y, r in [(-48, 66, 4), (-30, 67, 3), (-10, 66, 4), (18, 67, 3), (38, 66, 4), (52, 67, 3)]:
        L.append(f"circle {x} {y} {r} fill=#c98a6a stroke=#3a2a1a sw=1")
    # plant
    for x, rot, h in [(40, 12, 38), (48, -8, 30), (33, -14, 26)]:
        L.append(f"ellipse {x} {72 + h / 2} 5 {h / 2} rot={rot} fill=#3fae5a {OUT.replace('sw=2', 'sw=1.5')}")
    # castle-ish rock
    L.append("poly -42 72 -38 90 -26 96 -18 72 fill=#8a8a94 stroke=#3a2a1a sw=1.5")
    # fish
    def fish(x, y, col, flip):
        s = -1 if flip else 1
        return [f"ellipse {x} {y} 11 7 fill={col} {OUT.replace('sw=2', 'sw=1.5')}",
                f"poly {x + s * 9} {y} {x + s * 18} {y + 7} {x + s * 18} {y - 7} fill={col} stroke=#3a2a1a sw=1.5",
                f"circle {x - s * 5} {y + 2} 1.8 fill=#3a2a1a", f"circle {x - s * 5.5} {y + 2.5} 0.7 fill=#ffffff"]
    L += fish(-22, 108, "#ff8a3c", False) + fish(18, 92, "#ffd93b", True) + fish(-2, 124, "#ff6a9a", False)
    for x, y, r in [(-40, 100, 2.5), (-38, 112, 3.5), (30, 118, 2.5), (33, 128, 3.5), (6, 110, 2)]:
        L.append(f"circle {x} {y} {r} fill=#ffffff alpha=0.5 stroke=#ffffff sw=1")
    # lid
    L.append(f"rrect -67 148 134 8 r=3 fill=#3a3a44 {OUT}")
    return L


# ---------------------------------------------------------------- catbasket
@register("catbasket", tags={"decor"}, variants=("", "awake"), gap_px=25)
def catbasket(variant: str) -> List[str]:
    awake = variant == "awake"
    OR, LO = "#f29a3a", "#ffc47a"
    L = [
        f"ellipse 0 26 52 24 fill=#a56b34 {OUT}",   # back rim
        f"rrect -58 0 116 34 r=14 fill=#d9a05a lin=#e8b872,#b8803e {OUT}",
    ]
    # cushion
    L.append(f"ellipse 0 30 46 14 fill=#f08fa8 {OUT}")
    L.append("ellipse 0 32 38 8 fill=#f6b0c2")
    if awake:
        L += [
            f"ellipse -2 38 26 20 fill={OR} {OUT}",
            f"ellipse -2 36 14 12 fill={LO}",
            f"ellipse 20 34 10 8 fill={OR} {OUT}",
            f"circle -2 62 17 fill={OR} lin={LO},{OR} {OUT}",
            f"poly -16 70 -18 88 -6 76 fill={OR} {OUT}",
            f"poly 12 70 14 88 2 76 fill={OR} {OUT}",
            "poly -14 72 -15 82 -9 76 fill=#f6a0a0",
            "poly 10 72 11 82 5 76 fill=#f6a0a0",
            "ellipse -8 63 3.5 4.5 fill=#ffffff stroke=#3a2a1a sw=1.5",
            "ellipse 5 63 3.5 4.5 fill=#ffffff stroke=#3a2a1a sw=1.5",
            "circle -8 63 2 fill=#2a1a10", "circle 5 63 2 fill=#2a1a10",
            "poly -3 58 3 58 0 55 fill=#f08a8a stroke=#3a2a1a sw=1",
            "line -12 68 -22 66 stroke=#3a2a1a sw=1", "line 8 68 18 66 stroke=#3a2a1a sw=1",
            "line -9 70 -5 68 stroke=#3a2a1a sw=1.2", "line 4 68 8 70 stroke=#3a2a1a sw=1.2",
            "line -10 50 -4 56 stroke=#c26a1a sw=2", "line 6 50 2 56 stroke=#c26a1a sw=2",
            "curve 22 30 36 36 36 52 30 56 stroke=#3a2a1a sw=6",
            "curve 22 30 36 36 36 52 30 56 stroke=#f29a3a sw=3",
        ]
    else:
        L += [
            f"ellipse 0 38 38 18 fill={OR} lin={LO},{OR} {OUT}",
            f"ellipse -4 52 24 10 fill={OR} {OUT}",          # head resting
            f"poly -22 56 -24 70 -12 62 fill={OR} {OUT}",
            f"poly 6 58 12 70 16 56 fill={OR} {OUT}",
            "poly -21 58 -22 66 -15 62 fill=#f6a0a0",
            "line -16 50 -8 49 stroke=#3a2a1a sw=1.5", "line -2 50 6 50 stroke=#3a2a1a sw=1.5",
            "circle -22 47 2 fill=#f08a8a",
            "line -2 42 6 56 stroke=#c26a1a sw=2", "line 10 36 14 50 stroke=#c26a1a sw=2", "line 18 36 20 46 stroke=#c26a1a sw=2",
            f"curve 30 30 44 34 40 46 24 48 stroke=#3a2a1a sw=7",
            f"curve 30 30 44 34 40 46 24 48 stroke={OR} sw=4",
        ]
    # front rim + weave
    L += [
        f"rrect -60 20 120 12 r=6 fill=#c68c46 {OUT}",
    ]
    for x in range(-48, 50, 16):
        L.append(f"line {x} 4 {x + 6} 18 stroke=#8a5a2b sw=1.5")
    L.append("line -52 12 52 12 stroke=#8a5a2b sw=1.5")
    return L


# ---------------------------------------------------------------- fridge
@register("fridge", tags={"decor"}, gap_px=30)
def fridge(variant: str) -> List[str]:
    return [
        f"rrect -40 0 80 192 r=12 fill=#9fe0d0 lin=#b8f0e2,#7cc8b6,0 {OUT}",
        "rect -40 120 80 4 fill=#3a2a1a",
        f"rrect -34 6 68 108 r=7 fill=none stroke=#6aa89a sw=1.5",
        # handles
        f"rrect 24 128 6 50 r=3 fill=#f4f4f0 {OUT}",
        f"rrect 24 52 6 44 r=3 fill=#f4f4f0 {OUT}",
        # chrome badge, feet
        "rect -32 -0 10 3 fill=#3a2a1a", "rect 22 0 10 3 fill=#3a2a1a",
        "line -34 184 -34 140 stroke=#ffffff sw=3 alpha=0.5",
        # magnets and notes
        f"rect -26 150 22 26 fill=#fff6b8 rot=-4 {OUT.replace('sw=2', 'sw=1.5')}",
        "line -23 168 -8 169 stroke=#8a8a8a sw=1", "line -23 162 -8 163 stroke=#8a8a8a sw=1",
        "line -23 156 -12 157 stroke=#8a8a8a sw=1",
        "circle -15 175 4 fill=#e0443a stroke=#3a2a1a sw=1.5",
        f"circle 4 146 6 fill=#ff9a3c {OUT.replace('sw=2', 'sw=1.5')}",
        "circle 3 148 1.5 fill=#ffffff alpha=0.8",
        f"poly -12 138 0 138 -6 128 fill=#ee6a9a stroke=#3a2a1a sw=1.5",
        f"rect -4 64 18 22 fill=#ffffff rot=3 {OUT.replace('sw=2', 'sw=1.5')}",
        "circle 4 82 3 fill=#4aa8ff stroke=#3a2a1a sw=1.5",
        "facing left",
    ]
