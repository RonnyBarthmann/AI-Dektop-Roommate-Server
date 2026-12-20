"""Command line: ``python -m roommate_server`` (or ``roommate-server``)."""
from __future__ import annotations

import argparse
import errno
import logging
import os
import socket
import sys
from typing import List, Optional

from . import __version__
from .config import Config
from .engine import Engine
from .ollama_api import serve


def _parse_hostport(value: str, cfg: Config) -> None:
    """Accepts ``host``, ``host:port``, ``:port`` and ``http://host:port`` (like OLLAMA_HOST)."""
    v = value.strip()
    for prefix in ("http://", "https://"):
        if v.startswith(prefix):
            v = v[len(prefix):]
    v = v.split("/", 1)[0]
    if v.startswith("["):                                  # [::1]:11434
        host, _, rest = v[1:].partition("]")
        port = rest[1:] if rest.startswith(":") else ""
    elif v.count(":") == 1:
        host, _, port = v.partition(":")
    else:
        host, port = v, ""
    if host:
        cfg.host = host
    if port.isdigit():
        cfg.port = int(port)


def _lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="roommate-server",
        description="Ollama look-alike for the AI Desktop Roommate, driven by a software-NPC brain (no GPU, no LLM).")
    p.add_argument("--host", help="address to listen on (default 127.0.0.1; use 0.0.0.0 for the whole network)")
    p.add_argument("--port", type=int, help="port (default 11434, same as Ollama - stop Ollama first or choose another)")
    p.add_argument("--lang", choices=["de", "en"], help="language when the client does not say (default de)")
    p.add_argument("--scenario", help="force a start scenario (use --list-scenarios to see them)")
    p.add_argument("--list-scenarios", action="store_true", help="print the available scenarios and exit")
    p.add_argument("--seed", type=int, help="random seed (reproducible behaviour)")
    p.add_argument("--chattiness", type=float, help="how often she talks: 0 = silent ... 2 = chatterbox (default 1)")
    p.add_argument("--lively", type=float, help="0.5 = lazy ... 2 = busy bee (default 1)")
    p.add_argument("--no-circadian", action="store_true", help="ignore the time of day (never sleepy because it is night)")
    p.add_argument("--no-meta", action="store_true", help="no jokes about being 'just a script'")
    p.add_argument("--stream-delay", type=float, help="seconds between streamed lines (default 0.03)")
    p.add_argument("--think-delay", type=float, help="artificial thinking time per answer in seconds (default 0)")
    p.add_argument("-v", "--verbose", action="count", default=0, help="-v: print every script, -vv: more details")
    p.add_argument("--version", action="version", version=f"roommate-server {__version__}")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    if args.list_scenarios:
        from .brain.scenarios import describe_all
        for sid, txt in describe_all():
            print(f"{sid:10s} {txt}")
        return 0

    cfg = Config()
    if os.environ.get("OLLAMA_HOST"):
        _parse_hostport(os.environ["OLLAMA_HOST"], cfg)
    if args.host:
        _parse_hostport(args.host, cfg)
    if args.port:
        cfg.port = args.port
    if args.lang:
        cfg.lang = args.lang
    cfg.scenario = args.scenario
    cfg.seed = args.seed
    if args.chattiness is not None:
        cfg.chattiness = max(0.0, args.chattiness)
    if args.lively is not None:
        cfg.lively = max(0.1, args.lively)
    cfg.circadian = not args.no_circadian
    cfg.meta_jokes = not args.no_meta
    if args.stream_delay is not None:
        cfg.stream_delay = max(0.0, args.stream_delay)
    if args.think_delay is not None:
        cfg.think_delay = max(0.0, args.think_delay)
    cfg.verbose = args.verbose

    logging.basicConfig(level=logging.DEBUG if cfg.verbose >= 2 else logging.INFO,
                        format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    logging.getLogger("roommate.http").setLevel(logging.DEBUG if cfg.verbose >= 2 else logging.WARNING)

    engine = Engine(cfg)
    try:
        srv = serve(cfg, engine.reply)
    except OSError as exc:
        if exc.errno in (errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", -1)):
            print(f"Port {cfg.port} is already in use - is the real Ollama running? "
                  f"Stop it or start this server with --port <other>.", file=sys.stderr)
        else:
            print(f"Cannot listen on {cfg.host}:{cfg.port}: {exc}", file=sys.stderr)
        return 1

    shown = _lan_ip() if cfg.host in ("0.0.0.0", "::") else cfg.host
    print(f"AI Desktop Roommate - NPC server {__version__}")
    print(f"  listening on http://{cfg.host}:{cfg.port}  (pretending to be Ollama {cfg.ollama_version})")
    print(f"  no GPU, no model: all behaviour is a scripted software NPC")
    print(f"  start the client with:")
    print(f"    ./ai-desktop-roommate --server {shown}:{cfg.port} --model {cfg.model_name}")
    print(f"  Ctrl+C stops the server.\n", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye!")
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
