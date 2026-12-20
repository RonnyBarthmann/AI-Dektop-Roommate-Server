"""The NPC's inner life: a handful of numbers that drift over time and steer which activity she picks."""
from __future__ import annotations

import math
from collections import deque
from datetime import datetime
from typing import Deque, Optional


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def period_of(hour: float) -> str:
    """night | early | morning | noon | afternoon | evening | late"""
    if hour < 5:
        return "night"
    if hour < 7:
        return "early"
    if hour < 11:
        return "morning"
    if hour < 14:
        return "noon"
    if hour < 18:
        return "afternoon"
    if hour < 22:
        return "evening"
    return "late"


GREET_KEY = {"night": "night", "early": "morning", "morning": "morning", "noon": "noon", "afternoon": "afternoon",
             "evening": "evening", "late": "night"}


class Mind:
    def __init__(self, now: float):
        self.energy = 0.85          # 0 exhausted .. 1 fresh   (falls while awake, recovers while asleep)
        self.mood = 0.7             # 0 gloomy .. 1 cheerful
        self.affection = 0.3        # grows with petting and friendly words
        self.annoyance = 0.0        # grows with pokes, fades in a couple of minutes
        self.sleeping = False
        self.sulking = False
        self.quiet_until = 0.0
        self.last_user = now        # last time the user did anything
        self.last_tick = now
        self.pokes: Deque[float] = deque(maxlen=12)
        self.sleepy_override = False   # woken at night: wants to go back to bed soon

    # ------------------------------------------------------------------------------------------------------
    def tick(self, now: float) -> None:
        dt = max(0.0, min(3600.0, now - self.last_tick))
        self.last_tick = now
        if self.sleeping:
            self.energy = clamp(self.energy + dt / 2400.0)           # ~40 min of sleep = full
        else:
            self.energy = clamp(self.energy - dt / 14400.0)           # ~2.5 h awake = empty
        self.annoyance = clamp(self.annoyance * math.exp(-dt / 150.0))
        self.mood += (0.65 - self.mood) * (1 - math.exp(-dt / 900.0))
        self.affection = clamp(self.affection - dt / 36000.0 * 0.1, 0.1, 1.0)

    def quiet(self, now: float) -> bool:
        return now < self.quiet_until

    # events ------------------------------------------------------------------------------------------------
    def user_active(self, now: float) -> None:
        self.last_user = now

    def poked(self, now: float) -> int:
        """Register a poke; returns how many pokes happened in the last 45 seconds (including this one)."""
        self.pokes.append(now)
        self.annoyance = clamp(self.annoyance + 0.2)
        self.mood = clamp(self.mood - 0.05)
        return sum(1 for t in self.pokes if now - t <= 45.0)

    def petted(self, strokes: int) -> None:
        self.affection = clamp(self.affection + 0.02 * min(strokes, 10))
        self.annoyance = clamp(self.annoyance - 0.12 * min(strokes, 5))
        self.mood = clamp(self.mood + 0.04)

    def praised(self) -> None:
        self.affection = clamp(self.affection + 0.05)
        self.mood = clamp(self.mood + 0.1)

    def insulted(self) -> None:
        self.annoyance = clamp(self.annoyance + 0.3)
        self.mood = clamp(self.mood - 0.15)

    # derived -----------------------------------------------------------------------------------------------
    @property
    def tired(self) -> bool:
        return self.energy < 0.3

    @property
    def lively(self) -> bool:
        return self.energy > 0.6

    def seconds_since_user(self, now: float) -> float:
        return now - self.last_user

    def describe(self) -> str:
        return (f"energy={self.energy:.2f} mood={self.mood:.2f} love={self.affection:.2f} "
                f"annoyed={self.annoyance:.2f}")


def hour_of(ts: float) -> float:
    d = datetime.fromtimestamp(ts)
    return d.hour + d.minute / 60.0
