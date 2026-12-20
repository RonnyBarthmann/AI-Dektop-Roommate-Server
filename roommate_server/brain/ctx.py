"""Everything an activity needs: speech with personality, props that appear where there is room, pauses."""
from __future__ import annotations

import random
from typing import Dict, List, Optional, Sequence, Tuple, Union

from ..config import Config
from ..content import Content
from ..props.base import BuiltProp, REGISTRY
from ..script import Script
from ..world_model import MAX_PROPS, PropInfo, WorldState, norm_name
from .layout import find_x, placement_of
from .mind import Mind, period_of

DESIGN_FIGURE_H = 238.0

# props that are never thrown out to make room
CORE_KINDS = ("bed", "chair", "sofa", "table", "window", "lamp")
# order in which the room is cleared when it is full (first = goes first)
CLEAR_ORDER = ("butterfly", "snail", "mushroom", "flower", "cookies", "parcel", "ball", "cup", "teapot", "walkman",
               "wateringcan", "book", "guitar", "rainbow", "poster", "clock", "radio", "easel", "campfire", "fishtank",
               "catbasket", "fridge", "tv", "flowerbed", "plant", "rug", "bookshelf", "bench")


class Ctx:
    """One beat of the brain: a fresh Script plus helpers. Activities keep one Ctx across beats and call ``c.next()``."""

    def __init__(self, brain, world: WorldState, now: float):
        self.brain = brain
        self.cfg: Config = brain.cfg
        self.rng: random.Random = brain.rng
        self.content: Content = brain.content
        self.mind: Mind = brain.mind
        self.now = now
        self.period = brain.period(now)
        self.vocab = brain.vocab
        self.figure_h = brain.figure_h
        self.scale = max(0.3, min(3.0, self.figure_h / DESIGN_FIGURE_H))
        self.s = Script(world, self.vocab, brain.screen_w)
        self.silent = False            # suppress optional speech (used while the user asked for quiet)
        self.pause = 0.0               # filled by yield c.dwell()

    # ------------------------------------------------------------------------------------------------------
    @property
    def w(self) -> WorldState:
        return self.s.w

    def begin_beat(self, world: WorldState, now: float) -> None:
        """Start a new reply: new Script from the *real* world the client reported (it is the truth)."""
        self.now = now
        self.period = self.brain.period(now)
        self.s = Script(world, self.vocab, self.brain.screen_w)
        self.pause = 0.0

    # speech ------------------------------------------------------------------------------------------------
    def chat(self, p: float = 1.0) -> bool:
        """Chattiness dice: True when she feels like talking (p scaled by config and mood)."""
        if self.silent or self.mind.quiet(self.now):
            return False
        return self.rng.random() < min(1.0, p * self.cfg.chattiness)

    def say(self, keys: Union[str, Sequence[str]], p: float = 1.0, **fmt) -> bool:
        if not self.chat(p):
            return False
        line = self.content.pick(keys, **fmt)
        if not line:
            return False
        self.s.say(line)
        return True

    def think(self, keys: Union[str, Sequence[str]], p: float = 1.0, **fmt) -> bool:
        if not self.chat(p):
            return False
        line = self.content.pick(keys, **fmt)
        if not line:
            return False
        self.s.think(line)
        return True

    def say_now(self, keys: Union[str, Sequence[str]], **fmt) -> bool:
        """Speech that must happen (answers to the user) - ignores chattiness, not the quiet mode of idle chatter."""
        line = self.content.pick(keys, **fmt)
        if not line:
            return False
        self.s.say(line)
        return True

    def emote(self, name: str) -> None:
        self.s.emote(name)

    # pauses ------------------------------------------------------------------------------------------------
    def dwell(self, lo: float, hi: Optional[float] = None) -> float:
        """Pause (seconds) before the next beat; scaled by the ``lively`` setting."""
        hi = lo if hi is None else hi
        v = self.rng.uniform(lo, hi) / max(0.25, self.cfg.lively)
        self.pause = max(5.0, v)
        return self.pause

    # props -------------------------------------------------------------------------------------------------
    def get(self, kind: str) -> Optional[PropInfo]:
        ps = self.w.of_kind(kind)
        return ps[0] if ps else None

    def all_of(self, kind: str) -> List[PropInfo]:
        return self.w.of_kind(kind)

    def has_free_slot(self, n: int = 1) -> bool:
        return len(self.w.props) + n <= MAX_PROPS

    def make_room(self, n: int = 1, keep: Sequence[str] = ()) -> None:
        """Remove the least important props until ``n`` more fit."""
        guard = 0
        while len(self.w.props) + n > MAX_PROPS and guard < 30:
            guard += 1
            victim = None
            for kind in CLEAR_ORDER:
                for p in self.w.of_kind(kind):
                    if p.name not in keep and kind not in keep and self.w.holding != p.name:
                        victim = p
                        break
                if victim:
                    break
            if victim is None:                         # foreign props only: drop the first one
                victim = next((p for p in self.w.props.values() if p.name not in keep), None)
            if victim is None:
                return
            self.s.remove(victim.name)

    def tidy_one(self) -> bool:
        """Remove one low-value prop (when the room is crowded)."""
        before = len(self.w.props)
        self.make_room(MAX_PROPS - before + 1) if before < MAX_PROPS else None
        for kind in CLEAR_ORDER[:12]:
            for p in self.w.of_kind(kind):
                if self.w.holding != p.name and not (self.w.using and self.w.using[0] == p.name):
                    self.s.remove(p.name)
                    return True
        return False

    def ensure(self, kind: str, variant: str = "", at: Optional[float] = None, prefer: Optional[float] = None,
               near: Optional[float] = None, facing: Optional[str] = None, announce: bool = True,
               new: bool = False, scale: Optional[float] = None) -> Optional[PropInfo]:
        """Return the prop of ``kind``; build it first when there is none (or ``new=True`` for another copy)."""
        d = REGISTRY.get(kind)
        if d is None:
            return None
        existing = self.all_of(kind)
        if existing and not new and d.unique:
            return existing[0]
        if existing and not new and not d.unique:
            return existing[0]
        self.make_room(1, keep=(kind,))
        if not self.has_free_slot():
            return None
        name = kind
        if existing:
            i = 2
            while self.w.has(f"{kind}{i}"):
                i += 1
            name = f"{kind}{i}"
        sc = self.scale if scale is None else scale
        fc = facing
        if fc is None:
            fc = self.rng.choice(["left", "right"])
        built = d.build(name=name, facing=fc, variant=variant, scale=sc)
        x = at if at is not None else find_x(self.w, self.rng, built.width_px * sc, d.placement, d.gap_px, prefer, near)
        if announce and self.chat(0.55):
            self.say_build(kind)
        if not self.s.define(built, x, sc):
            return None
        p = self.w.prop(name)
        return p

    def say_build(self, kind: str) -> None:
        line = self.content.pick([f"build.{kind}", "build.generic"])
        if line:
            self.s.say(line)

    def restyle(self, kind: str, variant: str, name: Optional[str] = None) -> Optional[PropInfo]:
        """Redraw an existing prop (e.g. lamp on/off) at the same place. Frees her from it when she uses it."""
        p = self.w.prop(name) if name else self.get(kind)
        if p is None:
            return self.ensure(kind, variant)
        d = REGISTRY[kind]
        built = d.build(name=p.name, facing=p.facing, variant=variant, scale=p.scale)
        self.s.define(built, p.x, p.scale)
        q = self.w.prop(p.name)
        if q is not None:
            q.never_used = p.never_used
        return q

    def drop_prop(self, kind: str) -> None:
        for p in list(self.all_of(kind)):
            self.s.remove(p.name)

    # movement helpers --------------------------------------------------------------------------------------
    def go(self, target: Union[str, float], run: bool = False) -> bool:
        return self.s.walk(target, run)

    def wander_to(self, lo: float = 12.0, hi: float = 88.0) -> None:
        x = self.rng.uniform(lo, hi)
        if abs(x - self.w.x) < 8:
            x = self.w.x + (25 if self.w.x < 50 else -25)
        self.s.walk(round(max(8, min(92, x))))

    def settle(self) -> None:
        """Back to a neutral standing figure: release, drop, stand."""
        self.s.release_all()

    def free_x_near(self, prop: Optional[PropInfo], dx_px: float = 120.0) -> float:
        base = prop.x if prop else self.w.x
        d = self.w.px_to_pct(dx_px)
        x = base + (d if self.rng.random() < 0.5 else -d)
        return max(8.0, min(92.0, x))

    def other_x(self, away: float = 20.0) -> float:
        x = self.w.x + self.rng.choice((-1, 1)) * self.rng.uniform(away, away + 25)
        return max(10.0, min(90.0, x))

    # activity speech shortcuts ------------------------------------------------------------------------------
    def start(self, act: str, p: float = 0.9, **fmt) -> bool:
        return self.say(f"{act}.start", p, **fmt)

    def mid(self, act: str, p: float = 0.7, **fmt) -> bool:
        return self.say(f"{act}.mid", p, **fmt)

    def end(self, act: str, p: float = 0.8, **fmt) -> bool:
        return self.say(f"{act}.end", p, **fmt)

    def chance(self, p: float) -> bool:
        return self.rng.random() < p

    def sway(self, n: int = 2) -> None:
        """A bit of body language between lines."""
        for _ in range(n):
            self.s.anim(self.rng.choice(["nod", "stretch", "wave", "spin"]))

    # outfits -----------------------------------------------------------------------------------------------
    PALETTE = ("#d95966", "#4f86c6", "#6bbf6a", "#f2b84b", "#9b6fd1", "#f08a5d", "#3fb8af", "#e8e0d0", "#444a57",
               "#e07aa8")

    def outfit(self, oid: str) -> None:
        r = self.rng
        col = lambda: r.choice(self.PALETTE)      # noqa: E731
        s = self.s
        if oid == "pyjamas":
            s.wear("top", "longsleeve", col()); s.wear("bottom", "shorts", col()); s.wear("shoes", "none")
            s.wear("hat", "beanie", col()); s.wear("accessory", "none"); s.wear("glasses", "none")
        elif oid == "garden":
            s.wear("top", "tshirt", col()); s.wear("bottom", "jeans", "#4f6fa0"); s.wear("shoes", "boots", "#6b4a2a")
            s.wear("hat", "cap", col()); s.wear("accessory", "none")
        elif oid == "sport":
            s.wear("top", "tank", col()); s.wear("bottom", "shorts", col()); s.wear("shoes", "sneakers", col())
            s.wear("hat", "none"); s.wear("accessory", "none")
        elif oid == "cozy":
            s.wear("top", "hoodie", col()); s.wear("bottom", "jeans", "#4f6fa0"); s.wear("shoes", "none")
            s.wear("hat", "none"); s.wear("accessory", "scarf", col())
        else:                                                            # day
            s.wear("top", r.choice(["tshirt", "longsleeve", "dress"]), col())
            if self.w.wearing.get("top", ("", ""))[0] != "dress":
                s.wear("bottom", r.choice(["jeans", "skirt", "shorts"]), col())
            s.wear("shoes", "sneakers", col()); s.wear("hat", "none"); s.wear("accessory", "none")
