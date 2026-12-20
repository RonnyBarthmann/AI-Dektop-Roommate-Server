"""Devices, held objects and event props."""
from __future__ import annotations

from typing import List

from .base import register

OL = "stroke=#3a2a1a sw=2"


@register("tv", tags={"decor"}, variants=("", "nature", "drama", "cartoon", "static"), gap_px=30)
def tv(variant: str) -> List[str]:
    L = [
        # low stand
        f"rect -52 0 8 14 fill=#7a4a22 {OL}",
        f"rect 44 0 8 14 fill=#7a4a22 {OL}",
        f"rect -60 12 120 14 r=3 fill=#a56b34 {OL}",
        f"rect -44 16 88 3 fill=#8a5a2b alpha=0.5",
        # tv body
        f"rect -65 26 130 84 r=7 fill=#3b3f4a {OL}",
        f"rect -58 33 116 70 r=3 fill=#1b1d24 {OL}",
        f"circle 52 29 1.5 fill=#e86060",
    ]
    if variant == "nature":
        L += ["rect -57 34 114 68 fill=#9fd6f2",
              "circle 30 84 10 fill=#ffd84a stroke=#e0a800 sw=1",
              "poly -57 34 -57 64 -35 74 -10 62 10 56 30 62 57 52 57 34 fill=#6fbf5a",
              "poly -57 34 -57 50 -30 56 0 44 30 48 57 40 57 34 fill=#4f9f45",
              "ellipse -30 90 10 4 fill=#ffffff", "ellipse -20 92 8 4 fill=#ffffff"]
    elif variant == "cartoon":
        L += ["rect -57 34 114 68 fill=#ffe9a8",
              "circle -30 70 18 fill=#ff6b6b stroke=#3a2a1a sw=1",
              "rect 0 42 30 30 fill=#4aa8ff stroke=#3a2a1a sw=1",
              "poly 30 60 52 60 41 94 fill=#ffd23f stroke=#3a2a1a sw=1",
              "circle -8 90 6 fill=#7bd66b", "circle -36 44 5 fill=#c77dff",
              "curve -50 40 -20 55 10 38 stroke=#ff9f1c sw=3 fill=none"]
    elif variant == "drama":
        L += ["rect -57 34 114 68 fill=#7a5a6a",
              "rect -57 34 114 20 fill=#5a3f4a",
              "circle -22 72 13 fill=#f2c7a0 stroke=#3a2a1a sw=1",
              "poly -45 34 -40 54 -4 54 0 34 fill=#c9484a",
              "circle -22 76 14 fill=#3a2a1a alpha=0.35",
              "circle 24 70 13 fill=#e8b890 stroke=#3a2a1a sw=1",
              "poly 2 34 6 54 44 54 48 34 fill=#4a6fa5",
              "rect 14 76 20 8 r=4 fill=#5a3a22",
              "circle -26 71 1.5 fill=#3a2a1a", "circle -18 71 1.5 fill=#3a2a1a",
              "circle 20 70 1.5 fill=#3a2a1a", "circle 28 70 1.5 fill=#3a2a1a",
              "curve -26 66 -22 63 -18 66 stroke=#3a2a1a sw=1 fill=none"]
    elif variant == "static":
        L += ["rect -57 34 114 68 fill=#9a9a9a"]
        import random
        r = random.Random(7)
        for i in range(14):
            y = 36 + i * 4.8
            x = -57 + r.random() * 60
            w = 20 + r.random() * 50
            c = r.choice(["#d8d8d8", "#5a5a5a", "#f4f4f4", "#7a7a7a"])
            L.append(f"rect {x:.0f} {y:.0f} {w:.0f} 3 fill={c}")
        L.append("rect -57 34 114 68 fill=none stroke=#3a2a1a sw=1")
    else:
        cols = ["#e8e8e8", "#f2d13a", "#4ac6d6", "#5ac45a", "#d65ac6", "#e24a4a", "#4a5ae2"]
        for i, c in enumerate(cols):
            L.append(f"rect {-57 + i * 16.3:.1f} 52 16.3 50 fill={c}")
        for i, c in enumerate(["#4a5ae2", "#222222", "#d65ac6", "#222222", "#4ac6d6", "#222222", "#e8e8e8"]):
            L.append(f"rect {-57 + i * 16.3:.1f} 44 16.3 8 fill={c}")
        L.append("rect -57 34 114 10 fill=#2a3a6a")
        L.append("circle 0 70 0.1 fill=none")
    L += ["poly -58 103 -58 80 -30 103 fill=#ffffff alpha=0.12", "facing left"]
    return L


@register("radio", tags={"decor", "small"}, variants=("", "on"), gap_px=20)
def radio(variant: str) -> List[str]:
    on = variant == "on"
    L = [
        f"line 24 40 36 62 sw=2 stroke=#3a2a1a",
        f"circle 36 62 2 fill=#c0c0c0 {OL}",
        f"rrect -28 38 56 5 r=2 fill=none stroke=#3a2a1a sw=3",
        f"rect -30 0 60 40 r=6 fill=#d9584a {OL}",
        f"rect -30 26 60 14 r=6 fill=#e87a5e",
        f"rect -26 28 52 8 r=2 fill=#f4e7c4 {OL}",
        "line -4 29 -4 35 sw=1 stroke=#e24a4a",
        f"circle -17 13 10 fill=#2f2f36 {OL}",
        f"circle -17 13 5 fill=#555561",
        f"circle 17 13 10 fill=#2f2f36 {OL}",
        f"circle 17 13 5 fill=#555561",
        f"rect -6 8 12 10 r=2 fill=#f2d13a {OL}",
        "circle 0 22 2 fill=#3a2a1a",
        "line -24 33 -12 33 sw=1 stroke=#3a2a1a",
    ]
    if on:
        L = ["circle 0 24 38 fill=#ffe9a0 alpha=0.28"] + L
        for (x, y, c) in [(-44, 54, "#f2d13a"), (36, 58, "#ff7aa8"), (-34, 74, "#5ac4d6")]:
            L += [f"line {x + 4} {y + 2} {x + 4} {y + 14} sw=2 stroke=#3a2a1a",
                  f"line {x + 4} {y + 14} {x + 10} {y + 11} sw=2 stroke=#3a2a1a",
                  f"ellipse {x} {y} 5 3.5 rot=20 fill={c} stroke=#3a2a1a sw=1.5"]
    return L


@register("easel", tags={"decor"}, variants=("", "sketch", "half", "done"), gap_px=40)
def easel(variant: str) -> List[str]:
    W = "#a56b34"
    L = [
        f"line -8 190 -46 0 sw=6 stroke=#3a2a1a",
        f"line -8 190 -46 0 sw=3 stroke={W}",
        f"line 8 190 46 0 sw=6 stroke=#3a2a1a",
        f"line 8 190 46 0 sw=3 stroke={W}",
        f"line 0 180 4 20 sw=6 stroke=#3a2a1a",
        f"line 0 180 4 20 sw=3 stroke=#8a5a2b",
        f"rect -42 58 84 9 r=2 fill={W} {OL}",
        f"rect -40 66 80 100 fill=#f7f2e4 {OL}",
        f"rect -44 160 88 8 r=2 fill={W} {OL}",
        f"rect -10 172 20 10 r=2 fill={W} {OL}",
        f"rect -3 84 6 0.1 fill=none",
    ]
    cx0, cy0 = -38, 70
    if variant == "sketch":
        L += ["curve -36 110 -20 130 -6 112 stroke=#6a6a6a sw=1 fill=none",
              "curve -6 112 10 140 36 108 stroke=#6a6a6a sw=1 fill=none",
              "circle 22 146 9 fill=none stroke=#6a6a6a sw=1",
              "line -36 100 36 100 stroke=#6a6a6a sw=1",
              "line -30 90 -10 98 stroke=#6a6a6a sw=1", "line 5 85 30 92 stroke=#6a6a6a sw=1"]
    elif variant == "half":
        L += ["rect -38 108 76 56 fill=#9fd6f2",
              "circle 22 146 9 fill=#ffd84a",
              "poly -38 108 -38 126 -20 134 0 120 18 128 38 112 38 108 fill=#6fbf5a",
              "curve -36 100 -20 124 -6 106 stroke=#6a6a6a sw=1 fill=none",
              "line -38 100 38 100 stroke=#6a6a6a sw=1"]
    elif variant == "done":
        L += ["rect -38 72 76 92 fill=#ffd9a0",
              "rect -38 130 76 34 fill=#9fd6f2",
              "circle 20 148 10 fill=#ffd84a stroke=#e0a800 sw=1",
              "ellipse -18 152 10 4 fill=#ffffff",
              "poly -38 100 -38 126 -20 136 0 118 20 128 38 112 38 100 fill=#6fbf5a",
              "poly -38 72 -38 96 -10 102 20 90 38 96 38 72 fill=#4f9f45",
              "rect -4 76 8 24 fill=#7a4a22",
              "circle 0 106 10 fill=#e86a5a",
              "circle -22 84 3 fill=#ff6b9a", "circle 14 80 3 fill=#f2d13a", "circle 26 86 3 fill=#c77dff"]
    # palette hanging on the right leg
    L += [f"ellipse 38 40 17 12 rot=-15 fill=#e9c88f {OL}",
          "circle 33 36 2 fill=#222222",
          "circle 27 42 3.2 fill=#e24a4a", "circle 35 47 3.2 fill=#f2d13a",
          "circle 44 46 3.2 fill=#4a8fe2", "circle 47 38 3.2 fill=#5ac45a", "circle 40 33 3.2 fill=#ffffff stroke=#3a2a1a sw=1"]
    return L


BOOK = {"": "#e8a33a", "red": "#d9584a", "green": "#5aa66a", "blue": "#4a7ac4"}


@register("book", tags={"holdable", "small"}, variants=("", "red", "green", "blue"), unique=False, gap_px=10)
def book(variant: str) -> List[str]:
    c = BOOK.get(variant, BOOK[""])
    return [
        f"rect -18 0 36 8 r=1 fill=#f7f2e4 {OL}",
        f"rect -19 0 34 2.5 fill={c} stroke=#3a2a1a sw=1",
        f"rect -19 5.5 34 2.5 fill={c} stroke=#3a2a1a sw=1",
        f"rect -19 0 6 8 fill={c} {OL}",
        f"rect -13 0 32 0.1 fill=none",
        f"rect -2 2 14 4 r=1 fill=#f2e4b0 stroke=#3a2a1a sw=1",
        "line -16 7 -16 1 sw=1 stroke=#ffffff alpha=0.5",
        "anchor hold 0 4",
    ]


@register("cup", tags={"holdable", "small"}, variants=("", "empty"), unique=False, gap_px=10)
def cup(variant: str) -> List[str]:
    L = [
        f"ellipse 0 3 17 4 fill=#f2f2f2 {OL}",
        f"circle 12 15 6 fill=none stroke=#3a2a1a sw=4",
        f"circle 12 15 6 fill=none stroke=#f2f2f2 sw=2",
        f"poly -11 20 11 20 8 7 -8 7 fill=#f2f2f2 {OL}",
        f"ellipse 0 20 11 3 fill=#fbfbfb {OL}",
        f"ellipse 0 20 9 2 fill=#8a5a2b",
        "rect -8 12 16 3 fill=#e8788a",
        "line -8 16 -9 10 sw=1 stroke=#ffffff alpha=0.7",
        "anchor hold 0 12",
    ]
    if variant != "empty":
        L += ["curve -4 24 -8 28 -3 31 stroke=#c8c8d0 sw=1.5 fill=none",
              "curve -3 31 2 34 -1 37 stroke=#c8c8d0 sw=1.5 fill=none",
              "curve 4 24 8 28 3 31 stroke=#c8c8d0 sw=1.5 fill=none",
              "curve 3 31 -2 34 1 38 stroke=#c8c8d0 sw=1.5 fill=none"]
    return L


@register("teapot", tags={"holdable", "small"}, unique=False, gap_px=10)
def teapot(variant: str) -> List[str]:
    return [
        f"poly 14 12 26 24 30 34 24 33 16 24 fill=#6aa6c4 {OL}",
        f"circle -22 20 8 fill=none stroke=#3a2a1a sw=5",
        f"circle -22 20 8 fill=none stroke=#6aa6c4 sw=2.5",
        f"ellipse 0 15 20 14 fill=#6aa6c4 {OL}",
        f"rect -10 26 20 4 r=2 fill=#5a92b0 {OL}",
        f"ellipse 0 30 9 5 fill=#6aa6c4 {OL}",
        "circle 0 37 3 fill=#e8788a stroke=#3a2a1a sw=1.5",
        "ellipse -2 4 14 4 fill=none",
        "rect -10 0 20 4 r=1 fill=#5a92b0 stroke=#3a2a1a sw=1.5",
        "curve -10 12 0 18 10 12 stroke=#ffffff sw=2 fill=none alpha=0.6",
        "circle -6 16 2 fill=#e8788a", "circle 6 16 2 fill=#e8788a", "circle 0 10 2 fill=#e8788a",
        "anchor hold 0 18",
    ]


@register("ball", tags={"holdable", "small"}, unique=False, gap_px=10)
def ball(variant: str) -> List[str]:
    cols = ["#e24a4a", "#f2d13a", "#4a8fe2", "#5ac45a"]
    L = [f"circle 0 17 17 fill=#ffffff {OL}"]
    for i, c in enumerate(cols):
        a0 = -90 + i * 90 - 25
        L.append(f"arc 0 17 16 {a0 - 20 + 45} {a0 + 20 + 45} stroke=none fill={c}")
    L = [f"circle 0 17 17 fill=#ffffff {OL}",
         "poly 0 17 0 34 -9 33 fill=#e24a4a",
         "poly 0 17 -9 33 -15 27 fill=#f2d13a",
         "poly 0 17 -15 27 -17 17 -15 8 fill=#4a8fe2",
         "poly 0 17 9 33 0 34 fill=#ffffff",
         "poly 0 17 15 27 9 33 fill=#5ac45a",
         "poly 0 17 17 17 15 27 fill=#f2d13a",
         "poly 0 17 15 8 17 17 fill=#e24a4a",
         "poly 0 17 15 8 9 1 0 0 fill=#4a8fe2",
         "poly 0 17 0 0 -9 1 -15 8 fill=#5ac45a",
         f"circle 0 17 17 fill=none {OL}",
         "circle 0 17 2.5 fill=#ffffff stroke=#3a2a1a sw=1.5",
         "ellipse -7 26 4 2.5 rot=40 fill=#ffffff alpha=0.7",
         "anchor hold 0 17"]
    return L


@register("guitar", tags={"holdable"}, gap_px=20)
def guitar(variant: str) -> List[str]:
    return [
        # neck + head
        f"rect -3.5 56 7 46 fill=#4a2c14 {OL}",
        f"rrect -6 100 12 14 r=3 fill=#6a3a1a {OL}",
        "circle -3 104 1.5 fill=#e8d8a0", "circle -3 109 1.5 fill=#e8d8a0",
        "circle 3 104 1.5 fill=#e8d8a0", "circle 3 109 1.5 fill=#e8d8a0",
        # body
        f"ellipse 0 18 28 20 fill=#c9803a {OL}",
        f"ellipse 0 44 21 17 fill=#c9803a {OL}",
        f"ellipse 0 18 26 18 fill=#c9803a lin=#e0a050,#b06a28,90",
        f"circle 0 26 9 fill=#2a1a10 {OL}",
        f"circle 0 26 11 fill=none stroke=#6a3a1a sw=2",
        f"rect -9 6 18 5 r=2 fill=#5a3216 {OL}",
        "line 0 12 0 105 sw=1 stroke=#e8e0c8",
        "line -1.6 12 -1.6 105 sw=1 stroke=#e8e0c8",
        "line 1.6 12 1.6 105 sw=1 stroke=#e8e0c8",
        "ellipse -12 52 3 8 rot=-20 fill=#ffffff alpha=0.3",
        "anchor hold 0 58",
    ]


@register("wateringcan", tags={"holdable", "small"}, unique=False, gap_px=10)
def wateringcan(variant: str) -> List[str]:
    return [
        f"curve 16 30 30 36 24 40 stroke=#3a2a1a sw=2 fill=none",
        f"poly 14 8 30 32 34 31 18 5 fill=#5aa66a {OL}",
        f"rect 30 28 3 8 fill=#4a9a5a",
        f"poly 29 33 38 42 40 36 33 29 fill=#7ac47a {OL}",
        f"circle -22 22 9 fill=none stroke=#3a2a1a sw=5",
        f"circle -22 22 9 fill=none stroke=#4a8a58 sw=2.5",
        f"rect -17 0 34 28 r=4 fill=#5aa66a lin=#7ac47a,#4a8a58,0 {OL}",
        f"ellipse 0 28 17 4 fill=#3a6a42 {OL}",
        f"rect -17 8 34 3 fill=#4a8a58",
        f"curve -6 28 0 44 8 40 stroke=#3a2a1a sw=2 fill=none",
        "line -12 24 -12 12 sw=1.5 stroke=#ffffff alpha=0.5",
        "anchor hold -22 22",
    ]


@register("walkman", tags={"holdable", "small"}, unique=False, gap_px=10)
def walkman(variant: str) -> List[str]:
    return [
        f"curve -6 17 -6 30 0 31 stroke=#3a2a1a sw=2.5 fill=none",
        f"curve 0 31 6 30 6 17 stroke=#3a2a1a sw=2.5 fill=none",
        f"rect -10 0 20 22 r=3 fill=#4a8fe2 {OL}",
        f"rect -7 10 14 9 r=1 fill=#2f2f36 {OL}",
        "circle -3 14.5 2 fill=#e8e0c8", "circle 3 14.5 2 fill=#e8e0c8",
        "rect -7 3 4 4 r=1 fill=#f2d13a stroke=#3a2a1a sw=1",
        "rect -1 3 4 4 r=1 fill=#e24a4a stroke=#3a2a1a sw=1",
        "rect 5 3 3 4 r=1 fill=#e8e0c8 stroke=#3a2a1a sw=1",
        f"circle -6 17 4 fill=#e24a4a {OL}",
        f"circle 6 17 4 fill=#e24a4a {OL}",
        "anchor hold 0 11",
    ]


@register("cookies", tags={"holdable", "small"}, unique=False, gap_px=10)
def cookies(variant: str) -> List[str]:
    L = [
        f"ellipse 0 5 21 5 fill=#f2f2f2 {OL}",
        f"ellipse 0 5 14 2.5 fill=#e2e2ee",
    ]
    spots = [(-10, 11, 9), (9, 11, 9), (0, 14, 9), (-4, 22, 9), (6, 23, 8)]
    # back row first
    for (x, y, r) in [(-4, 24, 9), (7, 23, 8), (-11, 13, 9), (10, 13, 9), (0, 14, 9)]:
        L.append(f"circle {x} {y} {r} fill=#c98a4a {OL}")
        L.append(f"circle {x - 2} {y + 2} {r - 4} fill=#d99c5a")
    for (x, y) in [(-4, 27), (8, 25), (-13, 16), (-9, 12), (10, 16), (13, 11), (-2, 16), (3, 12), (1, 22)]:
        L.append(f"circle {x} {y} 1.8 fill=#4a2c14")
    L.append("anchor hold 0 6")
    return L


@register("parcel", tags={"decor"}, variants=("", "open"), gap_px=30)
def parcel(variant: str) -> List[str]:
    C = "#c9955a"
    if variant == "open":
        return [
            f"poly -34 52 -44 66 -40 76 -28 72 fill=#d4a266 {OL}",
            f"poly 34 52 44 66 40 76 28 72 fill=#d4a266 {OL}",
            f"rect -40 0 80 54 r=2 fill=#7a4f26 {OL}",
            f"rect -34 4 68 44 fill=#5a3a1a",
            f"rect -34 0 68 0.1 fill=none",
            "text -10 24 \"?\" size=30 fill=#ffe27a stroke=#3a2a1a sw=1",
            "poly 26 44 28 40 32 40 29 38 30 34 26 36 22 34 23 38 20 40 24 40 fill=#fff2a0",
            "poly -30 40 -28 37 -25 37 -27 35 -26 32 -30 34 -33 32 -32 35 -34 37 -31 37 fill=#fff2a0",
            f"poly -40 54 -40 0 -34 0 -34 54 fill=#c9955a alpha=0.0",
            f"rect -40 0 80 6 fill=#a97a42 alpha=0.0",
            f"rect -40 0 80 12 fill=#c9955a {OL}",
            f"rect -40 0 80 2 fill=#a97a42",
            f"rect -8 0 16 12 fill=#e8d8a0 alpha=0.0",
        ]
    return [
        f"rect -40 0 80 58 r=2 fill=#c9955a lin=#d8a468,#b9854a,90 {OL}",
        f"rect -40 44 80 14 r=2 fill=#b9854a {OL}",
        f"rect -9 0 18 58 fill=#e8d8a0 stroke=#3a2a1a sw=1.5",
        "line -40 44 40 44 sw=1.5 stroke=#3a2a1a",
        f"rect 16 12 20 16 r=1 fill=#fdfaf0 {OL}",
        "line 19 22 33 22 sw=1.5 stroke=#d9584a",
        "line 19 17 29 17 sw=1.5 stroke=#6a6a6a",
        # ribbon bow
        f"ellipse -9 62 9 6 rot=20 fill=#e24a4a {OL}",
        f"ellipse 9 62 9 6 rot=-20 fill=#e24a4a {OL}",
        f"circle 0 60 4 fill=#c93a3a {OL}",
        "line -20 8 -20 14 sw=1 stroke=#7a4a22",
    ]
