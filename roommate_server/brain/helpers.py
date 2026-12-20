"""Small building blocks shared by the activities."""
from __future__ import annotations

from typing import Optional

from ..world_model import PropInfo


def seat(c, prefer: str = "chair") -> Optional[PropInfo]:
    """An existing seat (preferred kind first), otherwise a freshly built one."""
    order = [prefer] + [k for k in ("chair", "sofa", "bench") if k != prefer]
    for k in order:
        p = c.get(k)
        if p:
            return p
    return c.ensure(prefer)


def beside(c, anchor: PropInfo, kind: str, gap_px: float = 50.0, side: Optional[str] = None, variant: str = "",
           **kw) -> Optional[PropInfo]:
    """Build ``kind`` next to ``anchor`` on the side the anchor faces (or ``side``)."""
    ex = c.get(kind)
    if ex:
        return ex
    from ..props.base import REGISTRY
    d = REGISTRY.get(kind)
    if d is None:
        return None
    b = d.build(variant=variant)
    half = c.w.px_to_pct((anchor.width_px * anchor.scale + b.width_px * c.scale) * 0.5 + gap_px)
    sd = side or anchor.facing
    x = anchor.x - half if sd == "left" else anchor.x + half
    if not 9.0 <= x <= 91.0:
        x = anchor.x + half if sd == "left" else anchor.x - half
    x = max(9.0, min(91.0, x))
    return c.ensure(kind, variant=variant, at=x, **kw)


def go_to_prop(c, p: Optional[PropInfo]) -> bool:
    return bool(p) and c.s.walk(p.name)


def pick_hold(c, kind: str, variant: str = "") -> Optional[PropInfo]:
    """Build (if needed), walk to and take an object into the hand."""
    p = c.ensure(kind, variant)
    if p is None:
        return None
    if c.w.holding and c.w.holding != p.name:
        c.s.drop()
    c.s.walk(p.name)
    return p if c.s.hold(p.name) else None


def tidy_hands(c) -> None:
    """Sit/stand state that allows a DROP without floating in the air."""
    if c.w.using:
        c.s.getup()
    if c.w.holding or c.w.covered_by:
        c.s.drop()
