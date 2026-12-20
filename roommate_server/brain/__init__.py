"""The NPC brain: a state machine (BOOT -> SCENARIO -> LIFE <-> ACTIVITY, plus SLEEP / SULK / REACTION).

One :class:`Brain` per client. Each request is one *beat*: the brain looks at what happened (``startup``, a user event,
an ``idle`` tick or a ``random event``), advances or replaces the running activity (a generator, see ``activity.py``) and
returns command lines ending with ``WAKE n`` - the pause until the client asks again.
"""
from __future__ import annotations

import logging
import random
import re
import time
from typing import Dict, Optional

from ..config import Config
from ..content import Content
from ..protocol import IDLE, RANDOM_EVENT, STARTUP, UNKNOWN, ChatRequest
from ..props.base import REGISTRY
from ..vocab import DEFAULT_VOCAB
from ..world_model import PropInfo, WorldState
from . import acts_calm, acts_events, acts_props, acts_state, reactions, scenarios  # noqa: F401  (register)
from .activity import ACTIVITIES, EVENTS, event_id_for, idea_activity
from .ctx import Ctx
from .mind import Mind, hour_of, period_of

log = logging.getLogger("roommate.brain")

CIRCADIAN_OFF_PERIOD = "afternoon"


class Brain:
    def __init__(self, cfg: Config, seed: Optional[int] = None, client: str = ""):
        self.cfg = cfg
        self.rng = random.Random(seed)
        self.client = client
        self.content = Content(cfg.lang, self.rng)
        self.lang = cfg.lang
        self.vocab = DEFAULT_VOCAB
        self.screen_w = 1920
        self.figure_h = 238
        self.mind: Optional[Mind] = None
        self.known: Dict[str, PropInfo] = {}
        self.gen = None
        self.ctx: Optional[Ctx] = None
        self.act_id: Optional[str] = None
        self.last_done: Dict[str, float] = {}
        self.state = "BOOT"
        self.started = False
        self.beats = 0

    # ------------------------------------------------------------------------------------------------------
    def period(self, now: float) -> str:
        return period_of(hour_of(now)) if self.cfg.circadian else CIRCADIAN_OFF_PERIOD

    def _learn_system(self, req: ChatRequest) -> None:
        si = req.system
        self.vocab = si.vocab
        if si.screen_w:
            self.screen_w = si.screen_w
        for e in req.events:
            if e.kind == STARTUP and e.data.get("screen_w"):
                self.screen_w = e.data["screen_w"]
        if si.figure_h:
            self.figure_h = si.figure_h
        lang = si.lang or self.cfg.lang
        if lang != self.lang:
            self.lang = lang
            self.content = Content(lang, self.rng)

    def _world(self, req: ChatRequest) -> WorldState:
        w = req.world or WorldState()
        w.screen_w = self.screen_w
        for name in list(self.known):
            if name not in w.props:
                del self.known[name]
        for name, p in w.props.items():
            k = self.known.get(name)
            if k is not None:
                p.kind, p.width_px, p.height_px, p.scale, p.facing = k.kind, k.width_px, k.height_px, k.scale, k.facing
                continue
            base = re.sub(r"\d+$", "", name)
            d = REGISTRY.get(base)
            if d is not None:
                b = d.build()
                sc = max(0.3, min(3.0, self.figure_h / 238.0))
                p.kind, p.width_px, p.height_px, p.scale = base, b.width_px, b.height_px, sc
        return w

    def _remember(self, c: Ctx) -> None:
        for name, p in c.w.props.items():
            if p.kind:
                self.known[name] = PropInfo(name=name, x=p.x, anchors=set(p.anchors), kind=p.kind, width_px=p.width_px,
                                            height_px=p.height_px, scale=p.scale, facing=p.facing)

    # ------------------------------------------------------------------------------------------------------
    def respond(self, req: ChatRequest) -> str:
        try:
            return self._respond(req)
        except Exception:                                   # a bug must never kill the roommate
            log.exception("brain error - resetting activity")
            self.gen = None
            self.act_id = None
            return "WAKE 30\n"

    def _respond(self, req: ChatRequest) -> str:
        now = time.time()
        self._learn_system(req)
        if self.mind is None:
            self.mind = Mind(now)
        self.mind.tick(now)
        world = self._world(req)
        if self.ctx is None:
            self.ctx = Ctx(self, world, now)
        c = self.ctx
        c.begin_beat(world, now)
        self.beats += 1
        ev = req.main_event

        if ev.kind == STARTUP:
            self._start_scenario(c)
        elif ev.interactive:
            self._interactive(c, ev)
        elif ev.kind == RANDOM_EVENT:
            self._random_event(c, ev)
        else:
            if not self.started:
                self.started = True
                self._rejoin(c)
            else:
                self._advance(c, ev)
        self.started = True
        self._remember(c)
        if c.s.wake_s is None:
            c.s.wake(c.pause or self.rng.uniform(8, 15))
        return c.s.text()

    # --- states -------------------------------------------------------------------------------------------
    def _begin(self, c: Ctx, gen, act_id: str, state: str) -> None:
        self.gen, self.act_id, self.state = gen, act_id, state

    def _start_scenario(self, c: Ctx) -> None:
        self._cancel()
        c.mind.sleeping = c.mind.sulking = False
        sc = scenarios.choose(self.rng, c.period, c.now, len(c.w.props), self.cfg.scenario)
        log.info("scenario %s", sc.id)
        self._begin(c, scenarios.run(c, sc), "scenario:" + sc.id, "SCENARIO")
        self._step(c)

    def _rejoin(self, c: Ctx) -> None:
        c.s.emote("happy")
        c.say_now("rejoin")
        c.s.anim("wave")
        self.state = "LIFE"
        c.dwell(8, 14)

    def _cancel(self) -> None:
        if self.gen is not None:
            try:
                self.gen.close()
            except Exception:
                pass
        self.gen = None
        self.act_id = None

    def _interactive(self, c: Ctx, ev) -> None:
        asleep = c.mind.sleeping or c.w.sleeping
        harmless = ev.kind == "mouse_near" and (asleep or c.mind.sulking)
        prev = self.act_id
        if not harmless:
            self._cancel()
            self.state = "REACTION"
        follow = reactions.react(self, c, ev, prev)
        if follow == "keep" or harmless:
            c.dwell(20, 40) if self.gen is not None else c.dwell(10, 16)
            return
        if follow == "sulk":
            self._begin(c, ACTIVITIES["sulk"].fn(c), "sulk", "SULK")
            self._step(c, quiet_start=True)
            return
        if follow and follow in ACTIVITIES:
            self.last_done.pop(follow, None)
            self._begin(c, ACTIVITIES[follow].fn(c), follow, "ACTIVITY")
            c.dwell(6, 9)
            return                      # the activity starts on the next tick (the reaction line comes first)
        self.state = "LIFE"
        c.dwell(10, 18)

    def _random_event(self, c: Ctx, ev) -> None:
        if c.mind.sleeping or c.mind.sulking or c.w.sleeping or self.state == "SCENARIO":
            return self._advance(c, ev)
        eid = event_id_for(ev.data.get("text", ""))
        fn = EVENTS.get(eid) if eid else None
        if fn is None:
            return self._advance(c, ev)
        self._cancel()
        self._begin(c, fn(c), "event:" + eid, "EVENT")
        self._step(c)

    def _advance(self, c: Ctx, ev) -> None:
        if self.gen is None:
            aid = self._choose(c, ev.data.get("text", "") if ev.kind == IDLE else "")
            if aid is None:
                return self._rest(c)
            self._begin(c, ACTIVITIES[aid].fn(c), aid, "ACTIVITY")
        self._step(c)

    def _step(self, c: Ctx, quiet_start: bool = False) -> None:
        """Run the generator up to its next yield (= end of this beat)."""
        try:
            next(self.gen)
        except StopIteration:
            aid = self.act_id or ""
            self.last_done[aid.split(":")[-1]] = c.now
            self.gen = None
            self.act_id = None
            self.state = "LIFE"
            if c.s.empty() or c.pause == 0:
                self._rest(c, thought=c.s.empty())
            else:
                c.dwell(20, 50)
            return
        if c.pause == 0:
            c.dwell(5, 8)

    def _rest(self, c: Ctx, thought: bool = True) -> None:
        """Nothing to do: an occasional thought, then a long pause."""
        m = c.mind
        if thought and not c.s.said:
            if self.cfg.meta_jokes and c.chance(0.08):
                c.say("meta.joke", 1.0)
            elif c.chance(0.06):
                c.say("chatter.hint", 1.0)
            else:
                if m.tired:
                    pool = "idle.sleepy"
                elif c.period in ("late", "night"):
                    pool = "idle.late"
                elif m.seconds_since_user(c.now) > 1800:
                    pool = "idle.user_away"
                elif c.period in ("early", "morning") and c.chance(0.5):
                    pool = "idle.morning"
                elif c.period == "evening" and c.chance(0.5):
                    pool = "idle.evening"
                elif m.mood > 0.75 and c.chance(0.5):
                    pool = "idle.happy"
                elif c.chance(0.3):
                    pool = "idle.bored"
                else:
                    pool = "idle.thought"
                (c.say if c.chance(0.5) else c.think)(pool, 0.5)
        if len(c.w.props) > 15 and c.chance(0.5):
            c.tidy_one()
        if c.w.pose != "stand" and not c.w.using and not c.w.holding:
            c.s.pose("stand")
        c.dwell(20, 55)

    # --- choosing -----------------------------------------------------------------------------------------
    def _choose(self, c: Ctx, idle_text: str) -> Optional[str]:
        m = c.mind
        unused = {p.kind for p in c.w.props.values() if p.never_used and p.kind}
        idea = idea_activity(idle_text) if idle_text else None
        weights = {}
        for aid, act in ACTIVITIES.items():
            wgt = act.score(c, c.now, self.last_done, unused)
            if wgt <= 0:
                continue
            if aid == idea:
                wgt *= 2.5
            if m.sleepy_override and act.kind == "sleep":
                wgt *= 3
            weights[aid] = wgt
        if not weights:
            return None
        if self.rng.random() < 0.18 and len(c.w.props) > 0:        # sometimes just idle (it is an idle NPC after all)
            return None
        r = self.rng.uniform(0, sum(weights.values()))
        for aid, wgt in weights.items():
            r -= wgt
            if r <= 0:
                return aid
        return next(iter(weights))

    def summary(self) -> str:
        m = self.mind.describe() if self.mind else "-"
        return f"{self.state} act={self.act_id or '-'} props={len(self.known)} {m}"
