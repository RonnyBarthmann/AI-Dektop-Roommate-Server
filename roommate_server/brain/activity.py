"""Activity registry.

An *activity* is a generator function ``def my_activity(c): ... yield`` that receives a :class:`~.ctx.Ctx`.
Everything it does before the first ``yield`` becomes the first reply, everything between two ``yield``s the next one
("beat"). ``yield`` alone = short pause before the next beat (5-9 s); ``yield c.dwell(20, 40)`` = a long pause
(she is reading, sleeping, painting ...). When the generator ends, the NPC rests for a while and picks the next one.
Activities compose: ``yield from other_activity(c)``.

A user event closes the generator (interruption) - nothing more is sent from it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, Optional, Tuple

from ..world_model import MAX_PROPS


@dataclass
class Act:
    id: str
    fn: Callable
    kind: str = "calm"                    # calm | active | social | sleep
    base: float = 1.0
    cooldown: float = 300.0               # seconds before she does it again
    periods: Optional[Tuple[str, ...]] = None
    min_energy: float = 0.0
    max_energy: float = 1.01
    props: Tuple[str, ...] = ()           # kinds she uses (built when missing)
    cost: int = 0                         # how many props it may add to the room
    needs: Optional[Callable] = None      # extra precondition (c) -> bool

    def score(self, c, now: float, last_done: Dict[str, float], unused_kinds: set) -> float:
        if self.periods and c.period not in self.periods:
            return 0.0
        e = c.mind.energy
        if not (self.min_energy <= e <= self.max_energy):
            return 0.0
        since = now - last_done.get(self.id, -1e9)
        if since < self.cooldown:
            return 0.0
        if self.needs and not self.needs(c):
            return 0.0
        w = self.base * min(2.0, 0.6 + since / (self.cooldown * 4.0 + 60.0))
        if self.kind == "calm":
            w *= 1.5 if e < 0.5 else 1.0
        elif self.kind == "active":
            w *= 0.35 + 1.1 * e
        elif self.kind == "social":
            w *= 0.7 + 0.6 * c.mind.mood
        missing = [k for k in self.props if not c.get(k)]
        if self.props:
            w *= 1.4 if not missing else max(0.35, 1.0 - 0.18 * len(missing))
        if len(c.w.props) + min(len(missing), self.cost or len(missing)) > MAX_PROPS - 2:
            w *= 0.2
        if unused_kinds & set(self.props):
            w *= 3.0
        return w


ACTIVITIES: Dict[str, Act] = {}


def activity(id: str, kind: str = "calm", base: float = 1.0, cooldown: float = 300.0,
             periods: Optional[Tuple[str, ...]] = None, min_energy: float = 0.0, max_energy: float = 1.01,
             props: Tuple[str, ...] = (), cost: int = 0, needs: Optional[Callable] = None):
    def deco(fn: Callable) -> Callable:
        if id in ACTIVITIES:
            raise ValueError(f"activity '{id}' registered twice")
        ACTIVITIES[id] = Act(id=id, fn=fn, kind=kind, base=base, cooldown=cooldown, periods=periods,
                             min_energy=min_energy, max_energy=max_energy, props=tuple(props), cost=cost, needs=needs)
        return fn
    return deco


# random events of the client ("random event: <text>") - same generator protocol, picked by keyword, never scored
EVENTS: Dict[str, Callable] = {}

# keyword (lower case, in the order of testing) -> event id; texts come from k_events in the client
EVENT_KEYWORDS = (
    ("rainbow", "rainbow"), ("regenbogen", "rainbow"), ("rain", "rain"), ("regen", "rain"),
    ("butterfl", "butterfly"), ("schmetterl", "butterfly"), ("parcel", "parcel"), ("paket", "parcel"),
    ("music", "music"), ("musik", "music"), ("cookie", "cookies"), ("keks", "cookies"),
    ("dark", "dark"), ("dunkel", "dark"), ("cosy", "dark"), ("mushroom", "mushroom"), ("pilz", "mushroom"),
    ("book", "book"), ("buch", "book"), ("ball", "ball"), ("flower", "flower"), ("blume", "flower"),
    ("bored", "silly"), ("silly", "silly"), ("langweil", "silly"),
)


def event(id: str):
    def deco(fn: Callable) -> Callable:
        EVENTS[id] = fn
        return fn
    return deco


def event_id_for(text: str) -> Optional[str]:
    t = text.lower()
    for kw, eid in EVENT_KEYWORDS:
        if kw in t:
            return eid
    return None


# idle "IDEA:" texts of the client -> activity id that fits (bias for the choice, not a command)
IDEA_KEYWORDS = (
    ("window", "look_out_window"), ("headphones", "listen_music"), ("walkman", "listen_music"),
    ("easel", "paint_picture"), ("radio", "dance_radio"), ("ball", "play_ball"), ("fish tank", "watch_fish"),
    ("bookshelf", "read_book"), ("campfire", "campfire"), ("tea break", "tea_break"), ("tv", "watch_tv"),
    ("guitar", "play_guitar"), ("clothes", "fashion_show"), ("nap", "nap"), ("rearrange", "rearrange"),
    ("stretching", "exercise"), ("cat basket", "visit_cat"), ("flower bed", "admire_flowers"),
    ("tiny garden", "admire_flowers"), ("table and a chair", "read_book"),
)


def idea_activity(text: str) -> Optional[str]:
    t = text.lower()
    for kw, aid in IDEA_KEYWORDS:
        if kw in t:
            return aid
    return None
