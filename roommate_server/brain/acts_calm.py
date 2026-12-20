"""Activities that need no furniture: she just *is* - looks around, stretches, hums, thinks, dances."""
from __future__ import annotations

from .activity import activity


@activity("look_around", kind="calm", base=1.6, cooldown=150)
def look_around(c):
    c.start("look_around", 0.6)
    c.s.look("up")
    c.s.wait(1.5)
    c.s.face("left" if c.chance(0.5) else "right")
    c.s.look("down")
    c.s.wait(1)
    c.s.look("mouse")
    yield c.dwell(8, 14)
    c.s.face("right" if c.w.facing == "left" else "left")
    c.s.look("none")
    c.mid("look_around", 0.5)
    yield c.dwell(10, 20)
    c.end("look_around", 0.5)


@activity("stretch_yawn", kind="calm", base=1.2, cooldown=240)
def stretch_yawn(c):
    c.s.release_all()
    c.s.emote("sleepy" if c.mind.energy < 0.5 else "neutral")
    c.s.anim("stretch")
    c.start("stretch_yawn", 0.8)
    c.s.anim("yawn")
    yield c.dwell(6, 10)
    c.s.emote("happy" if c.mind.energy > 0.4 else "sleepy")
    c.end("stretch_yawn", 0.7)


@activity("daydream", kind="calm", base=1.4, cooldown=240)
def daydream(c):
    c.s.release_all()
    c.s.pose("think")
    c.s.look("up")
    c.start("daydream", 0.4)
    c.think("daydream.mid", 0.9)
    yield c.dwell(14, 28)
    c.s.emote("happy")
    c.think("idle.thought", 0.8)
    yield c.dwell(12, 22)
    c.s.look("none")
    c.s.pose("stand")
    c.end("daydream", 0.6)


@activity("sit_on_floor", kind="calm", base=1.0, cooldown=420, max_energy=0.8)
def sit_on_floor(c):
    c.s.release_all()
    c.wander_to(15, 85)
    c.s.pose("sit_floor")
    c.start("sit_on_floor", 0.7)
    yield c.dwell(20, 40)
    c.mid("sit_on_floor", 0.5)
    yield c.dwell(15, 30)
    c.s.getup() if c.w.using else c.s.pose("stand")
    c.end("sit_on_floor", 0.6)


@activity("hum_song", kind="social", base=1.2, cooldown=360)
def hum_song(c):
    c.s.release_all()
    c.s.emote("happy")
    c.start("hum_song", 1.0)
    c.sway(2)
    yield c.dwell(8, 14)
    c.mid("hum_song", 0.8)
    c.s.anim("dance")
    yield c.dwell(8, 14)
    c.end("hum_song", 0.6)


@activity("think_about_life", kind="calm", base=0.9, cooldown=500)
def think_about_life(c):
    c.s.release_all()
    c.s.pose("think")
    c.s.look("up")
    c.start("think_about_life", 0.9)
    yield c.dwell(14, 24)
    c.mid("think_about_life", 0.9)
    if c.cfg.meta_jokes and c.chance(0.5):
        c.s.wait(2)
        c.say("meta.joke", 1.0)
    yield c.dwell(14, 24)
    c.s.look("none")
    c.s.pose("shrug")
    c.end("think_about_life", 0.9)
    yield c.dwell(5, 8)
    c.s.pose("stand")


@activity("peek_at_user", kind="social", base=1.3, cooldown=300)
def peek_at_user(c):
    c.s.release_all()
    c.start("peek_at_user", 0.9)
    c.s.walk("mouse")
    c.s.look("mouse")
    c.s.emote("wink" if c.chance(0.4) else "happy")
    yield c.dwell(8, 14)
    c.mid("peek_at_user", 0.7)
    c.s.anim("wave")
    yield c.dwell(8, 14)
    c.s.look("none")
    c.end("peek_at_user", 0.5)


@activity("wander", kind="active", base=1.8, cooldown=120)
def wander(c):
    c.s.release_all()
    c.start("wander", 0.5)
    for i in range(c.rng.randint(2, 3)):
        c.wander_to()
        if c.chance(0.5):
            c.s.look("up" if c.chance(0.5) else "down")
            c.s.wait(1.0)
        if i == 1:
            c.mid("wander", 0.5)
        yield c.dwell(6, 10)
    c.s.look("none")
    c.end("wander", 0.4)


@activity("exercise", kind="active", base=1.0, cooldown=900, min_energy=0.5, periods=("early", "morning", "noon", "afternoon", "evening"))
def exercise(c):
    c.s.release_all()
    c.outfit("sport") if c.chance(0.4) else None
    c.start("exercise", 1.0)
    c.s.anim("stretch")
    c.s.jump()
    c.s.jump()
    yield c.dwell(7, 10)
    c.mid("exercise", 0.9)
    c.s.anim("jump", 2)
    c.s.pose("arms_up")
    yield c.dwell(7, 10)
    c.s.pose("hands_hips")
    c.s.emote("laugh")
    c.end("exercise", 0.9)
    c.mind.energy = max(0.0, c.mind.energy - 0.06)


@activity("dance_solo", kind="active", base=1.2, cooldown=600, min_energy=0.35)
def dance_solo(c):
    c.s.release_all()
    c.s.emote("happy")
    c.start("dance_solo", 0.9)
    c.s.anim("dance", 2)
    yield c.dwell(7, 10)
    c.mid("dance_solo", 0.8)
    c.wander_to()
    c.s.anim("spin")
    c.s.anim("dance", 2)
    yield c.dwell(7, 10)
    c.s.anim("cheer")
    c.end("dance_solo", 0.8)
