"""Text data sets: ``content/<lang>.lines``.

Format::

    # comment
    [key.name]
    first line the NPC may say
    second line        (placeholders: {name} - filled by the caller, unknown ones stay as they are)

``Content.pick("poked.head")`` returns a random line of the pool and avoids repeating recent ones.
Several keys can be given as a fallback chain: ``pick(["poked.head.angry", "poked.head", "poked"])``.
Missing keys in the requested language fall back to German, then English.
"""
from __future__ import annotations

import random
import re
from collections import deque
from pathlib import Path
from typing import Deque, Dict, Iterable, List, Optional, Sequence, Union

CONTENT_DIR = Path(__file__).with_name("content")
FALLBACK_LANGS = ("de", "en")


def parse_lines_file(text: str) -> Dict[str, List[str]]:
    pools: Dict[str, List[str]] = {}
    key: Optional[str] = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[([A-Za-z0-9_.\-]+)\]", line)
        if m:
            key = m.group(1)
            pools.setdefault(key, [])
        elif key is not None:
            pools[key].append(line)
    return pools


class _Safe(dict):
    def __missing__(self, k: str) -> str:
        return "{" + k + "}"


def load_pools(lang: str) -> Dict[str, List[str]]:
    """All ``content/<lang>/*.lines`` files (sorted) and ``content/<lang>.lines`` merged; same key = lines appended."""
    files = sorted((CONTENT_DIR / lang).glob("*.lines")) if (CONTENT_DIR / lang).is_dir() else []
    single = CONTENT_DIR / f"{lang}.lines"
    if single.exists():
        files.insert(0, single)
    pools: Dict[str, List[str]] = {}
    for f in files:
        for k, v in parse_lines_file(f.read_text(encoding="utf-8")).items():
            pools.setdefault(k, []).extend(v)
    return pools


_CACHE: Dict[str, Dict[str, List[str]]] = {}


def pools_for(lang: str) -> Dict[str, List[str]]:
    if lang not in _CACHE:
        _CACHE[lang] = load_pools(lang)
    return _CACHE[lang]


class Content:
    def __init__(self, lang: str, rng: random.Random):
        self.lang = lang
        self.rng = rng
        self.chain = [lang] + [l for l in FALLBACK_LANGS if l != lang]
        self._recent: Dict[str, Deque[str]] = {}

    def pool(self, key: str) -> List[str]:
        for lang in self.chain:
            p = pools_for(lang).get(key)
            if p:
                return p
        return []

    def has(self, key: str) -> bool:
        return bool(self.pool(key))

    def pick(self, keys: Union[str, Sequence[str]], **fmt: object) -> Optional[str]:
        """First existing pool of ``keys`` -> random line (not one of the last few picks)."""
        for key in ([keys] if isinstance(keys, str) else keys):
            pool = self.pool(key)
            if not pool:
                continue
            recent = self._recent.setdefault(key, deque(maxlen=max(1, min(6, len(pool) - 1))))
            choices = [l for l in pool if l not in recent] or pool
            line = self.rng.choice(choices)
            recent.append(line)
            return line.format_map(_Safe(fmt)) if "{" in line else line
        return None

    # keyword spotting for user messages (kw.* pools hold lower-case words / phrases) ---------------------------
    def classify(self, text: str) -> str:
        """greeting | farewell | thanks | praise | insult | quiet | love | question | long | generic"""
        t = " " + re.sub(r"[^\w\s?!]", " ", text.lower()) + " "
        for cls in ("quiet", "farewell", "thanks", "love", "insult", "praise", "greeting"):
            for lang in self.chain:
                for kw in pools_for(lang).get("kw." + cls, []):
                    if (" " + kw.lower() + " ") in t or (len(kw) >= 5 and kw.lower() in t):
                        return cls
        if "?" in text:
            return "question"
        return "long" if len(text) > 120 else "generic"

    @staticmethod
    def all_keys(lang: str) -> Iterable[str]:
        return pools_for(lang).keys()
