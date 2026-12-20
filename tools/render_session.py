"""Render a few beats of the NPC's life with the real client (headless): PNG series per scenario / activity.

    python3 tools/render_session.py --scenario abend --beats 4 --out /abs/path/abend.png [--client /path/to/binary]

The beats come from the offline brain; they are concatenated into one script (WAKE lines dropped) and played with
``--script``. Needs a built client (see README).
"""
from __future__ import annotations

import argparse
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from roommate_server.brain import Brain                      # noqa: E402
from roommate_server.config import Config                    # noqa: E402
from roommate_server.protocol import parse_chat_request      # noqa: E402

DEFAULT_CLIENT = os.environ.get("ROOMMATE_CLIENT", "/home/claude/ronnybarthmann/ai-dektop-roommate/ai-desktop-roommate")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="einzug")
    ap.add_argument("--beats", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--client", default=DEFAULT_CLIENT)
    ap.add_argument("--size", default="1280x720")
    ap.add_argument("--seconds", type=int, default=60)
    ap.add_argument("--snap-every", type=int, default=10)
    a = ap.parse_args()
    b = Brain(Config(scenario=a.scenario, seed=a.seed, lang="de"), seed=a.seed)
    system = "Language: speak German\nyou are about 170 px tall\nthe screen is about %s px wide" % a.size.split("x")[0]
    world = "pose=stand emotion=neutral x=50% facing=left\n  wearing:\n  props: none"
    ev = "startup: screen %s" % a.size
    script = []
    for _ in range(a.beats):
        req = parse_chat_request({"model": "x", "messages": [{"role": "system", "content": system},
                                  {"role": "user", "content": f"[world]\n  {world}\n[events]\n  {ev}"}]})
        out = b.respond(req)
        script += [ln for ln in out.splitlines() if not ln.startswith("WAKE")]
        world = b.ctx.s.w.describe()
        ev = "idle 30s. Nothing happened - IDEA: x"
    with tempfile.NamedTemporaryFile("w", suffix=".dsl", delete=False) as f:
        f.write("\n".join(script) + "\n")
    cmd = [a.client, "--headless", a.out, "--script", f.name, "--seconds", str(a.seconds), "--size", a.size,
           "--snap-every", str(a.snap_every), "--scale", "0.7"]
    print(" ".join(cmd))
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
