"""Parsing of what the client sends: system prompt, ``[world]`` snapshot and ``[events]`` lines.

Client message format (``src/llm.c``)::

    [world]
      pose=sit emotion=happy x=70% facing=left using=chair(sit)
      wearing: hair=ponytail(#73452a) top=hoodie(#d95966)
      props: chair@70%[seat] bed@25%(never used yet)[lie]
    [events]
      petted head (5 strokes)
      user says: "Hallo!"
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .vocab import DEFAULT_VOCAB, Vocab
from .world_model import WorldState

# event kinds
STARTUP = "startup"
USER_SAYS = "user_says"
NUDGE = "nudge"
PICKED_UP = "picked_up"
PUT_DOWN = "put_down"
CLICKED_PROP = "clicked_prop"
PETTED = "petted"
POKED = "poked"
MOUSE_NEAR = "mouse_near"
RANDOM_EVENT = "random_event"
IDLE = "idle"
UNKNOWN = "unknown"

# when several events arrive in one request, the most important one drives the reaction
PRIORITY = [STARTUP, USER_SAYS, NUDGE, PICKED_UP, PUT_DOWN, CLICKED_PROP, PETTED, POKED, MOUSE_NEAR,
            RANDOM_EVENT, IDLE, UNKNOWN]


@dataclass
class Event:
    kind: str
    raw: str
    data: Dict[str, Any] = field(default_factory=dict)

    @property
    def interactive(self) -> bool:
        """Caused by the user (as opposed to the client's own idle / random-event timer)."""
        return self.kind not in (IDLE, RANDOM_EVENT, UNKNOWN)


@dataclass
class SystemInfo:
    lang: Optional[str] = None            # "de" / "en" / None when the prompt does not say
    figure_h: Optional[int] = None        # pixels
    screen_w: Optional[int] = None        # pixels
    vocab: Vocab = DEFAULT_VOCAB


@dataclass
class ChatRequest:
    model: str
    stream: bool
    system: SystemInfo
    world: Optional[WorldState]
    events: List[Event]
    raw_user: str
    history_len: int                      # number of messages before the last user message (without system)
    options: Dict[str, Any] = field(default_factory=dict)

    @property
    def main_event(self) -> Event:
        for kind in PRIORITY:
            for e in self.events:
                if e.kind == kind:
                    return e
        return Event(UNKNOWN, "")

    def has(self, kind: str) -> bool:
        return any(e.kind == kind for e in self.events)

    def of(self, kind: str) -> List[Event]:
        return [e for e in self.events if e.kind == kind]


_LANGS = {"english": "en", "german": "de", "deutsch": "de", "french": "fr", "spanish": "es", "italian": "it"}


def parse_system(text: str) -> SystemInfo:
    info = SystemInfo(vocab=Vocab.from_system_prompt(text) if text else DEFAULT_VOCAB)
    m = re.search(r"Language:\s*speak\s+([A-Za-z]+)", text or "")
    if m:
        info.lang = _LANGS.get(m.group(1).lower(), m.group(1).lower()[:2])
    m = re.search(r"you are about (\d+) px tall", text or "")
    if m:
        info.figure_h = int(m.group(1))
    m = re.search(r"screen is about (\d+) px wide", text or "")
    if m:
        info.screen_w = int(m.group(1))
    return info


_EVENT_RULES = [
    (STARTUP, re.compile(r"^startup\b", re.I)),
    (USER_SAYS, re.compile(r'^user says:\s*"?(.*?)"?\s*$', re.I | re.S)),
    (NUDGE, re.compile(r"^the user nudges you awake", re.I)),
    (PICKED_UP, re.compile(r"^picked up\b", re.I)),
    (PUT_DOWN, re.compile(r"^put down at x=(-?\d+)", re.I)),
    (CLICKED_PROP, re.compile(r"^clicked prop (\S+)", re.I)),
    (PETTED, re.compile(r"^petted (\w+)(?: \((\d+) strokes?\))?", re.I)),
    (POKED, re.compile(r"^poked (\w+)", re.I)),
    (MOUSE_NEAR, re.compile(r"^the mouse pointer rests close", re.I)),
    (RANDOM_EVENT, re.compile(r"^random event:\s*(.*)$", re.I | re.S)),
    (IDLE, re.compile(r"^idle (\d+)s\.?\s*(.*)$", re.I | re.S)),
]


def parse_event(line: str) -> Event:
    s = line.strip()
    for kind, rx in _EVENT_RULES:
        m = rx.match(s)
        if not m:
            continue
        data: Dict[str, Any] = {}
        if kind == STARTUP:
            sm = re.search(r"screen (\d+)x(\d+)", s)
            if sm:
                data["screen_w"], data["screen_h"] = int(sm.group(1)), int(sm.group(2))
        elif kind == USER_SAYS:
            data["text"] = m.group(1)
        elif kind == PUT_DOWN:
            data["x"] = int(m.group(1))
        elif kind == CLICKED_PROP:
            data["prop"] = m.group(1)
        elif kind == PETTED:
            data["part"] = m.group(1).lower()
            data["strokes"] = int(m.group(2)) if m.group(2) else 3
        elif kind == POKED:
            data["part"] = m.group(1).lower()
        elif kind == RANDOM_EVENT:
            data["text"] = m.group(1)
        elif kind == IDLE:
            data["secs"] = int(m.group(1))
            data["text"] = m.group(2)
        return Event(kind, s, data)
    return Event(UNKNOWN, s)


def parse_user_message(text: str) -> "tuple[Optional[str], List[Event]]":
    """Split the client's message into the world block and the event list.

    Messages without ``[events]`` (e.g. a hand-written ``curl`` prompt) count as the user talking."""
    lines = text.splitlines()
    try:
        ev_i = next(i for i, ln in enumerate(lines) if ln.strip() == "[events]")
    except StopIteration:
        plain = text.strip()
        return None, ([Event(USER_SAYS, plain, {"text": plain})] if plain else [])
    world_text: Optional[str] = None
    try:
        w_i = next(i for i, ln in enumerate(lines) if ln.strip() == "[world]")
        world_text = "\n".join(lines[w_i + 1:ev_i])
    except StopIteration:
        pass
    events = [parse_event(ln) for ln in lines[ev_i + 1:] if ln.strip()]
    return world_text, events


def _content(msg: Dict[str, Any]) -> str:
    c = msg.get("content", "")
    if isinstance(c, list):                      # OpenAI style content parts
        return "".join(part.get("text", "") for part in c if isinstance(part, dict))
    return c if isinstance(c, str) else str(c)


def parse_chat_request(payload: Dict[str, Any], default_stream: bool = True) -> ChatRequest:
    """Build a :class:`ChatRequest` from the JSON of ``/api/chat`` (or an OpenAI chat completion)."""
    messages = payload.get("messages") or []
    system_text = "\n".join(_content(m) for m in messages if m.get("role") == "system")
    non_system = [m for m in messages if m.get("role") != "system"]
    last_user = next((m for m in reversed(non_system) if m.get("role") == "user"), None)
    raw = _content(last_user) if last_user else ""
    system = parse_system(system_text)
    world_text, events = parse_user_message(raw)
    world = WorldState.parse(world_text, system.screen_w or 1920) if world_text is not None else None
    stream = payload.get("stream")
    return ChatRequest(
        model=str(payload.get("model") or ""),
        stream=default_stream if stream is None else bool(stream),
        system=system, world=world, events=events, raw_user=raw,
        history_len=max(0, len(non_system) - 1),
        options=payload.get("options") or {},
    )


def parse_generate_request(payload: Dict[str, Any]) -> ChatRequest:
    """``/api/generate``: ``prompt`` (+ optional ``system``) instead of a message list."""
    msgs: List[Dict[str, Any]] = []
    if payload.get("system"):
        msgs.append({"role": "system", "content": payload["system"]})
    msgs.append({"role": "user", "content": payload.get("prompt", "")})
    return parse_chat_request({**payload, "messages": msgs})
