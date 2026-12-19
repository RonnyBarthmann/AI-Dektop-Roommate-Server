"""Python port of the client's prop drawing language (``src/props.c``).

It is used to

* **lint** every prop shipped with the server (the client silently ignores broken lines - we do not want that),
* **measure** props (bounding box in pixels) for the layout planner, and
* **mirror** props horizontally, so one drawing can face left *and* right.

Coordinates: pixels, origin = bottom centre of the prop, x to the right, y UP.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

# limits of the client (props.h / cmd.c)
MAX_PROP_OPS = 400
MAX_PROP_POINTS = 64
MAX_TOKENS_PER_LINE = 48
MAX_LINE_LEN = 1000

COLOR_NAMES = {
    "black", "white", "red", "green", "blue", "yellow", "orange", "purple", "pink", "brown", "gray", "grey", "cyan",
    "magenta", "beige", "gold", "silver", "navy", "teal", "lime", "maroon", "olive", "turquoise", "violet",
    "lavender", "mint", "peach", "cream", "tan", "darkbrown", "lightbrown", "darkgray", "lightgray", "darkgreen",
    "lightblue", "darkblue", "skin", "wood", "transparent",
}

_HEX_RE = re.compile(r"^[0-9a-fA-F]+$")


def color_ok(s: str) -> bool:
    """True if the client's ``color_parse`` accepts ``s``."""
    if not s:
        return False
    if s[0] == "#":
        h = s[1:]
        return len(h) in (3, 4, 6, 8) and bool(_HEX_RE.match(h))
    if s.lower() in COLOR_NAMES:
        return True
    return len(s) in (3, 6) and bool(_HEX_RE.match(s))


# name -> (type, min numbers, max numbers)
OPS: Dict[str, Tuple[str, int, int]] = {
    "rect": ("rect", 4, 4), "box": ("rect", 4, 4), "square": ("rect", 4, 4),
    "rrect": ("rrect", 4, 4), "roundrect": ("rrect", 4, 4),
    "circle": ("circle", 3, 3), "dot": ("circle", 3, 3),
    "ellipse": ("ellipse", 4, 4), "oval": ("ellipse", 4, 4),
    "line": ("line", 4, 4),
    "poly": ("poly", 6, MAX_PROP_POINTS * 2), "polygon": ("poly", 6, MAX_PROP_POINTS * 2),
    "triangle": ("poly", 6, MAX_PROP_POINTS * 2),
    "curve": ("curve", 6, 8), "bezier": ("curve", 6, 8), "path": ("curve", 6, 8),
    "arc": ("arc", 5, 5),
    "text": ("text", 2, 2), "label": ("text", 2, 2),
}

# attribute names the client understands (everything else is silently ignored by it -> we flag it)
_ATTR_ALIASES = {
    "fill": "fill", "color": "fill", "colour": "fill", "bg": "fill",
    "stroke": "stroke", "outline": "stroke", "border": "stroke",
    "sw": "sw", "width": "sw", "stroke_width": "sw", "lw": "sw",
    "alpha": "alpha", "opacity": "alpha",
    "r": "r", "radius": "r", "round": "r",
    "size": "size", "fontsize": "size",
    "rot": "rot", "rotate": "rot", "angle": "rot",
    "lin": "lin", "gradient": "lin", "grad": "lin",
    "pattern": "pattern", "texture": "pattern",
}
_PATTERNS = ("stripe", "dot", "check", "grid", "plaid")


class DslError(ValueError):
    """Raised by :func:`parse_prop` when strict checking finds a problem."""


def tokenize(line: str) -> List[str]:
    """Split a line like the client does: whitespace separated, quoted parts stay together."""
    toks: List[str] = []
    i, n = 0, len(line)
    while i < n:
        while i < n and line[i].isspace():
            i += 1
        if i >= n:
            break
        if line[i] in "\"'":
            q = line[i]
            j = line.find(q, i + 1)
            if j < 0:
                j = n
            toks.append(line[i + 1:j])
            i = j + 1
            continue
        j = i
        buf = []
        while j < n and not line[j].isspace():
            if line[j] == "=" and j + 1 < n and line[j + 1] in "\"'":
                q = line[j + 1]
                k = line.find(q, j + 2)
                if k < 0:
                    k = n
                buf.append("=" + line[j + 2:k])
                j = k + 1
                break
            buf.append(line[j])
            j += 1
        toks.append("".join(buf))
        i = j
    return toks


def parse_num(s: str) -> Optional[float]:
    """Number as accepted by the client (optional ``px`` / ``deg`` suffix)."""
    if not s:
        return None
    for suffix in ("px", "deg", ","):
        if s.endswith(suffix) and len(s) > len(suffix):
            s = s[: -len(suffix)]
            break
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


@dataclass
class Op:
    type: str
    nums: List[float]
    attrs: Dict[str, str] = field(default_factory=dict)
    text: str = ""
    layer: str = "back"
    raw: str = ""


@dataclass
class ParsedProp:
    ops: List[Op] = field(default_factory=list)
    anchors: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    facing: str = "right"
    bbox: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0)   # minx, miny, maxx, maxy

    @property
    def width(self) -> float:
        return self.bbox[2] - self.bbox[0]

    @property
    def height(self) -> float:
        return self.bbox[3] - self.bbox[1]

    @property
    def centre_x(self) -> float:
        return (self.bbox[0] + self.bbox[2]) / 2.0


_ANCHOR_NAMES = {
    "seat": "seat", "sit": "seat", "lie": "lie", "bed": "lie", "lay": "lie",
    "top": "top", "stand": "top", "surface": "top", "hold": "hold", "grip": "hold", "handle": "hold",
}


def _check_attr(key: str, val: str, problems: List[str], raw: str) -> None:
    k = _ATTR_ALIASES.get(key.lower())
    if k is None:
        problems.append(f"unknown attribute '{key}' in: {raw}")
        return
    if k in ("fill", "stroke"):
        if val.lower() != "none" and not color_ok(val):
            problems.append(f"bad color '{val}' for {key} in: {raw}")
    elif k in ("sw", "alpha", "r", "size", "rot"):
        if parse_num(val) is None:
            problems.append(f"bad number '{val}' for {key} in: {raw}")
    elif k == "lin":
        parts = val.split(",")
        if len(parts) < 2 or not color_ok(parts[0]) or not color_ok(parts[1]) or (len(parts) == 3 and parse_num(parts[2]) is None):
            problems.append(f"bad gradient '{val}' (want lin=c1,c2[,angle]) in: {raw}")
    elif k == "pattern":
        parts = val.split(",")
        if not parts[0].lower().startswith(_PATTERNS):
            problems.append(f"bad pattern '{parts[0]}' in: {raw}")
        if len(parts) >= 2 and not color_ok(parts[1]):
            problems.append(f"bad pattern color '{parts[1]}' in: {raw}")
        if len(parts) >= 3 and parse_num(parts[2]) is None:
            problems.append(f"bad pattern size '{parts[2]}' in: {raw}")


def parse_prop(lines: Sequence[str], strict: bool = True) -> ParsedProp:
    """Parse the drawing lines of one prop (without the ``PROP`` header and ``END``).

    With ``strict`` every problem raises :class:`DslError` (all problems listed in the message)."""
    p = ParsedProp()
    problems: List[str] = []
    layer = "back"
    minx = miny = 1e9
    maxx = maxy = -1e9

    def add(x: float, y: float) -> None:
        nonlocal minx, miny, maxx, maxy
        minx, maxx = min(minx, x), max(maxx, x)
        miny, maxy = min(miny, y), max(maxy, y)

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if len(line) > MAX_LINE_LEN:
            problems.append(f"line longer than {MAX_LINE_LEN} chars: {line[:40]}...")
        toks = tokenize(line)
        if len(toks) > MAX_TOKENS_PER_LINE:
            problems.append(f"more than {MAX_TOKENS_PER_LINE} tokens (client limit): {line[:40]}...")
        cmd = toks[0].rstrip(":").lower()
        if cmd == "layer" and len(toks) >= 2:
            layer = "front" if toks[1].lower() in ("front", "over", "top") else "back"
            continue
        if cmd == "facing" and len(toks) >= 2:
            p.facing = "left" if toks[1].lower() == "left" else "right"
            continue
        if cmd == "anchor":
            if len(toks) >= 4 and toks[1].lower() in _ANCHOR_NAMES and parse_num(toks[2]) is not None and parse_num(toks[3]) is not None:
                p.anchors[_ANCHOR_NAMES[toks[1].lower()]] = (parse_num(toks[2]), parse_num(toks[3]))  # type: ignore[arg-type]
            else:
                problems.append(f"bad anchor line: {line}")
            continue
        spec = OPS.get(cmd)
        if spec is None:
            problems.append(f"unknown drawing command '{cmd}': {line}")
            continue
        typ, lo, hi = spec
        nums: List[float] = []
        ti = 1
        while ti < len(toks) and len(nums) < hi:
            v = parse_num(toks[ti])
            if v is None:
                break
            nums.append(v)
            ti += 1
        if len(nums) < lo:
            problems.append(f"'{cmd}' needs {lo} numbers, got {len(nums)}: {line}")
            continue
        if typ == "curve" and len(nums) not in (6, 8):
            problems.append(f"'curve' wants 6 or 8 numbers, got {len(nums)}: {line}")
            continue
        if typ == "poly" and (len(nums) % 2 or len(nums) // 2 > MAX_PROP_POINTS):
            problems.append(f"'poly' wants an even number of coordinates (max {MAX_PROP_POINTS} points): {line}")
            continue
        text = ""
        if typ == "text":
            if ti >= len(toks):
                problems.append(f"'text' needs a string: {line}")
                continue
            text = toks[ti]
            ti += 1
        op = Op(typ, nums, text=text, layer=layer, raw=line)
        for t in toks[ti:]:
            if "=" in t:
                k, v = t.split("=", 1)
                _check_attr(k, v, problems, line)
                op.attrs[_ATTR_ALIASES.get(k.lower(), k.lower())] = v
            elif color_ok(t) or parse_num(t) is not None:
                pass                                           # bare colour / stroke width
            else:
                problems.append(f"cannot understand '{t}' in: {line}")
        p.ops.append(op)
        # bounding box (local coordinates)
        sw = parse_num(op.attrs.get("sw", "0")) or 0.0
        has_stroke = "stroke" in op.attrs and op.attrs["stroke"].lower() != "none"
        pad = (sw if sw > 0 else 2.0) * 0.5 if has_stroke else 0.0
        n = nums
        if typ in ("rect", "rrect"):
            add(n[0] - pad, n[1] - pad); add(n[0] + n[2] + pad, n[1] + n[3] + pad)
        elif typ in ("circle", "arc"):
            add(n[0] - n[2] - pad, n[1] - n[2] - pad); add(n[0] + n[2] + pad, n[1] + n[2] + pad)
        elif typ == "ellipse":
            add(n[0] - n[2] - pad, n[1] - n[3] - pad); add(n[0] + n[2] + pad, n[1] + n[3] + pad)
        elif typ == "line":
            sw2 = (sw if sw > 0 else 3.0) * 0.5
            add(n[0] - sw2, n[1] - sw2); add(n[2] + sw2, n[3] + sw2); add(n[0] + sw2, n[1] + sw2); add(n[2] - sw2, n[3] - sw2)
        elif typ == "curve":
            pts = n if len(n) == 8 else n[:2] + n[2:4] + n[4:6]
            for i in range(0, len(pts) - 1, 2):
                add(pts[i], pts[i + 1])
        elif typ == "poly":
            for i in range(0, len(n) - 1, 2):
                add(n[i] - pad, n[i + 1] - pad); add(n[i] + pad, n[i + 1] + pad)
        elif typ == "text":
            size = parse_num(op.attrs.get("size", "20")) or 20.0
            add(n[0], n[1] - size * 0.25); add(n[0] + size * 0.6 * len(text), n[1] + size)

    if len(p.ops) > MAX_PROP_OPS:
        problems.append(f"{len(p.ops)} drawing ops (client limit {MAX_PROP_OPS})")
    if not p.ops:
        problems.append("prop has no drawing ops")
        minx, miny, maxx, maxy = -20.0, 0.0, 20.0, 40.0
    p.bbox = (minx, miny, maxx, maxy)
    if strict and problems:
        raise DslError("; ".join(problems))
    return p


# ---------------------------------------------------------------------------------------------------------------
# mirroring
# ---------------------------------------------------------------------------------------------------------------

def _fmt(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def mirror_lines(lines: Sequence[str]) -> List[str]:
    """Return the drawing mirrored at x = 0 (``facing`` flips, anchors and angles follow)."""
    out: List[str] = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            out.append(raw)
            continue
        toks = tokenize(line)
        cmd = toks[0].rstrip(":").lower()
        if cmd == "facing" and len(toks) >= 2:
            out.append("facing " + ("right" if toks[1].lower() == "left" else "left"))
            continue
        if cmd == "layer":
            out.append(line)
            continue
        if cmd == "anchor" and len(toks) >= 4:
            x = parse_num(toks[2])
            out.append(f"anchor {toks[1]} {_fmt(-x if x is not None else 0)} {toks[3]}")
            continue
        spec = OPS.get(cmd)
        if spec is None:
            out.append(line)
            continue
        typ, _lo, hi = spec
        nums: List[float] = []
        ti = 1
        while ti < len(toks) and len(nums) < hi:
            v = parse_num(toks[ti])
            if v is None:
                break
            nums.append(v)
            ti += 1
        text = None
        if typ == "text" and ti < len(toks):
            text = toks[ti]
            ti += 1
        if typ in ("rect", "rrect"):
            nums[0] = -(nums[0] + nums[2])
        elif typ in ("circle", "ellipse"):
            nums[0] = -nums[0]
        elif typ == "line":
            nums[0], nums[2] = -nums[0], -nums[2]
        elif typ == "poly" or typ == "curve":
            for i in range(0, len(nums) - 1, 2):
                nums[i] = -nums[i]
        elif typ == "arc":
            a0, a1 = nums[3], nums[4]
            nums[0] = -nums[0]
            nums[3], nums[4] = 180.0 - a1, 180.0 - a0
        elif typ == "text":
            nums[0] = -nums[0]
        rest: List[str] = []
        for t in toks[ti:]:
            if "=" in t:
                k, v = t.split("=", 1)
                kk = _ATTR_ALIASES.get(k.lower())
                if kk == "rot":
                    f = parse_num(v)
                    v = _fmt(-f) if f is not None else v
                elif kk == "lin":
                    parts = v.split(",")
                    ang = parse_num(parts[2]) if len(parts) == 3 else 90.0
                    ang = 90.0 if ang is None else ang
                    v = ",".join(parts[:2] + [_fmt(180.0 - ang)])
                rest.append(f"{k}={_quote(v)}")
            else:
                rest.append(t)
        head = [cmd] + [_fmt(x) for x in nums]
        if text is not None:
            head.append(f'"{text}"')
        out.append(" ".join(head + rest))
    return out


def _quote(v: str) -> str:
    return f'"{v}"' if " " in v else v


def to_dsl(name: str, lines: Sequence[str], at: Optional[float] = None, scale: Optional[float] = None) -> str:
    """Render a complete ``PROP name … END`` block."""
    head = f"PROP {name}"
    if at is not None:
        head += f" at={_fmt(at)}"
    if scale is not None and abs(scale - 1.0) > 0.01:
        head += f" scale={_fmt(scale)}"
    return "\n".join([head] + [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")] + ["END"])
