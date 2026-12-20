"""Builds the command lines of one reply ("beat") and keeps the virtual world in sync.

Every method both appends the command text *and* advances ``self.w`` (a copy of the client's world), so later helpers can
decide what is still necessary: ``stand_up()`` only emits ``GETUP`` when the figure really sits, ``hold("book")`` does
nothing when the book is already in the hand, and so on. Commands that the client would reject (unknown prop, unknown
pose, ...) are never emitted.
"""
from __future__ import annotations

import re
from typing import List, Optional, Union

from .props.base import BuiltProp
from .vocab import INTERNAL_POSES, Vocab
from .world_model import PropInfo, STANDABLE_FROM, WorldState, norm_name

SAY_SOFT_MAX = 100          # what the system prompt asks for
SAY_HARD_MAX = 140          # we never exceed this (the client cuts at 400)

# rough durations in seconds, only used for planning (the client decides the real timing)
ANIM_SECONDS = {"wave": 2.5, "dance": 4.0, "stretch": 2.5, "yawn": 2.5, "clap": 2.0, "nod": 1.5, "shake_head": 1.5,
                "laugh": 2.5, "bow_down": 2.0, "jump": 1.2, "spin": 1.5, "cheer": 2.5, "poke": 1.2}
WALK_PX_PER_S = 150.0
RUN_PX_PER_S = 300.0

_WS = re.compile(r"\s+")


def clean_line(text: str, limit: int = SAY_HARD_MAX) -> str:
    """One line of speech: no line breaks, collapsed spaces, shortened at a word boundary when too long."""
    t = _WS.sub(" ", text).strip()
    if len(t) > limit:
        cut = t[:limit]
        sp = max(cut.rfind(" "), cut.rfind(","), cut.rfind("."))
        t = (cut[:sp] if sp > limit // 2 else cut).rstrip(" ,;") + "..."
    return t


def _num(v: float) -> str:
    return f"{v:g}"


class Script:
    def __init__(self, world: WorldState, vocab: Vocab, screen_w: Optional[int] = None):
        self.w: WorldState = world.clone()
        if screen_w:
            self.w.screen_w = screen_w
        self.vocab = vocab
        self.lines: List[str] = []
        self.t = 0.0                    # estimated time of the blocking command timeline (seconds)
        self.bubble_end = 0.0
        self.wake_s: Optional[int] = None
        self.said = 0

    # ------------------------------------------------------------------------------------------------------
    # output
    # ------------------------------------------------------------------------------------------------------
    @property
    def duration(self) -> float:
        """Estimated seconds until the client is idle again (all blocking commands + the last speech bubble)."""
        return max(self.t, self.bubble_end)

    def empty(self) -> bool:
        return not self.lines

    def text(self) -> str:
        lines = list(self.lines)
        if self.wake_s is not None:
            lines.append(f"WAKE {self.wake_s}")
        return "\n".join(lines) + ("\n" if lines else "")

    def _add(self, line: str) -> None:
        self.lines.append(line)

    # ------------------------------------------------------------------------------------------------------
    # speech and face
    # ------------------------------------------------------------------------------------------------------
    def _bubble(self, kw: str, text: str) -> None:
        t = clean_line(text)
        if not t:
            return
        self._add(f"{kw} {t}")
        self.t = max(self.t, self.bubble_end)               # a new bubble waits for the old one
        self.bubble_end = self.t + min(14.0, max(2.5, 2.0 + 0.06 * len(t)))
        self.said += 1 if kw == "SAY" else 0

    def say(self, text: str) -> None:
        self._bubble("SAY", text)

    def think(self, text: str) -> None:
        self._bubble("THINK", text)

    def emote(self, name: str) -> None:
        if name not in self.vocab.emotions:
            return
        self._add(f"EMOTE {name}")
        self.w.do_emote(name)

    def pose(self, name: str) -> None:
        if name not in self.vocab.poses or name in INTERNAL_POSES:
            return
        self._add(f"POSE {name}")
        self.w.do_pose(name)

    def look(self, target: str = "mouse") -> None:
        """mouse | none | up | down | <prop> | <x%> <y%>"""
        if target.split()[0] not in ("mouse", "none", "up", "down") and not re.match(r"^-?\d", target):
            if not self.w.has(target):
                return
        self._add(f"LOOK {target}")

    def face(self, target: str) -> None:
        if target not in ("left", "right", "mouse") and not self.w.has(target):
            return
        self._add(f"FACE {target}")
        if target in ("left", "right"):
            self.w.facing = target
        elif self.w.prop(target):
            self.w.facing = "right" if self.w.props[norm_name(target)].x > self.w.x else "left"

    # ------------------------------------------------------------------------------------------------------
    # blocking actions
    # ------------------------------------------------------------------------------------------------------
    def anim(self, name: str, times: int = 1) -> None:
        a = self.vocab.anim(name)
        if a is None:
            return
        self._add(f"ANIM {a}" + (f" {times}" if times > 1 else ""))
        self.t += ANIM_SECONDS.get(a, 2.5) * max(1, times)

    def jump(self) -> None:
        self._add("JUMP")
        self.t += 1.5

    def wait(self, seconds: float) -> None:
        s = max(0.0, min(30.0, seconds))
        if s <= 0:
            return
        self._add(f"WAIT {_num(round(s, 1))}")
        self.t += s

    def _walk_time(self, x_before: float, run: bool = False) -> float:
        px = abs(self.w.x - x_before) / 100.0 * self.w.screen_w
        return px / (RUN_PX_PER_S if run else WALK_PX_PER_S) + 0.2

    def walk(self, target: Union[str, float], run: bool = False) -> bool:
        tgt = _num(round(target)) if isinstance(target, (int, float)) else str(target)
        x0 = self.w.x
        if not self.w.do_walk(tgt):
            return False
        self._add(f"WALK {tgt}" + (" run" if run else ""))
        self.t += self._walk_time(x0, run) if tgt.lower() not in ("mouse", "cursor", "user") else 3.0
        return True

    def use(self, prop: str, mode: str) -> bool:
        if self.w.prop(prop) is None:
            return False
        x0 = self.w.x
        if not self.w.do_use(prop, mode):
            return False
        self._add(f"USE {norm_name(prop)} {mode}")
        if mode in ("hold", "cover"):
            self.t += 0.1
        else:
            self.t += self._walk_time(x0) + (0.8 if mode not in ("look",) else 0.1)
        return True

    # ------------------------------------------------------------------------------------------------------
    # instant state changes
    # ------------------------------------------------------------------------------------------------------
    def getup(self) -> None:
        self._add("GETUP")
        self.w.do_getup()

    def drop(self) -> None:
        self._add("DROP")
        self.w.do_drop()

    def wear(self, slot: str, style: str, color: Optional[str] = None, color2: Optional[str] = None) -> None:
        if not self.vocab.has_style(slot, style):
            return
        cur = self.w.wearing.get(slot)
        if (cur is None and style == "none") or (cur and cur[0] == style and (not color or cur[1] == color)):
            return
        args = [slot, style] + ([color] if color else []) + ([color2] if color and color2 else [])
        self._add("WEAR " + " ".join(args))
        self.w.do_wear(slot, style, color)

    def color(self, slot: str, color: str, color2: Optional[str] = None) -> None:
        self._add(f"COLOR {slot} {color}" + (f" {color2}" if color2 else ""))

    def wake(self, seconds: float) -> None:
        """Ask the client to wake us after ``seconds`` (5..3600). Only the last call counts."""
        self.wake_s = int(max(5, min(3600, round(seconds))))

    # ------------------------------------------------------------------------------------------------------
    # props
    # ------------------------------------------------------------------------------------------------------
    def define(self, built: BuiltProp, at: float, scale: Optional[float] = None) -> bool:
        sc = built.scale if scale is None else scale
        info = PropInfo(name=built.name, x=at, anchors=built.anchors, never_used=True, kind=built.kind,
                        width_px=built.width_px * sc, height_px=built.height_px * sc, scale=sc, facing=built.facing)
        if not self.w.define_prop(info):
            return False
        self.lines.extend(built.dsl(at=round(at), scale=sc).splitlines())
        self.t += 0.2
        return True

    def place(self, prop: str, x: Union[str, float], scale: float = 0.0) -> None:
        if self.w.prop(prop) is None:
            return
        tgt = _num(round(x)) if isinstance(x, (int, float)) else str(x)
        self._add(f"PLACE {norm_name(prop)} {tgt}" + (f" {_num(scale)}" if scale else ""))
        self.w.do_place(prop, tgt, scale)

    def remove(self, prop: str) -> None:
        if prop != "all" and self.w.prop(prop) is None:
            return
        self._add(f"REMOVE {norm_name(prop) if prop != 'all' else 'all'}")
        self.w.do_remove(prop)

    # ------------------------------------------------------------------------------------------------------
    # idempotent transitions
    # ------------------------------------------------------------------------------------------------------
    def stand_up(self) -> None:
        """Release from furniture and stand (no-op when already standing)."""
        if self.w.using:
            self.getup()
        elif self.w.pose in STANDABLE_FROM:
            self.pose("stand")

    def release_all(self) -> None:
        """Uncover, get up and drop what is held - in the order that never leaves the figure in a broken pose."""
        if self.w.covered_by and not self.w.holding:
            self.drop()                                     # DROP also throws off the blanket
        if self.w.using:
            self.getup()
        if self.w.holding or self.w.covered_by:
            self.drop()
        elif self.w.pose in STANDABLE_FROM:
            self.pose("stand")

    def sit_on(self, prop: str) -> bool:
        if self.w.using == (norm_name(prop), "sit"):
            return True
        return self.use(prop, "sit")

    def lie_on(self, prop: str, sleep: bool = False) -> bool:
        mode = "sleep" if sleep else "lie"
        if self.w.using == (norm_name(prop), mode):
            return True
        return self.use(prop, mode)

    def hold(self, prop: str) -> bool:
        if self.w.holding == norm_name(prop):
            return True
        return self.use(prop, "hold")

    def cover(self, prop: str) -> bool:
        if self.w.covered_by == norm_name(prop):
            return True
        return self.use(prop, "cover")

    def look_at(self, prop: str) -> bool:
        return self.use(prop, "look")
