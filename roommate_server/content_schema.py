"""The contract between code and text data: which pools every language file must provide.

    python3 -m roommate_server.content_schema de        # list what is missing / too short / too long

``required(...)`` returns ``{pool key: minimum number of lines}``.
"""
from __future__ import annotations

import sys
from typing import Dict

PROP_KINDS = (
    "chair bench sofa bed blanket table rug bookshelf lamp window poster clock plant flowerbed flower mushroom snail "
    "butterfly rainbow campfire fishtank catbasket fridge tv radio easel book cup teapot ball guitar wateringcan "
    "walkman cookies parcel").split()

ACTIVITY_IDS = (
    "look_around stretch_yawn daydream sit_on_floor hum_song think_about_life peek_at_user wander exercise dance_solo "
    "read_book tea_break look_out_window listen_music dance_radio watch_tv watch_fish visit_cat eat_cookies campfire "
    "paint_picture play_guitar admire_flowers water_flowers play_ball fashion_show rearrange nap night_sleep sulk").split()

EVENT_IDS = ("flower butterfly rain parcel music ball cookies dark book rainbow mushroom silly").split()

SCENARIO_IDS = "einzug abend garten musik kreativ regen faulenzer haustiere sport nacht".split()

OUTFIT_IDS = "pyjamas garden sport cozy day".split()

KEYWORD_CLASSES = "greeting farewell thanks praise insult quiet love".split()

MAX_LINE = 100          # characters (the system prompt asks the model for ~100 as well)

# (min lines) per pool -------------------------------------------------------------------------------------------
STATIC: Dict[str, int] = {
    # greetings / start
    "greet.morning": 3, "greet.noon": 3, "greet.afternoon": 3, "greet.evening": 3, "greet.night": 3,
    "startup.generic": 4, "rejoin": 4, "user.returned": 3,
    # reactions to what the user says (keyword class)
    "user.greeting": 5, "user.farewell": 5, "user.thanks": 5, "user.praise": 5, "user.insult": 5, "user.question": 6,
    "user.quiet": 4, "user.love": 5, "user.long": 4, "user.generic": 8, "user.sleeping": 4, "user.sulking": 4,
    "quiet.ack": 3, "quiet.end": 3,
    # touch
    "petted.light": 5, "petted.long": 5, "petted.sleeping": 4, "petted.sulking": 4, "petted.after_poke": 4,
    "poked.head.1": 4, "poked.head.2": 4, "poked.head.3": 4, "poked.body.1": 4, "poked.body.2": 4, "poked.body.3": 4,
    "poked.arm": 4, "poked.leg": 4, "poked.sleeping": 4, "poked.angry": 5, "poked.sulking": 4,
    "carried.up": 5, "carried.down": 5, "carried.down.dizzy": 4, "carried.sleeping": 3,
    "mouse.near": 6, "mouse.near.sleeping": 3,
    "nudge.generic": 4, "nudge.sleeping": 4,
    "click.generic": 5,
    # building
    "build.generic": 6, "build.done": 5,
    # inner life
    "idle.thought": 15, "idle.bored": 6, "idle.sleepy": 6, "idle.happy": 8, "idle.lonely": 5, "idle.user_away": 5,
    "idle.late": 5, "idle.morning": 5, "idle.evening": 5, "meta.joke": 12, "chatter.hint": 8,
    "sleep.zzz": 6, "sleep.dream": 8, "wake.up": 6, "wake.grumpy": 5, "sleep.goodnight": 5,
    "sulk.start": 4, "sulk.mid": 6, "sulk.end": 4,
    "fashion.start": 4, "fashion.pose": 6, "fashion.end": 4,
}


def required() -> Dict[str, int]:
    need = dict(STATIC)
    for a in ACTIVITY_IDS:
        need[f"{a}.start"] = 3
        need[f"{a}.mid"] = 3
        need[f"{a}.end"] = 3
        need[f"status.{a}"] = 2                       # answer to "what are you doing?"
    for e in EVENT_IDS:
        need[f"event.{e}.start"] = 3
        need[f"event.{e}.end"] = 3
    for s in SCENARIO_IDS:
        need[f"scenario.{s}.intro"] = 3
        need[f"scenario.{s}.mid"] = 4
        need[f"scenario.{s}.outro"] = 3
    for o in OUTFIT_IDS:
        need[f"outfit.{o}"] = 3
    for k in PROP_KINDS:
        need[f"build.{k}"] = 2
        need[f"click.{k}"] = 2
    for c in KEYWORD_CLASSES:
        need[f"kw.{c}"] = 4
    return need


def check(lang: str) -> "list[str]":
    """Human readable problems of a language (empty list = fine)."""
    from .content import pools_for
    pools = pools_for(lang)
    problems = []
    for key, n in sorted(required().items()):
        got = pools.get(key, [])
        if len(got) < n:
            problems.append(f"{lang}: pool [{key}] has {len(got)} lines, needs >= {n}")
    for key, lines in pools.items():
        if key.startswith("kw."):
            continue
        for ln in lines:
            if len(ln) > MAX_LINE:
                problems.append(f"{lang}: [{key}] line too long ({len(ln)}): {ln[:50]}...")
            if "\\n" in ln or "\t" in ln:
                problems.append(f"{lang}: [{key}] contains an escape sequence: {ln[:50]}")
        if len(set(lines)) != len(lines):
            problems.append(f"{lang}: [{key}] has duplicate lines")
    return problems


if __name__ == "__main__":
    bad = []
    for lg in (sys.argv[1:] or ["de", "en"]):
        bad += check(lg)
    print("\n".join(bad) if bad else "content OK")
    sys.exit(1 if bad else 0)
