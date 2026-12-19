"""Words the client understands: emotions, poses, animations, wardrobe.

The defaults mirror ``src/figure.c`` / ``src/figphys.c`` of the client. At run time the lists are read from the
client's system prompt (:meth:`Vocab.from_system_prompt`), so the server keeps working when the client learns new words.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

DEFAULT_EMOTIONS = ("neutral", "happy", "sad", "angry", "surprised", "sleepy", "blush", "love", "smug", "wink",
                    "worried", "laugh")
DEFAULT_POSES = ("stand", "sit", "sit_floor", "kneel", "lie", "sleep", "crouch", "hug_self", "arms_up", "point",
                 "think", "hands_hips", "bow", "sad", "shrug", "lean", "hold", "dangle")
DEFAULT_ANIMS = ("wave", "dance", "stretch", "yawn", "clap", "nod", "shake_head", "laugh", "bow_down", "jump",
                 "spin", "cheer", "poke")
DEFAULT_WARDROBE: Dict[str, Tuple[str, ...]] = {
    "hair": ("none", "short", "bob", "long", "ponytail", "twintails", "bun"),
    "top": ("none", "tshirt", "longsleeve", "hoodie", "tank", "dress"),
    "bottom": ("none", "shorts", "jeans", "skirt"),
    "shoes": ("none", "sneakers", "boots"),
    "hat": ("none", "beanie", "cap", "catears"),
    "glasses": ("none", "round", "square", "sun"),
    "accessory": ("none", "scarf", "headphones", "bow", "tie"),
}
SLOTS = tuple(DEFAULT_WARDROBE)

# poses the server must never emit on its own (set by the client itself while carrying / holding)
INTERNAL_POSES = frozenset({"dangle", "hold"})


@dataclass(frozen=True)
class Vocab:
    emotions: Tuple[str, ...] = DEFAULT_EMOTIONS
    poses: Tuple[str, ...] = DEFAULT_POSES
    anims: Tuple[str, ...] = DEFAULT_ANIMS
    wardrobe: Dict[str, Tuple[str, ...]] = field(default_factory=lambda: dict(DEFAULT_WARDROBE))

    # -- queries -------------------------------------------------------------------------------------------
    def emotion(self, name: str, fallback: str = "neutral") -> str:
        return name if name in self.emotions else (fallback if fallback in self.emotions else self.emotions[0])

    def pose(self, name: str, fallback: str = "stand") -> str:
        return name if name in self.poses else fallback

    def anim(self, name: str, fallback: Optional[str] = None) -> Optional[str]:
        """Valid animation name, the fallback, or ``None`` when neither exists (caller then skips it)."""
        if name in self.anims:
            return name
        if fallback and fallback in self.anims:
            return fallback
        return None

    def has_style(self, slot: str, style: str) -> bool:
        return style in self.wardrobe.get(slot, ())

    # -- construction --------------------------------------------------------------------------------------
    @classmethod
    def from_system_prompt(cls, text: str) -> "Vocab":
        """Read the lists the client prints in its ``== VALUES ==`` section; missing parts keep the defaults."""
        def words(label: str, default: Tuple[str, ...]) -> Tuple[str, ...]:
            m = re.search(r"^%s:[ \t]*(.+)$" % re.escape(label), text, re.M)
            found = tuple(w for w in m.group(1).split() if re.fullmatch(r"[A-Za-z_]+", w)) if m else ()
            return found or default

        wardrobe = dict(DEFAULT_WARDROBE)
        for m in re.finditer(r"^[ \t]+(hair|top|bottom|shoes|hat|glasses|accessory):[ \t]*(.+)$", text, re.M):
            styles = tuple(w for w in m.group(2).split() if re.fullmatch(r"[A-Za-z_]+", w))
            if styles:
                wardrobe[m.group(1)] = styles
        return cls(
            emotions=words("emotions", DEFAULT_EMOTIONS),
            poses=words("poses", DEFAULT_POSES),
            anims=words("animations", DEFAULT_ANIMS),
            wardrobe=wardrobe,
        )


DEFAULT_VOCAB = Vocab()
