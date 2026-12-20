"""Activities with furniture and objects. Props are built on demand (``c.ensure``) so the room grows with her life."""
from __future__ import annotations

from .activity import activity
from .helpers import beside, go_to_prop, pick_hold, seat, tidy_hands


def _day_variant(c) -> str:
    return {"night": "night", "late": "night", "evening": "sunset", "early": "sunset"}.get(c.period, "day")


@activity("read_book", kind="calm", base=1.6, cooldown=420, props=("chair", "book"), cost=2)
def read_book(c):
    c.s.release_all()
    chair = seat(c, "chair")
    book = c.ensure("book", c.rng.choice(["red", "green", "blue"]))
    if not (chair and book):
        return
    c.s.walk(book.name)
    c.s.hold(book.name)
    c.start("read_book", 0.8)
    c.s.sit_on(chair.name)
    c.s.emote("happy")
    yield c.dwell(25, 45)
    c.mid("read_book", 0.8)
    c.s.emote("surprised" if c.chance(0.3) else "happy")
    yield c.dwell(25, 45)
    tidy_hands(c)
    c.end("read_book", 0.7)


@activity("tea_break", kind="calm", base=1.2, cooldown=600, props=("chair", "teapot", "cup"), cost=3)
def tea_break(c):
    c.s.release_all()
    chair = seat(c, "chair")
    pot = c.ensure("teapot")
    cup = c.ensure("cup")
    if not (chair and cup):
        return
    c.start("tea_break", 0.9)
    if pot:
        c.s.look_at(pot.name)
        c.s.wait(1.5)
    c.s.walk(cup.name)
    c.s.hold(cup.name)
    c.s.sit_on(chair.name)
    yield c.dwell(14, 22)
    c.mid("tea_break", 0.8)
    c.s.emote("happy")
    yield c.dwell(14, 22)
    tidy_hands(c)
    c.restyle("cup", "empty")
    c.end("tea_break", 0.8)


@activity("look_out_window", kind="calm", base=1.5, cooldown=300, props=("window",), cost=1)
def look_out_window(c):
    c.s.release_all()
    win = c.get("window") or c.ensure("window", _day_variant(c))
    if not win:
        return
    c.start("look_out_window", 0.8)
    c.s.look_at(win.name)
    yield c.dwell(18, 34)
    c.mid("look_out_window", 0.8)
    yield c.dwell(14, 28)
    c.s.look("none")
    c.end("look_out_window", 0.5)


@activity("listen_music", kind="calm", base=1.2, cooldown=700, props=("walkman",), cost=1)
def listen_music(c):
    c.s.release_all()
    wm = pick_hold(c, "walkman")
    if not wm:
        return
    old = c.w.wearing.get("accessory", ("none", ""))[0]
    c.s.wear("accessory", "headphones", c.rng.choice(c.PALETTE))
    c.start("listen_music", 0.9)
    c.s.emote("happy")
    c.sway(2)
    yield c.dwell(18, 30)
    c.mid("listen_music", 0.7)
    c.s.anim("nod", 2)
    yield c.dwell(18, 30)
    c.s.wear("accessory", old if old != "headphones" else "none", None if old == "none" else c.rng.choice(c.PALETTE))
    c.s.drop()
    c.end("listen_music", 0.7)


@activity("dance_radio", kind="active", base=1.2, cooldown=900, min_energy=0.4, props=("radio",), cost=1)
def dance_radio(c):
    c.s.release_all()
    radio = c.ensure("radio")
    if not radio:
        return
    c.restyle("radio", "on")
    c.s.walk(radio.name)
    c.s.emote("happy")
    c.start("dance_radio", 1.0)
    c.s.anim("dance", 2)
    yield c.dwell(7, 10)
    c.mid("dance_radio", 0.8)
    c.s.anim("spin")
    c.s.anim("dance", 2)
    yield c.dwell(7, 10)
    c.s.anim("cheer")
    c.restyle("radio", "")
    c.end("dance_radio", 0.8)


@activity("watch_tv", kind="calm", base=1.3, cooldown=700, props=("sofa", "tv"), cost=2, periods=("noon", "afternoon", "evening", "late"))
def watch_tv(c):
    c.s.release_all()
    sofa = seat(c, "sofa")
    if not sofa:
        return
    tv = c.get("tv") or beside(c, sofa, "tv", 60.0)
    if not tv:
        return
    c.restyle("tv", c.rng.choice(["nature", "drama", "cartoon"]))
    c.start("watch_tv", 0.9)
    c.s.sit_on(sofa.name)
    c.s.look(tv.name)
    c.s.emote("happy")
    yield c.dwell(20, 35)
    c.mid("watch_tv", 0.8)
    c.restyle("tv", c.rng.choice(["nature", "drama", "cartoon"]))
    # restyling a prop does not throw her off the sofa (it is another prop) - she keeps sitting
    yield c.dwell(20, 35)
    c.restyle("tv", "static")
    c.s.getup()
    c.s.look("none")
    c.end("watch_tv", 0.7)


@activity("watch_fish", kind="calm", base=1.1, cooldown=500, props=("fishtank",), cost=1)
def watch_fish(c):
    c.s.release_all()
    tank = c.ensure("fishtank")
    if not tank:
        return
    c.start("watch_fish", 0.8)
    c.s.look_at(tank.name)
    c.s.emote("happy")
    yield c.dwell(18, 30)
    c.mid("watch_fish", 0.8)
    yield c.dwell(14, 24)
    c.s.look("none")
    c.end("watch_fish", 0.6)


@activity("visit_cat", kind="social", base=1.1, cooldown=600, props=("catbasket",), cost=1)
def visit_cat(c):
    c.s.release_all()
    basket = c.ensure("catbasket")
    if not basket:
        return
    c.start("visit_cat", 0.9)
    c.s.look_at(basket.name)
    c.s.emote("love")
    yield c.dwell(14, 22)
    c.restyle("catbasket", "awake")
    c.mid("visit_cat", 0.9)
    yield c.dwell(12, 20)
    c.restyle("catbasket", "")
    c.end("visit_cat", 0.7)


@activity("eat_cookies", kind="social", base=1.1, cooldown=900, props=("cookies",), cost=1)
def eat_cookies(c):
    c.s.release_all()
    ck = pick_hold(c, "cookies")
    if not ck:
        return
    c.s.emote("happy")
    c.start("eat_cookies", 0.9)
    yield c.dwell(10, 16)
    c.mid("eat_cookies", 0.8)
    c.s.emote("blush" if c.chance(0.3) else "love")
    yield c.dwell(10, 16)
    c.s.drop()
    c.s.remove(ck.name)                       # eaten
    c.end("eat_cookies", 0.8)


@activity("campfire", kind="calm", base=1.0, cooldown=900, props=("campfire",), cost=1, periods=("afternoon", "evening", "late", "night"))
def campfire(c):
    c.s.release_all()
    fire = c.ensure("campfire")
    if not fire:
        return
    c.start("campfire", 0.9)
    c.s.look_at(fire.name)
    c.s.pose("sit_floor")
    c.s.emote("happy")
    yield c.dwell(20, 36)
    c.mid("campfire", 0.8)
    yield c.dwell(20, 36)
    c.s.pose("stand")
    c.end("campfire", 0.7)


@activity("paint_picture", kind="social", base=1.1, cooldown=900, min_energy=0.3, props=("easel",), cost=1)
def paint_picture(c):
    c.s.release_all()
    easel = c.ensure("easel")
    if not easel:
        return
    c.restyle("easel", "sketch")
    c.start("paint_picture", 0.9)
    c.s.look_at(easel.name)
    c.s.pose("think")
    yield c.dwell(14, 22)
    c.restyle("easel", "half")
    c.mid("paint_picture", 0.8)
    yield c.dwell(14, 22)
    c.restyle("easel", "done")
    c.s.pose("stand")
    c.s.emote("smug")
    c.s.anim("cheer")
    c.end("paint_picture", 0.9)


@activity("play_guitar", kind="social", base=1.0, cooldown=900, min_energy=0.35, props=("guitar",), cost=1)
def play_guitar(c):
    c.s.release_all()
    g = pick_hold(c, "guitar")
    if not g:
        return
    c.s.emote("happy")
    c.start("play_guitar", 1.0)
    c.s.anim("nod", 2)
    yield c.dwell(14, 22)
    c.mid("play_guitar", 0.8)
    c.sway(2)
    yield c.dwell(14, 22)
    c.s.drop()
    c.s.anim("bow_down")
    c.end("play_guitar", 0.9)


@activity("admire_flowers", kind="calm", base=1.1, cooldown=450, props=("flowerbed",), cost=1)
def admire_flowers(c):
    c.s.release_all()
    bed = c.get("flowerbed") or c.get("flower") or c.ensure("flowerbed")
    if not bed:
        return
    c.start("admire_flowers", 0.9)
    c.s.look_at(bed.name)
    c.s.emote("love")
    yield c.dwell(14, 24)
    c.mid("admire_flowers", 0.8)
    yield c.dwell(10, 18)
    c.end("admire_flowers", 0.6)


@activity("water_flowers", kind="active", base=1.0, cooldown=900, props=("flowerbed", "wateringcan"), cost=2)
def water_flowers(c):
    c.s.release_all()
    bed = c.ensure("flowerbed")
    can = pick_hold(c, "wateringcan")
    if not (bed and can):
        return
    c.start("water_flowers", 0.9)
    c.s.walk(bed.name)
    c.s.anim("bow_down")
    yield c.dwell(8, 12)
    c.mid("water_flowers", 0.8)
    c.s.anim("bow_down")
    c.restyle("flowerbed", "bloom")
    yield c.dwell(8, 12)
    c.s.drop()
    c.s.emote("happy")
    c.end("water_flowers", 0.8)


@activity("play_ball", kind="active", base=1.2, cooldown=700, min_energy=0.45, props=("ball",), cost=1)
def play_ball(c):
    c.s.release_all()
    ball = pick_hold(c, "ball")
    if not ball:
        return
    c.s.emote("happy")
    c.start("play_ball", 0.9)
    c.s.jump()
    yield c.dwell(6, 9)
    c.s.drop()
    c.wander_to()
    c.mid("play_ball", 0.8)
    c.s.walk(ball.name)
    c.s.hold(ball.name)
    c.s.jump()
    yield c.dwell(6, 9)
    c.s.drop()
    c.end("play_ball", 0.8)


@activity("rearrange", kind="active", base=0.8, cooldown=1200, min_energy=0.4,
          needs=lambda c: len([p for p in c.w.props.values() if p.kind in ("chair", "table", "sofa", "bench", "plant", "rug", "bookshelf", "lamp", "fishtank")]) >= 2)
def rearrange(c):
    c.s.release_all()
    c.start("rearrange", 0.9)
    from .layout import find_x
    movable = [p for p in c.w.props.values() if p.kind in ("chair", "table", "plant", "rug", "bench", "lamp", "bookshelf", "fishtank", "tv", "radio")]
    c.rng.shuffle(movable)
    for p in movable[:2]:
        c.s.walk(p.name)
        x = find_x(c.w, c.rng, p.width_px * p.scale, "flat" if p.kind == "rug" else "floor", 30.0, ignore=(p.name,))
        c.s.place(p.name, round(x))
        c.s.emote("smug")
        yield c.dwell(6, 9)
    c.mid("rearrange", 0.7)
    c.s.emote("happy")
    c.end("rearrange", 0.8)


@activity("fashion_show", kind="social", base=1.0, cooldown=1500, min_energy=0.4, periods=("morning", "noon", "afternoon", "evening"))
def fashion_show(c):
    c.s.release_all()
    c.say("fashion.start", 1.0)
    picks = c.rng.sample(["garden", "sport", "cozy", "day"], 2)
    for o in picks:
        c.outfit(o)
        c.say(f"outfit.{o}", 0.9)
        c.s.pose(c.rng.choice(["hands_hips", "arms_up", "point", "lean"]))
        c.s.emote(c.rng.choice(["smug", "wink", "happy"]))
        c.say("fashion.pose", 0.7)
        yield c.dwell(7, 11)
    c.s.pose("stand")
    c.s.anim("bow_down")
    c.say("fashion.end", 1.0)
