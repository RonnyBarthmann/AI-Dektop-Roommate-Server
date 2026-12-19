"""Lint every registered prop: valid DSL, anchors that match the tags, sane size, working mirroring."""
import unittest

from roommate_server import props as P
from roommate_server.dsl import mirror_lines, parse_prop


class PropLint(unittest.TestCase):
    def test_every_prop(self):
        self.assertTrue(P.REGISTRY, "no props registered")
        for kind, d in sorted(P.REGISTRY.items()):
            for variant in ("",) + tuple(d.variants):
                for facing in ("left", "right"):
                    with self.subTest(kind=kind, variant=variant, facing=facing):
                        b = d.build(facing=facing, variant=variant)
                        p = parse_prop(b.lines)                         # strict: raises with all problems
                        self.assertLessEqual(len(p.ops), 300, "too many shapes")
                        self.assertLess(p.width, 520, "wider than 520 px")
                        self.assertLess(p.height, 420, "taller than 420 px")
                        if d.placement == "floor":
                            self.assertLessEqual(p.bbox[1], 6, "floor prop must start at y~0")
                        if d.placement == "wall":
                            self.assertGreaterEqual(p.bbox[1], 60, "wall prop must hang above the floor")
                        if "seat" in d.tags:
                            self.assertIn("seat", p.anchors)
                        if "bed" in d.tags:
                            self.assertIn("lie", p.anchors)
                        if "holdable" in d.tags:
                            self.assertIn("hold", p.anchors)

    def test_mirror_roundtrip(self):
        for kind, d in sorted(P.REGISTRY.items()):
            with self.subTest(kind=kind):
                lines = d.draw("")
                a = parse_prop(lines)
                b = parse_prop(mirror_lines(mirror_lines(lines)))
                self.assertAlmostEqual(a.bbox[0], b.bbox[0], places=1)
                self.assertAlmostEqual(a.bbox[2], b.bbox[2], places=1)
                m = parse_prop(mirror_lines(lines))
                self.assertAlmostEqual(a.bbox[0], -m.bbox[2], delta=1.5)

    def test_seat_faces_requested_direction(self):
        for kind, d in P.REGISTRY.items():
            if "seat" not in d.tags:
                continue
            with self.subTest(kind=kind):
                left = d.build(facing="left")
                right = d.build(facing="right")
                self.assertEqual(left.facing, "left")
                self.assertEqual(right.facing, "right")


if __name__ == "__main__":
    unittest.main()
