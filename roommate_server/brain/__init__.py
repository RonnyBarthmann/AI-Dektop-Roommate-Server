"""The NPC brain (placeholder - replaced by the real state machine in the next steps)."""
from __future__ import annotations

import random
from typing import Optional

from ..config import Config
from ..protocol import ChatRequest, STARTUP


class Brain:
    def __init__(self, cfg: Config, seed: Optional[int] = None, client: str = ""):
        self.cfg = cfg
        self.rng = random.Random(seed)
        self.client = client

    def respond(self, req: ChatRequest) -> str:
        if req.has(STARTUP):
            return "EMOTE happy\nSAY Hallo! Ich bin dein NPC-Mitbewohner.\nANIM wave\nWAKE 30\n"
        return "WAKE 30\n"

    def summary(self) -> str:
        return "stub"
