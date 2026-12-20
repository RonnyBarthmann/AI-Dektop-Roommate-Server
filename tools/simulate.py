"""Offline simulator: plays hours of 'life' in seconds and checks invariants (no real client needed).

    python3 tools/simulate.py --hours 12 --seed 3 [--scenario abend] [-v]
"""
from __future__ import annotations

import argparse
import logging
import os
import random
import re
import sys
import time as _time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from roommate_server.brain import Brain                      # noqa: E402
import roommate_server.brain as brain_mod                    # noqa: E402
import roommate_server.brain.mind as mind_mod                # noqa: E402
from roommate_server.config import Config                    # noqa: E402
from roommate_server.protocol import parse_chat_request      # noqa: E402

VALID = {"SAY", "THINK", "EMOTE", "POSE", "ANIM", "WALK", "JUMP", "FACE", "LOOK", "WAIT", "WEAR", "COLOR", "PROP",
         "END", "PLACE", "REMOVE", "USE", "DROP", "GETUP", "WAKE"}
RANDOM_TEXTS = ["a little flower sprouts from the floor", "a butterfly flutters in and lands", "it starts to rain outside",
                "a parcel arrives at the door", "the neighbour starts playing music through the wall",
                "a ball rolls in from the right edge", "a delicious smell of cookies drifts in",
                "it gets dark and cosy", "you find an old book under the bed", "a rainbow appears in the window",
                "a mushroom suddenly grows in the corner", "you feel a bit bored and silly"]
USER = ['user says: "Hallo!"', 'user says: "Du bist toll"', 'user says: "sei still"', 'user says: "was machst du?"',
        'user says: "dumme Pute"', "petted head (5 strokes)", "poked body", "poked head", "picked up by the user at x=40%",
        "put down at x=70%", "clicked prop chair", "clicked prop tv", "the mouse pointer rests close to you",
        "the user nudges you awake / asks what you are doing"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=6)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--scenario")
    ap.add_argument("--lang", default="de")
    ap.add_argument("--user-rate", type=float, default=0.05, help="chance per beat of a user event")
    ap.add_argument("--start-hour", type=float, default=15.0)
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()

    errors: list = []

    class H(logging.Handler):
        def emit(self, r):
            if r.levelno >= logging.ERROR:
                errors.append(self.format(r))
    logging.getLogger("roommate").addHandler(H())

    clock = [_time.mktime(_time.strptime("2026-12-21", "%Y-%m-%d")) + a.start_hour * 3600]
    brain_mod.time.time = lambda: clock[0]                 # type: ignore[attr-defined]
    rng = random.Random(a.seed)
    cfg = Config(lang=a.lang, scenario=a.scenario, seed=a.seed)
    b = Brain(cfg, seed=a.seed)
    system = "Language: speak German\nyou are about 238 px tall\nthe screen is about 1920 px wide"
    world_txt = "pose=stand emotion=neutral x=50% facing=left\n  wearing:\n  props: none"
    n = 0
    stats: dict = {}
    end = clock[0] + a.hours * 3600
    ev = "startup: screen 1920x1080"
    while clock[0] < end:
        n += 1
        user = f"[world]\n  {world_txt}\n[events]\n  {ev}"
        req = parse_chat_request({"model": "x", "stream": False, "messages": [
            {"role": "system", "content": system}, {"role": "user", "content": user}]})
        out = b.respond(req)
        lines = out.strip().splitlines()
        wake = None
        in_prop = False
        for ln in lines:
            kw = ln.split(" ", 1)[0]
            if in_prop and kw != "END":
                continue
            if kw not in VALID:
                errors.append(f"beat {n}: bad command {ln!r}")
            if kw == "PROP":
                in_prop = True
            if kw == "END":
                in_prop = False
            if kw in ("SAY", "THINK") and len(ln) > 150:
                errors.append(f"beat {n}: line too long {ln!r}")
            if kw == "WAKE":
                wake = int(ln.split()[1])
        if wake is None or not 5 <= wake <= 3600:
            errors.append(f"beat {n}: bad WAKE {wake}")
        if len(b.ctx.w.props) > 24:
            errors.append(f"beat {n}: {len(b.ctx.w.props)} props")
        if a.v:
            print(f"--- beat {n} {_time.strftime('%H:%M', _time.localtime(clock[0]))} <- {ev[:50]}  [{b.summary()}]")
            print(out.rstrip())
        stats[b.state] = stats.get(b.state, 0) + 1
        w = b.ctx.s.w
        world_txt = w.describe()
        clock[0] += (wake or 10) + rng.uniform(0, 3)
        r = rng.random()
        if r < a.user_rate:
            ev = rng.choice(USER)
        elif r < 0.25:
            ev = "random event: " + rng.choice(RANDOM_TEXTS)
        else:
            ev = "idle 30s. Nothing happened for a while - time to do something on your own! IDEA: " + rng.choice(
                ["build a window", "take a nap", "build a radio", "build a TV and a sofa"])
        if rng.random() < a.user_rate * 2 and "startup" not in ev:
            pass
    print(f"{n} beats, {a.hours} h simulated; states: {stats}; props at end: {len(b.ctx.w.props)}")
    for e in errors[:30]:
        print("ERROR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
