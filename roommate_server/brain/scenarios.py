"""Start scenarios: what the NPC does when the roommate (re)connects.

A scenario is data (props to set up beat by beat, an outfit, the activities that follow) plus one generic runner, so a
new one is only a few lines. Dialogue lives in ``content/<lang>/*.lines`` (``scenario.<id>.intro|mid|outro``).
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .activity import ACTIVITIES
from .helpers import seat
from .mind import GREET_KEY

Step = Sequence[Tuple[str, str]]          # props (kind, variant) built in one beat


@dataclass
class Scenario:
    id: str
    title: str                            # human readable (for --list-scenarios)
    desc: str
    steps: List[Step]
    then: List[str] = field(default_factory=list)        # activities that follow the set-up
    outfit: Optional[str] = None
    weight: Callable = lambda period, weekend, nprops: 1.0      # (period, is_weekend, props in room) -> weight
    energy: Optional[float] = None
    mood: Optional[float] = None


def _w(**by_period):
    """weight helper: _w(evening=4, night=0, default=1)"""
    d = by_period.pop("default", 1.0)
    weekend = by_period.pop("weekend", 1.0)
    empty = by_period.pop("empty", 1.0)

    def f(period, is_weekend, nprops):
        v = by_period.get(period, d)
        return v * (weekend if is_weekend else 1.0) * (empty if nprops == 0 else 1.0)
    return f


SCENARIOS: Dict[str, Scenario] = {s.id: s for s in [
    Scenario("einzug", "Moving in", "Empty room: she furnishes it piece by piece (bed, chair, table, lamp, plant).",
             steps=[[("window", "{day}"), ("rug", "")], [("chair", "")], [("table", ""), ("book", "red")],
                    [("bed", ""), ("blanket", "")], [("lamp", "on"), ("plant", "")]],
             then=["read_book"], outfit="day", weight=_w(default=1.0, empty=6.0, night=0.0, late=0.0)),
    Scenario("abend", "Cosy evening", "Sofa, TV, lamp and a blanket - she watches a show and gets sleepy.",
             steps=[[("window", "sunset"), ("sofa", "")], [("tv", "")], [("lamp", "on"), ("blanket", "")]],
             then=["watch_tv"], outfit="cozy", weight=_w(evening=6.0, late=2.0, night=0.0, early=0.0, morning=0.3)),
    Scenario("garten", "Little garden", "Flower bed, flowers, mushroom, snail and a watering can: she tends her garden.",
             steps=[[("flowerbed", ""), ("wateringcan", "")], [("flower", "red"), ("flower", "yellow")],
                    [("mushroom", ""), ("snail", "")]],
             then=["water_flowers", "admire_flowers"], outfit="garden",
             weight=_w(morning=4.0, noon=3.0, afternoon=3.0, night=0.0, late=0.0, evening=0.8)),
    Scenario("musik", "Music hour", "Radio, guitar and a poster on the wall - dancing and playing.",
             steps=[[("poster", ""), ("radio", "")], [("guitar", "")], [("walkman", "")]],
             then=["dance_radio", "play_guitar"], outfit="day", weight=_w(afternoon=2.5, evening=2.0, night=0.0, late=0.0)),
    Scenario("kreativ", "Creative afternoon", "Easel, bookshelf and a table: she paints and reads.",
             steps=[[("easel", "sketch"), ("lamp", "on")], [("bookshelf", ""), ("book", "blue")], [("table", ""), ("chair", "")]],
             then=["paint_picture"], outfit="day", weight=_w(noon=2.0, afternoon=3.0, morning=1.5, night=0.0, late=0.0)),
    Scenario("regen", "Rainy day", "It rains: window, tea, a warm chair and a book.",
             steps=[[("window", "rain")], [("chair", ""), ("lamp", "on")], [("teapot", ""), ("cup", "")]],
             then=["tea_break", "read_book"], outfit="cozy", weight=_w(default=1.0, night=0.0, late=0.0)),
    Scenario("faulenzer", "Lazy day", "Sofa, blanket, cookies, TV - doing as little as possible.",
             steps=[[("sofa", ""), ("blanket", "")], [("tv", ""), ("cookies", "")], [("fridge", "")]],
             then=["eat_cookies", "nap"], outfit="pyjamas", weight=_w(default=1.0, weekend=3.0, night=0.0, late=0.2)),
    Scenario("haustiere", "Pets", "Cat basket, fish tank and a plant: she looks after her little zoo.",
             steps=[[("catbasket", "")], [("fishtank", ""), ("plant", "")], [("ball", "")]],
             then=["visit_cat", "watch_fish"], outfit="day", weight=_w(default=1.0, night=0.0, late=0.0)),
    Scenario("sport", "Workout", "Mat, ball and sportswear: gymnastics and games.",
             steps=[[("rug", "")], [("ball", ""), ("wateringcan", "")]],
             then=["exercise", "play_ball"], outfit="sport", energy=0.9,
             weight=_w(early=3.0, morning=4.0, noon=1.5, afternoon=1.5, evening=0.6, night=0.0, late=0.0)),
    Scenario("nacht", "Late night", "Dark room, lamp, bed - she is sleepy and goes to bed.",
             steps=[[("window", "night"), ("bed", ""), ("blanket", "")], [("lamp", "on")]],
             then=["night_sleep"], outfit="pyjamas", energy=0.3,
             weight=_w(night=8.0, late=8.0, early=4.0, default=0.0)),
]}

# the beat count of the longest set-up is small on purpose: the *first* reply must follow the start quickly


def describe_all() -> List[Tuple[str, str]]:
    return [(s.id, f"{s.title} - {s.desc}") for s in SCENARIOS.values()]


def choose(rng, period: str, now: float, nprops: int, forced: Optional[str] = None) -> Scenario:
    if forced and forced in SCENARIOS:
        return SCENARIOS[forced]
    weekend = _dt.datetime.fromtimestamp(now).weekday() >= 5
    items = [(s, s.weight(period, weekend, nprops)) for s in SCENARIOS.values()]
    total = sum(w for _, w in items)
    if total <= 0:
        return SCENARIOS["einzug"]
    r = rng.uniform(0, total)
    for s, w in items:
        r -= w
        if r <= 0 and w > 0:
            return s
    return items[0][0]


def run(c, sc: Scenario, greet: bool = True):
    """The generator of one scenario (see ``activity.py`` for the protocol)."""
    c.s.release_all()
    if sc.energy is not None:
        c.mind.energy = min(c.mind.energy, sc.energy) if sc.energy < 0.5 else max(c.mind.energy, sc.energy)
    day = "sunset" if c.period in ("evening", "early") else ("night" if c.period in ("night", "late") else "day")
    c.s.emote("happy")
    if greet:
        c.say_now(f"greet.{GREET_KEY.get(c.period, 'noon')}")
        c.s.anim("wave")
    c.say_now(f"scenario.{sc.id}.intro")
    if sc.outfit:
        c.outfit(sc.outfit)
        c.say(f"outfit.{sc.outfit}", 0.5)
    yield c.dwell(5, 8)
    for i, step in enumerate(sc.steps):
        built = []
        for kind, variant in step:
            variant = day if variant == "{day}" else variant
            if c.get(kind) and kind not in ("flower",):
                continue
            p = c.ensure(kind, variant, announce=c.chance(0.4), new=(kind == "flower" and len(c.all_of("flower")) < 3
                                                                      and c.get("flower") is not None and False))
            if p:
                built.append(p)
        if built:
            c.s.look_at(built[0].name) if built[0].kind not in ("blanket",) else None
            if i % 2 == 1:
                c.say(f"scenario.{sc.id}.mid", 0.9)
            else:
                c.s.emote("happy")
        yield c.dwell(5, 9)
    for aid in sc.then:
        act = ACTIVITIES.get(aid)
        if act is None:
            continue
        if aid != sc.then[0]:
            c.say(f"scenario.{sc.id}.mid", 0.8)
        yield from act.fn(c)
        yield c.dwell(5, 8)
    c.say_now(f"scenario.{sc.id}.outro")
