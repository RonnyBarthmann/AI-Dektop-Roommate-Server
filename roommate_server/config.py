"""Run-time configuration (command line / environment)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

MODEL_FAMILY = "roommate-npc"


@dataclass
class Config:
    host: str = "127.0.0.1"
    port: int = 11434
    lang: str = "de"                       # used when the client's system prompt does not name a language
    scenario: Optional[str] = None         # force a start scenario (None = choose by time of day / weekday / luck)
    seed: Optional[int] = None             # reproducible behaviour (tests)
    chattiness: float = 1.0                # 0 = (almost) silent ... 2 = chatterbox
    lively: float = 1.0                    # 0.5 = lazy ... 2 = busy bee (shorter pauses between activities)
    circadian: bool = True                 # sleepy at night, lively by day (server's local time)
    meta_jokes: bool = True                # the NPC jokes about being "just a script"
    stream_delay: float = 0.03             # seconds between streamed lines (0 = all at once)
    think_delay: float = 0.0               # artificial "thinking" time before the first line
    model_name: str = MODEL_FAMILY
    ollama_version: str = "0.13.0"         # what GET /api/version claims
    verbose: int = 0                       # 0 = one line per request, 1 = + script, 2 = + request details

    @property
    def model_tag(self) -> str:
        return f"{self.model_name}:latest"
