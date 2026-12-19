"""Sessions: one brain per client (by IP), created on the first request, dropped after a long silence."""
from __future__ import annotations

import logging
import threading
import time
from typing import Dict

from .brain import Brain
from .config import Config
from .protocol import ChatRequest

log = logging.getLogger("roommate.engine")

SESSION_TTL_S = 6 * 3600


class Session:
    def __init__(self, key: str, brain: Brain):
        self.key = key
        self.brain = brain
        self.lock = threading.Lock()
        self.last_seen = time.time()


class Engine:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.sessions: Dict[str, Session] = {}
        self._lock = threading.Lock()
        self._counter = 0

    def _session(self, key: str) -> Session:
        now = time.time()
        with self._lock:
            for k in [k for k, s in self.sessions.items() if now - s.last_seen > SESSION_TTL_S]:
                log.info("session %s expired", k)
                del self.sessions[k]
            s = self.sessions.get(key)
            if s is None:
                self._counter += 1
                seed = None if self.cfg.seed is None else self.cfg.seed + self._counter - 1
                s = Session(key, Brain(self.cfg, seed=seed, client=key))
                self.sessions[key] = s
                log.info("new session for %s", key)
            s.last_seen = now
            return s

    def reply(self, req: ChatRequest, client_key: str) -> str:
        s = self._session(client_key)
        with s.lock:
            text = s.brain.respond(req)
            summary = s.brain.summary()
        events = ", ".join(e.raw[:48] for e in req.events) or "-"
        log.info("%s | %s | %d lines | %s", client_key, events, text.count("\n"), summary)
        if self.cfg.verbose >= 1:
            for ln in text.splitlines():
                log.info("    > %s", ln)
        return text
