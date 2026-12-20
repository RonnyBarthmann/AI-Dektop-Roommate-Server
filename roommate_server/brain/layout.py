"""Where does a new prop go? Floor props must not overlap, wall props only avoid other wall props, flat ones (rugs)
can lie under anything. Positions are percentages of the screen width; sizes come from the real prop drawing."""
from __future__ import annotations

import random
from typing import Iterable, List, Optional

from ..props.base import REGISTRY
from ..world_model import PropInfo, WorldState

MARGIN_PCT = 10.0


def placement_of(p: PropInfo) -> str:
    d = REGISTRY.get(p.kind)
    return d.placement if d else "floor"


def _span(p: PropInfo, w: WorldState, gap: float = 0.0) -> "tuple[float, float]":
    half = w.px_to_pct(p.width_px * p.scale * 0.5 + gap) if p.scale and p.width_px < 1000 else w.px_to_pct(p.width_px * 0.5 + gap)
    return p.x - half, p.x + half


def overlap_cost(w: WorldState, x: float, width_px: float, placement: str, gap_px: float,
                 ignore: Iterable[str] = ()) -> float:
    """0 = free, otherwise the overlapped percentage points (summed over the clashing props)."""
    if placement == "flat":
        return 0.0
    half = w.px_to_pct(width_px * 0.5 + gap_px * 0.5)
    lo, hi = x - half, x + half
    cost = 0.0
    for p in w.props.values():
        if p.name in ignore:
            continue
        pl = placement_of(p)
        if pl == "flat":
            continue
        if (pl == "wall") != (placement == "wall"):
            continue                              # wall and floor props live in different layers
        plo, phi = _span(p, w, 0.0)
        o = min(hi, phi) - max(lo, plo)
        if o > 0:
            cost += o
    return cost


def find_x(w: WorldState, rng: random.Random, width_px: float, placement: str = "floor", gap_px: float = 30.0,
           prefer: Optional[float] = None, near: Optional[float] = None, ignore: Iterable[str] = ()) -> float:
    """Best free x (percent). ``prefer`` = wished position, ``near`` = stay close to that x when possible."""
    half = w.px_to_pct(width_px * 0.5)
    lo = max(MARGIN_PCT, half + 2.0)
    hi = min(100.0 - MARGIN_PCT, 100.0 - half - 2.0)
    if hi <= lo:
        return 50.0
    cands: List[float] = []
    if prefer is not None:
        cands.append(max(lo, min(hi, prefer)))
    steps = 24
    cands += [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    rng.shuffle(cands[1 if prefer is not None else 0:])
    best, best_score = cands[0], 1e9
    for x in cands:
        c = overlap_cost(w, x, width_px, placement, gap_px, ignore) * 10.0
        if prefer is not None:
            c += abs(x - prefer) * 0.05
        if near is not None:
            c += abs(x - near) * 0.3
        c += abs(x - w.x) < 6 and 0.5 or 0.0       # do not build exactly where she stands
        if c < best_score - 1e-9:
            best, best_score = x, c
        if c == 0.0 and prefer is not None and x == cands[0]:
            return x
    return round(best, 1)
