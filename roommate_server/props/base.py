"""Prop definitions: drawing functions + metadata, registry and the ``BuiltProp`` the script builder emits."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set

from ..dsl import ParsedProp, mirror_lines, parse_prop, to_dsl


@dataclass
class BuiltProp:
    """A prop ready to be sent: name, drawing lines and everything the planner needs to know."""
    name: str
    kind: str
    lines: List[str]
    parsed: ParsedProp
    facing: str = "left"
    scale: float = 1.0
    variant: str = ""

    @property
    def width_px(self) -> float:
        return self.parsed.width

    @property
    def height_px(self) -> float:
        return self.parsed.height

    @property
    def anchors(self) -> Set[str]:
        return set(self.parsed.anchors)

    def dsl(self, at: Optional[float] = None, scale: Optional[float] = None) -> str:
        return to_dsl(self.name, self.lines, at=at, scale=self.scale if scale is None else scale)


@dataclass
class PropDef:
    """One kind of object the NPC can build.

    ``draw`` returns the drawing lines (see ``docs/AUTHORING.md``) for the *left-facing* version and receives the
    chosen variant name (``""`` = default). The server mirrors the result when the other direction is requested.
    """
    kind: str
    draw: Callable[[str], List[str]]
    tags: Set[str] = field(default_factory=set)            # seat bed holdable small decor nature wall flat light ...
    placement: str = "floor"                               # floor | wall | flat  (overlap rules of the layout planner)
    unique: bool = True                                    # False: flower, flower2, ...
    variants: Sequence[str] = ()
    gap_px: float = 30.0                                   # free space the layout planner keeps around it

    def build(self, name: Optional[str] = None, facing: Optional[str] = None, variant: str = "",
              scale: float = 1.0) -> BuiltProp:
        lines = [ln for ln in self.draw(variant) if ln.strip()]
        parsed = parse_prop(lines)
        drawn_facing = "left" if parsed.facing == "left" else "right"
        want = facing or drawn_facing
        has_facing_line = any(ln.strip().lower().startswith("facing") for ln in lines)
        if has_facing_line and want != drawn_facing:
            lines = mirror_lines(lines)
            parsed = parse_prop(lines)
            drawn_facing = want
        return BuiltProp(name=name or self.kind, kind=self.kind, lines=lines, parsed=parsed,
                         facing=drawn_facing if has_facing_line else "left", scale=scale, variant=variant)


REGISTRY: Dict[str, PropDef] = {}


def register(kind: str, tags: Iterable[str] = (), placement: str = "floor", unique: bool = True,
             variants: Sequence[str] = (), gap_px: float = 30.0):
    """Decorator: ``@register("chair", tags={"seat"})`` on a function ``(variant) -> list[str]``."""
    def deco(fn: Callable[[str], List[str]]) -> Callable[[str], List[str]]:
        if kind in REGISTRY:
            raise ValueError(f"prop kind '{kind}' registered twice")
        REGISTRY[kind] = PropDef(kind=kind, draw=fn, tags=set(tags), placement=placement, unique=unique,
                                 variants=tuple(variants), gap_px=gap_px)
        return fn
    return deco


def get(kind: str) -> PropDef:
    return REGISTRY[kind]
