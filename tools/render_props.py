#!/usr/bin/env python3
"""Render props with the real client (headless) to look at them.

    python3 tools/render_props.py chair bed window          # selected props, one contact sheet
    python3 tools/render_props.py --all                      # every registered prop
    python3 tools/render_props.py bed --variant night --facing right --figure
    python3 tools/render_props.py --client /path/to/ai-desktop-roommate --out out/props.png

The client binary is found via --client, $ROOMMATE_CLIENT or ../ai-dektop-roommate/ai-desktop-roommate.
Props are laid out left to right on a 1920x540 'screen'; ``--figure`` adds the figure next to each prop sitting on /
looking at it so you can judge the scale.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from roommate_server import props as P  # noqa: E402
from roommate_server.dsl import parse_prop  # noqa: E402


def find_client(arg: str | None) -> str:
    cands = [arg, os.environ.get("ROOMMATE_CLIENT"),
             str(ROOT.parent / "ronnybarthmann" / "ai-dektop-roommate" / "ai-desktop-roommate"),
             str(ROOT.parent / "AI-Dektop-Roommate" / "ai-desktop-roommate")]
    for c in cands:
        if c and Path(c).is_file():
            return c
    sys.exit("client binary not found - build it (make) and pass --client or set ROOMMATE_CLIENT")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("kinds", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--variant", default="")
    ap.add_argument("--facing", choices=["left", "right"])
    ap.add_argument("--figure", action="store_true", help="let the figure interact with seats/beds")
    ap.add_argument("--client")
    ap.add_argument("--out", default=str(ROOT / "out" / "props.png"))
    ap.add_argument("--size", default="1920x540")
    args = ap.parse_args()

    kinds = sorted(P.REGISTRY) if args.all else args.kinds
    if not kinds:
        ap.error("give prop kinds or --all")
    w, h = (int(v) for v in args.size.split("x"))
    lines = []
    xs = [(i + 0.5) * 100.0 / len(kinds) for i in range(len(kinds))]
    for kind, x in zip(kinds, xs):
        d = P.get(kind)
        variant = args.variant if args.variant in d.variants else ""
        b = d.build(facing=args.facing, variant=variant)
        parse_prop(b.lines)                                   # strict lint
        lines.append(b.dsl(at=x))
    if args.figure:
        for kind, x in zip(kinds, xs):
            d = P.get(kind)
            if "seat" in d.tags:
                lines.append(f"USE {kind} sit")
            elif "bed" in d.tags:
                lines.append(f"USE {kind} sleep")
            elif "holdable" in d.tags:
                lines.append(f"USE {kind} hold")
            else:
                lines.append(f"USE {kind} look")
            lines.append("WAIT 2")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".dsl", delete=False) as f:
        f.write("\n".join(lines) + "\n")
        script = f.name
    secs = 2 + (len(kinds) * 6 if args.figure else 0)
    cmd = [find_client(args.client), "--headless", args.out, "--script", script, "--size", f"{w}x{h}",
           "--seconds", str(secs)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=tempfile.gettempdir())
    sys.stderr.write(r.stdout + r.stderr)
    print(args.out)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
