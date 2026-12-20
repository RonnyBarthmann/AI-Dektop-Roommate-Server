"""Activities that change the NPC's state: sleeping, napping, sulking."""
from __future__ import annotations

from .activity import activity
from .helpers import seat


def _bedroom(c):
    bed = c.get("bed") or c.ensure("bed")
    blanket = c.get("blanket") or (c.ensure("blanket") if bed else None)
    return bed, blanket


def _lights_out(c) -> None:
    if c.get("lamp"):
        c.restyle("lamp", "off")
    if c.get("window"):
        c.restyle("window", "night")


def _lights_on(c) -> None:
    if c.get("lamp"):
        c.restyle("lamp", "on")
    if c.get("window"):
        c.restyle("window", "day")


@activity("night_sleep", kind="sleep", base=8.0, cooldown=1500, max_energy=0.6, periods=("late", "night", "early"),
          props=("bed", "blanket"), cost=2)
def night_sleep(c):
    c.s.release_all()
    bed, blanket = _bedroom(c)
    if not bed:
        return
    c.say("sleep.goodnight", 1.0)
    c.outfit("pyjamas")
    _lights_out(c)
    c.s.wear("glasses", "none")
    c.s.walk(bed.name)
    c.s.lie_on(bed.name, sleep=True)
    if blanket:
        c.s.cover(blanket.name)
    c.mind.sleeping = True
    yield c.dwell(40, 80)
    beats = 0
    while beats < 70:
        beats += 1
        woke = c.mind.energy >= 0.95 or (c.mind.energy >= 0.7 and c.period in ("morning", "noon") and beats > 4)
        if woke:
            break
        if c.chance(0.5):
            c.say("sleep.zzz", 1.0) if c.chance(0.6) else c.think("sleep.dream", 1.0)
        yield c.dwell(50, 110)
    c.mind.sleeping = False
    c.s.emote("sleepy")
    c.say_now("wake.up")
    c.s.anim("yawn")
    c.s.release_all()
    c.s.anim("stretch")
    c.outfit("day")
    _lights_on(c)
    c.s.emote("happy")


@activity("nap", kind="sleep", base=2.0, cooldown=1800, max_energy=0.55, min_energy=0.0,
          periods=("morning", "noon", "afternoon", "evening"), props=("bed", "blanket"), cost=2)
def nap(c):
    c.s.release_all()
    bed, blanket = _bedroom(c)
    if not bed:
        return
    c.start("nap", 1.0)
    c.s.walk(bed.name)
    c.s.lie_on(bed.name, sleep=True)
    if blanket:
        c.s.cover(blanket.name)
    c.mind.sleeping = True
    yield c.dwell(35, 60)
    for _ in range(c.rng.randint(1, 3)):
        c.say("sleep.zzz", 0.8)
        yield c.dwell(40, 70)
    c.mind.sleeping = False
    c.s.emote("sleepy")
    c.say_now("wake.up")
    c.s.release_all()
    c.s.anim("yawn")
    c.s.emote("happy")
    c.end("nap", 0.7)


@activity("sulk", kind="sulk", base=0.0, cooldown=60, needs=lambda c: False)
def sulk(c):
    """Only started by the reactions (too many pokes / insults)."""
    c.s.release_all()
    c.mind.sulking = True
    c.s.walk(round(c.other_x(25)))
    c.s.emote("angry")
    c.say_now("sulk.start")
    c.s.pose("sad")
    c.s.look("down")
    yield c.dwell(25, 40)
    beats = 0
    while beats < 8 and (c.mind.annoyance > 0.15 or beats < 2):
        beats += 1
        c.say("sulk.mid", 0.8)
        yield c.dwell(30, 50)
    c.mind.sulking = False
    c.s.look("none")
    c.s.pose("stand")
    c.s.emote("neutral")
    c.say_now("sulk.end")
