"""A virtual copy of the client's world (``src/world.c``).

The real client is the source of truth: every request carries a ``[world]`` snapshot that is parsed with
:meth:`WorldState.parse`. While a script is being built the same class is advanced command by command, so helpers always
know what the figure is doing *after the previous lines* (sitting? holding something? which props exist?).
The offline simulator (``tools/simulate.py``) also uses it to play the client.

Only behaviour that matters for choosing the next command is modelled; positions are percentages of the screen width.
"""
from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

MAX_PROPS = 24                      # client limit (props.h)
STANDABLE_FROM = ("sit", "sit_floor", "lie", "sleep", "kneel", "crouch", "bow")

# poses that also change the emotion (figure.c pose table)
POSE_EMOTION = {"sleep": "sleepy", "arms_up": "happy", "hands_hips": "smug", "sad": "sad", "dangle": "surprised"}

HOLD_MODES = ("hold", "grab", "carry", "take", "pick")
COVER_MODES = ("cover", "blanket")
LOOK_MODES = ("look", "admire", "watch", "inspect", "visit")
SIT_MODES = ("sit", "sitting")
LIE_MODES = ("lie", "sleep", "lay")


def norm_name(name: str) -> str:
    """Prop names are lower-cased and stripped of everything but [a-z0-9_-] (props.c)."""
    return re.sub(r"[^a-z0-9_-]", "", name.lower())[:31] or "thing"


@dataclass
class PropInfo:
    name: str
    x: float                                   # percent of the screen width
    anchors: Set[str] = field(default_factory=set)
    never_used: bool = True
    kind: str = ""                             # library kind when the server built it ("" = foreign prop)
    width_px: float = 100.0                    # footprint in pixels (unknown props: a guess)
    height_px: float = 80.0
    scale: float = 1.0
    facing: str = "left"                       # direction a sitter looks / side of the head for beds


@dataclass
class WorldState:
    pose: str = "stand"
    emotion: str = "neutral"
    x: float = 50.0
    facing: str = "left"
    using: Optional[Tuple[str, str]] = None    # (prop name, mode)
    holding: Optional[str] = None
    covered_by: Optional[str] = None
    wearing: Dict[str, Tuple[str, str]] = field(default_factory=dict)   # slot -> (style, "#rrggbb")
    props: Dict[str, PropInfo] = field(default_factory=dict)
    screen_w: int = 1920

    # ------------------------------------------------------------------------------------------------------
    # snapshot parsing / printing (format of world_describe() in the client)
    # ------------------------------------------------------------------------------------------------------
    _PROP_RE = re.compile(r"(\S+?)@(-?\d+)%(\(never used yet\))?(?:\[([a-z,]*)\])?")

    @classmethod
    def parse(cls, text: str, screen_w: int = 1920) -> "WorldState":
        w = cls(screen_w=screen_w)
        first = text.strip().splitlines()[0] if text.strip() else ""
        # the first line carries the key=value pairs; wearing/props come on their own lines
        kv = text
        m = re.search(r"\bpose=(\S+)", kv)
        if m:
            w.pose = m.group(1)
        m = re.search(r"\bemotion=(\S+)", kv)
        if m:
            w.emotion = m.group(1)
        m = re.search(r"\bx=(-?\d+)%", first or kv)
        if m:
            w.x = float(m.group(1))
        m = re.search(r"\bfacing=(left|right)", kv)
        if m:
            w.facing = m.group(1)
        m = re.search(r"\busing=([^\s(]+)\(([^)]*)\)", kv)
        if m:
            w.using = (m.group(1), m.group(2))
        m = re.search(r"\bholding=(\S+)", kv)
        if m:
            w.holding = m.group(1)
        m = re.search(r"\bcovered_by=(\S+)", kv)
        if m:
            w.covered_by = m.group(1)
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("wearing:"):
                for slot, style, col in re.findall(r"(\w+)=(\w+)\((#[0-9a-fA-F]{6})\)", s):
                    w.wearing[slot] = (style, col.lower())
            elif s.startswith("props:"):
                body = s[len("props:"):].strip()
                if body and body != "none":
                    for pm in cls._PROP_RE.finditer(body):
                        anchors = set(a for a in (pm.group(4) or "").split(",") if a)
                        w.props[pm.group(1)] = PropInfo(
                            name=pm.group(1), x=float(pm.group(2)), anchors=anchors,
                            never_used=bool(pm.group(3)))
        return w

    def describe(self) -> str:
        """Exactly what the client's ``world_describe`` prints (without the 2-space indent of the first line)."""
        out = f"pose={self.pose} emotion={self.emotion} x={int(self.x)}% facing={self.facing}"
        if self.using:
            out += f" using={self.using[0]}({self.using[1]})"
        if self.holding:
            out += f" holding={self.holding}"
        if self.covered_by:
            out += f" covered_by={self.covered_by}"
        out += "\n  wearing:"
        for slot in ("hair", "top", "bottom", "shoes", "hat", "glasses", "accessory"):
            if slot in self.wearing and self.wearing[slot][0] != "none":
                style, col = self.wearing[slot]
                out += f" {slot}={style}({col})"
        out += "\n  props:"
        if not self.props:
            out += " none"
        for p in self.props.values():
            out += f" {p.name}@{int(p.x)}%" + ("(never used yet)" if p.never_used else "")
            if p.anchors:
                out += "[" + ",".join(a for a in ("seat", "lie", "top", "hold") if a in p.anchors) + "]"
        return out

    def clone(self) -> "WorldState":
        return copy.deepcopy(self)

    # ------------------------------------------------------------------------------------------------------
    # queries
    # ------------------------------------------------------------------------------------------------------
    def prop(self, name: Optional[str]) -> Optional[PropInfo]:
        return self.props.get(norm_name(name)) if name else None

    def has(self, name: str) -> bool:
        return norm_name(name) in self.props

    def of_kind(self, kind: str) -> List[PropInfo]:
        """Props of a library kind (``flower``, ``flower2`` ... share the kind ``flower``)."""
        return [p for p in self.props.values() if p.kind == kind or (not p.kind and re.sub(r"\d+$", "", p.name) == kind)]

    def with_anchor(self, anchor: str) -> List[PropInfo]:
        return [p for p in self.props.values() if anchor in p.anchors]

    @property
    def sitting(self) -> bool:
        return bool(self.using and self.using[1] in ("sit", "sitting"))

    @property
    def sleeping(self) -> bool:
        return bool(self.using and self.using[1] == "sleep") or self.pose == "sleep"

    @property
    def lying(self) -> bool:
        return bool(self.using and self.using[1] in ("lie", "sleep", "lay")) or self.pose in ("lie", "sleep")

    @property
    def carried(self) -> bool:
        return self.pose == "dangle"

    def pct_to_px(self, pct: float) -> float:
        return pct / 100.0 * self.screen_w

    def px_to_pct(self, px: float) -> float:
        return px / self.screen_w * 100.0

    # ------------------------------------------------------------------------------------------------------
    # virtual execution (mirrors world.c exec())
    # ------------------------------------------------------------------------------------------------------
    def _release(self) -> None:
        self.using = None

    def _ensure_standing(self) -> None:
        if self.pose in STANDABLE_FROM:
            self.pose = "hold" if self.holding else "stand"

    def _set_pose(self, pose: str) -> None:
        self.pose = pose
        if pose in POSE_EMOTION:
            self.emotion = POSE_EMOTION[pose]

    def resolve_x(self, target: str) -> Optional[float]:
        t = target.lower().rstrip("%")
        if t == "left":
            return 9.0
        if t == "right":
            return 91.0
        if t in ("center", "middle", "centre"):
            return 50.0
        if t in ("mouse", "cursor", "user"):
            return None                         # unknown to the server: the figure walks to the pointer
        try:
            return max(0.0, min(100.0, float(t)))
        except ValueError:
            p = self.prop(target)
            return p.x if p else None

    def _clamp_x(self, x: float) -> float:
        margin = self.px_to_pct(60.0)
        return max(margin, min(100.0 - margin, x))

    def do_walk(self, target: str) -> bool:
        x = self.resolve_x(target)
        if x is None:
            return target.lower() in ("mouse", "cursor", "user")     # walks, but we do not know where to
        if self.using:
            self._release()
        self._ensure_standing()
        self.facing = "right" if x > self.x else "left"
        self.x = self._clamp_x(x)
        return True

    def do_use(self, name: str, mode: str) -> bool:
        p = self.prop(name)
        if p is None:
            return False
        m = mode.lower()
        if m in HOLD_MODES:
            if self.holding and self.holding != p.name:
                pass                             # the previous item falls to the floor
            self.holding = p.name
            p.never_used = False
            if not self.using:
                self._set_pose("hold")
            return True
        if m in COVER_MODES:
            self.covered_by = p.name
            p.never_used = False
            return True
        if self.using:
            self._release()
        self._ensure_standing()
        p.never_used = False
        if m in LOOK_MODES:
            gap = self.px_to_pct(p.width_px * 0.5 + 70.0)
            self.x = self._clamp_x(p.x - gap if self.x < p.x else p.x + gap)
            self.facing = "right" if p.x > self.x else "left"
            self.pose = "crouch" if p.height_px * p.scale < 75 else "stand"
            if self.emotion == "neutral":
                self.emotion = "happy"
            return True
        self.x = self._clamp_x(p.x)
        if m in SIT_MODES:
            self.pose = "sit"
            self.using = (p.name, "sit")
            self.facing = p.facing
        elif m in LIE_MODES:
            self._set_pose("sleep" if m == "sleep" else "lie")
            self.using = (p.name, "sleep" if m == "sleep" else "lie")
            self.facing = p.facing
        else:                                    # stand_on
            self.using = (p.name, "stand_on")
        return True

    def do_getup(self) -> None:
        self._release()
        self._set_pose("stand")

    def do_drop(self) -> None:
        if self.holding:
            self.holding = None
            self._ensure_standing()
            self._set_pose("stand")             # (the client does this even while sitting - the figure then floats!)
        if self.covered_by:
            self.covered_by = None

    def do_pose(self, pose: str) -> bool:
        if self.using and pose in ("stand", "standing"):
            self._release()
        if not self.using and pose in ("sit", "sitting"):
            self._set_pose("sit_floor")
        else:
            self._set_pose(pose)
        return True

    def do_emote(self, emotion: str) -> None:
        self.emotion = emotion

    def do_wear(self, slot: str, style: str, c1: Optional[str] = None) -> None:
        old = self.wearing.get(slot, (style, "#ffffff"))
        self.wearing[slot] = (style, c1 if c1 and c1.startswith("#") and len(c1) == 7 else old[1])
        if style == "none":
            self.wearing.pop(slot, None)

    def define_prop(self, info: PropInfo) -> bool:
        """``PROP … END``: a prop with the same name is replaced. Returns False when the client would drop it."""
        old = self.props.get(info.name)
        if old is not None:
            if self.holding == info.name:
                self.holding = None
            if self.covered_by == info.name:
                self.covered_by = None
            if self.using and self.using[0] == info.name:
                self._release()
                self._ensure_standing()
            self.props[info.name] = info
            return True
        if len(self.props) >= MAX_PROPS:
            return False
        self.props[info.name] = info
        return True

    def do_remove(self, name: str) -> None:
        if name.lower() == "all":
            self._release()
            self.holding = None
            self.covered_by = None
            self.props.clear()
            self._ensure_standing()
            return
        n = norm_name(name)
        if n in self.props:
            if self.using and self.using[0] == n:
                self._release()
                self._ensure_standing()
            if self.holding == n:
                self.holding = None
            if self.covered_by == n:
                self.covered_by = None
            del self.props[n]

    def do_place(self, name: str, target: str, scale: float = 0.0) -> None:
        p = self.prop(name)
        if p is None:
            return
        x = self.resolve_x(target) if target else None
        if x is not None:
            p.x = x
        if scale > 0:
            p.scale = scale
