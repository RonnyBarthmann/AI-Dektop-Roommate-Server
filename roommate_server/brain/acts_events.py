"""Random events of the client ("random event: a butterfly flutters in ..."): short scenes with a surprise."""
from __future__ import annotations

from .activity import event
from .helpers import pick_hold, tidy_hands


def _start(c, eid, p=1.0):
    c.say(f"event.{eid}.start", p)


def _end(c, eid, p=0.9):
    c.say(f"event.{eid}.end", p)


@event("flower")
def flower(c):
    c.s.release_all()
    n = len(c.all_of("flower"))
    fl = c.ensure("flower", c.rng.choice(["red", "yellow", "blue", "pink"]), new=n < 3, announce=False)
    if not fl:
        return
    c.s.emote("surprised")
    _start(c, "flower")
    c.s.look_at(fl.name)
    yield c.dwell(10, 16)
    c.s.emote("love")
    _end(c, "flower")


@event("butterfly")
def butterfly(c):
    c.s.release_all()
    bf = c.ensure("butterfly", c.rng.choice(["", "blue", "orange"]), announce=False)
    if not bf:
        return
    c.s.emote("surprised")
    _start(c, "butterfly")
    c.s.look(bf.name)
    c.s.walk(bf.name)
    c.s.pose("crouch")
    yield c.dwell(12, 20)
    c.s.pose("stand")
    c.s.remove(bf.name)
    c.s.look("up")
    c.s.emote("happy")
    _end(c, "butterfly")


@event("rain")
def rain(c):
    c.s.release_all()
    win = c.ensure("window", "rain", announce=False)
    if not win:
        return
    if win.name and c.w.prop(win.name):
        c.restyle("window", "rain")
    c.s.emote("happy")
    _start(c, "rain")
    c.s.look_at(win.name)
    yield c.dwell(18, 30)
    c.say("event.rain.end", 0.7)
    yield c.dwell(12, 20)
    c.restyle("window", "day")
    c.s.look("none")


@event("parcel")
def parcel(c):
    c.s.release_all()
    box = c.ensure("parcel", at=88, announce=False)
    if not box:
        return
    c.s.emote("surprised")
    _start(c, "parcel")
    c.s.walk(box.name, run=True)
    yield c.dwell(7, 10)
    c.restyle("parcel", "open")
    c.s.anim("cheer")
    kind = c.rng.choice(["book", "ball", "teapot", "cookies", "walkman"])
    gift = c.ensure(kind, announce=False, prefer=c.w.x)
    if gift:
        c.s.walk(gift.name)
        c.s.hold(gift.name)
    yield c.dwell(7, 10)
    _end(c, "parcel")
    tidy_hands(c)


@event("music")
def music(c):
    c.s.release_all()
    c.s.look("left" if c.w.x < 50 else "right")
    c.s.emote("surprised")
    _start(c, "music")
    c.s.anim("nod", 2)
    yield c.dwell(7, 10)
    c.s.emote("happy")
    c.s.anim("dance", 2)
    c.s.anim("spin")
    yield c.dwell(7, 10)
    c.s.look("none")
    _end(c, "music")


@event("ball")
def ball(c):
    c.s.release_all()
    b = c.ensure("ball", at=90, announce=False)
    if not b:
        return
    c.s.emote("surprised")
    _start(c, "ball")
    c.s.walk(b.name, run=True)
    c.s.hold(b.name)
    c.s.emote("happy")
    c.s.jump()
    yield c.dwell(6, 9)
    c.s.drop()
    c.s.anim("laugh")
    _end(c, "ball")


@event("cookies")
def cookies(c):
    c.s.release_all()
    c.s.emote("love")
    _start(c, "cookies")
    ck = pick_hold(c, "cookies")
    yield c.dwell(8, 12)
    if ck:
        c.s.drop()
        c.s.remove(ck.name)
    c.s.emote("blush" if c.chance(0.3) else "happy")
    _end(c, "cookies")


@event("dark")
def dark(c):
    c.s.release_all()
    lamp = c.ensure("lamp", "on", announce=False)
    if lamp:
        c.restyle("lamp", "on")
    if c.get("window"):
        c.restyle("window", "night")
    c.s.emote("happy")
    _start(c, "dark")
    if lamp:
        c.s.look_at(lamp.name)
    c.s.pose("sit_floor")
    yield c.dwell(18, 30)
    c.s.pose("stand")
    _end(c, "dark")
    yield c.dwell(8, 12)
    if c.get("window"):
        c.restyle("window", "day")


@event("book")
def book(c):
    c.s.release_all()
    b = c.ensure("book", c.rng.choice(["red", "green", "blue"]), announce=False)
    if not b:
        return
    c.s.emote("surprised")
    _start(c, "book")
    c.s.walk(b.name)
    c.s.hold(b.name)
    c.s.emote("happy")
    yield c.dwell(14, 22)
    tidy_hands(c)
    _end(c, "book")


@event("rainbow")
def rainbow(c):
    c.s.release_all()
    rb = c.ensure("rainbow", announce=False)
    c.s.emote("surprised")
    _start(c, "rainbow")
    c.s.look("up")
    c.s.pose("arms_up")
    yield c.dwell(14, 22)
    c.s.pose("stand")
    c.s.emote("love")
    _end(c, "rainbow")
    c.s.look("none")


@event("mushroom")
def mushroom(c):
    c.s.release_all()
    m = c.ensure("mushroom", announce=False, new=len(c.all_of("mushroom")) < 2)
    if not m:
        return
    c.s.emote("surprised")
    _start(c, "mushroom")
    c.s.look_at(m.name)
    yield c.dwell(10, 16)
    c.s.emote("wink")
    _end(c, "mushroom")


@event("silly")
def silly(c):
    c.s.release_all()
    c.s.emote("laugh")
    _start(c, "silly")
    c.s.anim("dance", 2)
    c.s.jump()
    yield c.dwell(7, 10)
    c.s.anim("spin")
    c.s.anim("laugh")
    _end(c, "silly")
