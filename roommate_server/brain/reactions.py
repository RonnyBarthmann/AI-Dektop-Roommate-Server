"""What she does when the *user* does something. Every reaction is a single beat; the Brain cancels the running activity
first (except for harmless events while she sleeps). A reaction returns an optional activity id to start afterwards."""
from __future__ import annotations

import re
from typing import Optional

from ..protocol import (CLICKED_PROP, MOUSE_NEAR, NUDGE, PETTED, PICKED_UP, POKED, PUT_DOWN, USER_SAYS, Event)

KIND_ACT = {
    "tv": "watch_tv", "radio": "dance_radio", "easel": "paint_picture", "fishtank": "watch_fish",
    "catbasket": "visit_cat", "campfire": "campfire", "guitar": "play_guitar", "book": "read_book",
    "bookshelf": "read_book", "bed": "nap", "window": "look_out_window", "flowerbed": "admire_flowers",
    "flower": "admire_flowers", "cookies": "eat_cookies", "ball": "play_ball", "teapot": "tea_break",
    "cup": "tea_break", "wateringcan": "water_flowers", "walkman": "listen_music", "plant": "admire_flowers",
}
SEATS = ("chair", "sofa", "bench")
STATUS_RX = re.compile(r"what are you doing|was machst du|was treibst du|what's up|wie geht", re.I)


def base_kind(name: str) -> str:
    return re.sub(r"\d+$", "", name.lower())


def wake_up(c, grumpy: bool = False) -> None:
    c.mind.sleeping = False
    c.s.release_all()
    c.s.emote("sleepy")
    c.s.anim("yawn")


def status_line(c, act: Optional[str]) -> bool:
    return bool(act) and c.say_now([f"status.{act}", "nudge.generic"])


def react(brain, c, ev: Event, act_id: Optional[str]) -> Optional[str]:
    m = c.mind
    now = c.now
    k = ev.kind
    sleeping = m.sleeping or c.w.sleeping
    quiet = m.quiet(now)
    m.user_active(now)

    if k == USER_SAYS:
        text = ev.data.get("text", "")
        cls = c.content.classify(text)
        if sleeping:
            wake_up(c)
            c.say_now("user.sleeping")
            return None
        c.s.look("mouse")
        if cls == "quiet":
            m.quiet_until = now + 20 * 60
            c.say_now("quiet.ack")
            c.s.anim("nod")
            return None
        if quiet and cls in ("greeting", "love", "thanks", "praise", "question"):
            m.quiet_until = 0.0
            c.say_now("quiet.end")
        if quiet and cls not in ("greeting", "love"):
            c.s.anim("nod")
            return None
        if m.sulking and cls not in ("praise", "love", "thanks"):
            c.say_now("user.sulking")
            return None
        if cls == "insult":
            m.insulted()
            c.s.emote("sad")
            c.say_now("user.insult")
            return "sulk" if m.annoyance > 0.65 else None
        if cls == "greeting":
            c.s.emote("happy")
            c.s.anim("wave")
            c.say_now("user.greeting")
        elif cls == "farewell":
            c.s.emote("happy")
            c.s.anim("wave")
            c.say_now("user.farewell")
        elif cls == "thanks":
            c.s.emote("happy")
            c.say_now("user.thanks")
        elif cls == "praise":
            m.praised()
            c.s.emote("blush")
            c.say_now("user.praise")
        elif cls == "love":
            m.praised()
            m.affection = min(1.0, m.affection + 0.05)
            c.s.emote("love")
            c.say_now("user.love")
        elif cls == "question":
            if STATUS_RX.search(text) and act_ok(act_id):
                status_line(c, act_id)
            else:
                c.s.pose("shrug") if c.chance(0.4) else c.s.emote("worried" if c.chance(0.3) else "smug")
                c.say_now("user.question")
        elif cls == "long":
            c.s.emote("surprised")
            c.say_now("user.long")
        else:
            c.s.anim("nod") if c.chance(0.5) else None
            c.say_now("user.generic")
        if c.cfg.meta_jokes and c.chance(0.1):
            c.say("chatter.hint", 1.0)
        return None

    if k == NUDGE:
        if sleeping:
            wake_up(c)
            c.say_now("nudge.sleeping")
            return None
        c.s.look("mouse")
        if act_ok(act_id) and c.chance(0.7):
            status_line(c, act_id)
        else:
            c.say_now("nudge.generic")
        return None

    if k == PICKED_UP:
        m.sleeping = False
        c.s.emote("surprised")
        c.say_now("carried.sleeping" if sleeping else "carried.up")
        return None

    if k == PUT_DOWN:
        c.s.emote("happy" if m.mood > 0.4 else "neutral")
        c.s.look("none")
        if c.chance(0.3):
            c.s.anim("spin")
            c.say_now("carried.down.dizzy")
        else:
            c.say_now("carried.down")
        return None

    if k == CLICKED_PROP:
        name = ev.data.get("prop", "")
        kind = base_kind(name)
        if sleeping:
            wake_up(c)
            c.say_now("user.sleeping")
            return None
        if m.sulking:
            c.say_now("user.sulking")
            return None
        c.say_now([f"click.{kind}", "click.generic"])
        if c.w.has(name):
            if kind in SEATS:
                c.s.sit_on(name)
                c.s.emote("happy")
                return None
            if KIND_ACT.get(kind) and not m.tired:
                return KIND_ACT[kind]
            c.s.look_at(name)
        return None

    if k == PETTED:
        strokes = ev.data.get("strokes", 3)
        m.petted(strokes)
        if sleeping:
            c.say_now("petted.sleeping")
            c.s.emote("love")
            return None
        if m.sulking:
            c.say_now("petted.sulking")
            c.s.emote("blush")
            return None
        c.s.emote("love" if strokes >= 5 else "blush")
        c.say_now("petted.after_poke" if m.annoyance > 0.2 else ("petted.long" if strokes >= 5 else "petted.light"))
        return None

    if k == POKED:
        part = ev.data.get("part", "body")
        n = m.poked(now)
        if sleeping:
            wake_up(c)
            c.say_now("poked.sleeping")
            return None
        if m.sulking:
            c.say_now("poked.sulking")
            return None
        if n >= 4 or m.annoyance > 0.75:
            c.s.emote("angry")
            c.say_now("poked.angry")
            return "sulk"
        if part in ("arm", "leg"):
            c.s.emote("surprised")
            c.say_now(f"poked.{part}")
        else:
            c.s.emote("surprised" if n == 1 else "worried")
            c.say_now(f"poked.{'head' if part == 'head' else 'body'}.{min(n, 3)}")
        return None

    if k == MOUSE_NEAR:
        if sleeping:
            c.say("mouse.near.sleeping", 0.7)
            return "keep"
        if m.sulking:
            return "keep"
        c.s.look("mouse")
        c.s.emote("happy" if c.chance(0.6) else "wink")
        c.say_now("mouse.near") if not quiet else None
        return None
    return None


def act_ok(act_id: Optional[str]) -> bool:
    return bool(act_id) and act_id not in ("sulk",)
