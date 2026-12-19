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
