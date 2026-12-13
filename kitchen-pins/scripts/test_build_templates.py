#!/usr/bin/env python3
"""Checks on the pin templates in ../templates/ and on the table they are
built from.

Run:  python3 -B test_build_templates.py
With python-pptx missing, the file checks are skipped and the table checks
still run. The file checks read what build_templates.py wrote, so build
first.
"""
import os
import re
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_templates as bt  # noqa: E402

try:
    import pptx  # noqa: F401
    HAVE_PPTX = True
except ImportError:
    HAVE_PPTX = False

TEMPLATES = bt.DEFAULT_OUT
SPEC = os.path.join(HERE, "..", "..", "kitchen-evidence", "references", "platforms", "pinterest.md")
HAVE_FRUIT = os.path.exists(os.path.join(TEMPLATES, "fruit-row.png"))


def px(emu):
    return emu / bt.EMU_PER_PX


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def is_background(name):
    return name.startswith(bt.BACKGROUND_PIECES)


class TableTest(unittest.TestCase):
    """The data table on its own: no python-pptx needed."""

    def boxes(self, layout, colour, kind):
        out = []
        for p, group in bt.flatten(bt.pieces_for(layout, colour, kind)):
            rot = p.get("rot", 0) or p.get("group_rot", 0)
            out.append((p, bt.rotated_bounds(p["x"], p["y"], p["w"], p["h"], rot)))
        return out

    def test_every_piece_is_inside_the_canvas(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                for p, (x1, y1, x2, y2) in self.boxes(layout, colour, kind):
                    where = "%s %s %s" % (layout, colour, p["name"])
                    self.assertGreaterEqual(x1, -0.5, where)
                    self.assertGreaterEqual(y1, -0.5, where)
                    self.assertLessEqual(x2, bt.CANVAS_W + 0.5, where)
                    self.assertLessEqual(y2, bt.CANVAS_H + 0.5, where)

    def test_text_boxes_keep_the_margins(self):
        m = bt.MARGIN
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                for p, _ in self.boxes(layout, colour, kind):
                    if p["kind"] != "text":
                        continue
                    where = "%s %s %s" % (layout, colour, p["name"])
                    self.assertGreaterEqual(p["x"], m, where)
                    self.assertGreaterEqual(p["y"], m, where)
                    self.assertLessEqual(p["x"] + p["w"], bt.CANVAS_W - m, where)
                    self.assertLessEqual(p["y"] + p["h"], bt.CANVAS_H - m, where)

    def test_nothing_but_grounds_and_photos_crosses_the_corner(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                for p, box in self.boxes(layout, colour, kind):
                    if is_background(p["name"]):
                        continue
                    self.assertFalse(overlaps(box, bt.CLEAR_CORNER),
                                     "%s %s %s is in the clear corner" % (layout, colour, p["name"]))

    def test_names_are_unique_on_a_page(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                names = bt.expected_names(layout, colour, kind)
                self.assertEqual(len(names), len(set(names)), "%s %s" % (layout, colour))

    def test_table_matches_the_spec_in_pinterest_md(self):
        if not os.path.exists(SPEC):
            self.skipTest("pinterest.md is not beside this skill")
        text = open(SPEC, encoding="utf-8").read()
        checked = 0
        for layout, title in bt.TITLES.items():
            start = text.find("**`TTK Template - %s`**" % title)
            self.assertNotEqual(start, -1, "no piece table for " + title)
            end = text.find("\n**`TTK Template - ", start + 10)
            every = text.find("On every template", start)
            stops = [e for e in (end, every) if e != -1]
            block = text[start:min(stops)] if stops else text[start:]
            # base values: the few that change by colour are in the notes column
            table = {p["name"]: p for p, _ in bt.flatten(bt.LAYOUTS[layout])}
            for row in re.findall(r"^\| `([a-z0-9-]+)` \|[^|]*\| (\d+), (\d+) \| (\d+) x (\d+) \|", block, re.M):
                name, nums = row[0], tuple(int(n) for n in row[1:])
                self.assertIn(name, table, "%s: %s is in pinterest.md but not in the table" % (title, name))
                p = table[name]
                self.assertEqual(nums, (p["x"], p["y"], p["w"], p["h"]), "%s %s" % (title, name))
                checked += 1
        every = text[text.find("On every template"):]
        footer = {p["name"]: p for p in bt.FOOTER}
        for row in re.findall(r"^\| `([a-z0-9-]+)` \|[^|]*\| (\d+), (\d+) \| (\d+) x (\d+) \|", every, re.M):
            name, nums = row[0], tuple(int(n) for n in row[1:])
            if name in footer:
                p = footer[name]
                self.assertEqual(nums, (p["x"], p["y"], p["w"], p["h"]), "footer " + name)
                checked += 1
        self.assertGreaterEqual(checked, 30, "too few rows of pinterest.md could be compared")


@unittest.skipUnless(HAVE_PPTX, "python-pptx is not installed")
class FilesTest(unittest.TestCase):
    """The .pptx files themselves."""

    def slides(self):
        from pptx import Presentation
        for layout, pages in bt.PAGES.items():
            path = os.path.join(TEMPLATES, "ttk-template-%s.pptx" % layout)
            self.assertTrue(os.path.exists(path), path + " is missing: run build_templates.py")
            prs = Presentation(path)
            yield layout, pages, prs, path

    def shapes_of(self, slide):
        """(shape, group rotation) for every drawn object, groups opened."""
        from pptx.enum.shapes import MSO_SHAPE_TYPE
        from pptx.oxml.ns import qn
        out = []
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                xfrm = shape._element.find(qn("p:grpSpPr")).find(qn("a:xfrm"))
                rot = int(xfrm.get("rot", "0")) / 60000.0
                out.append((shape, 0.0, True))
                for child in shape.shapes:
                    out.append((child, rot, False))
            else:
                out.append((shape, 0.0, False))
        return out

    def test_slide_size_and_count(self):
        for layout, pages, prs, path in self.slides():
            self.assertEqual((prs.slide_width, prs.slide_height), (9525000, 14287500), path)
            self.assertEqual(len(prs.slides), len(pages), path)
            self.assertLess(os.path.getsize(path), 2 * 1024 * 1024, path)

    def test_every_named_piece_is_on_every_slide(self):
        for layout, pages, prs, path in self.slides():
            for (colour, kind), slide in zip(pages, prs.slides):
                want = bt.expected_names(layout, colour, kind, with_fruit=HAVE_FRUIT)
                got = [s.name for s, _, is_group in self.shapes_of(slide) if not is_group]
                self.assertEqual(sorted(got), sorted(want), "%s %s %s" % (layout, colour, kind))

    def test_geometry_matches_the_table(self):
        for layout, pages, prs, path in self.slides():
            for (colour, kind), slide in zip(pages, prs.slides):
                table = {p["name"]: p for p, _ in bt.flatten(bt.pieces_for(layout, colour, kind))}
                for shape, _, is_group in self.shapes_of(slide):
                    if is_group:
                        continue
                    p = table[shape.name]
                    got = tuple(round(px(v)) for v in (shape.left, shape.top, shape.width, shape.height))
                    self.assertEqual(got, (p["x"], p["y"], p["w"], p["h"]),
                                     "%s %s %s" % (layout, colour, shape.name))
                    self.assertAlmostEqual(shape.rotation % 360, p.get("rot", 0) % 360, places=3,
                                           msg="%s %s %s" % (layout, colour, shape.name))

    def test_objects_inside_canvas_margins_and_corner(self):
        m = bt.MARGIN
        for layout, pages, prs, path in self.slides():
            for (colour, kind), slide in zip(pages, prs.slides):
                for shape, group_rot, is_group in self.shapes_of(slide):
                    if is_group:
                        continue
                    where = "%s %s %s" % (layout, colour, shape.name)
                    x, y, w, h = (px(v) for v in (shape.left, shape.top, shape.width, shape.height))
                    box = bt.rotated_bounds(x, y, w, h, shape.rotation or group_rot)
                    self.assertGreaterEqual(box[0], -0.5, where)
                    self.assertGreaterEqual(box[1], -0.5, where)
                    self.assertLessEqual(box[2], bt.CANVAS_W + 0.5, where)
                    self.assertLessEqual(box[3], bt.CANVAS_H + 0.5, where)
                    if shape.has_text_frame and shape.text_frame.text:
                        self.assertGreaterEqual(x, m, where)
                        self.assertGreaterEqual(y, m, where)
                        self.assertLessEqual(x + w, bt.CANVAS_W - m + 0.01, where)
                        self.assertLessEqual(y + h, bt.CANVAS_H - m + 0.01, where)
                    if not is_background(shape.name):
                        self.assertFalse(overlaps(box, bt.CLEAR_CORNER), where + " is in the clear corner")

    def test_text_fields_hold_their_names_and_faces(self):
        fields = ("lead", "noun", "accent", "number", "badge-number", "badge-word")
        for layout, pages, prs, path in self.slides():
            for slide in prs.slides:
                for shape, _, is_group in self.shapes_of(slide):
                    if is_group or not shape.has_text_frame or not shape.text_frame.text:
                        continue
                    run = shape.text_frame.paragraphs[0].runs[0]
                    if shape.name in fields:
                        self.assertEqual(shape.text_frame.text, shape.name, path)
                    if shape.name == "address":
                        self.assertEqual(shape.text_frame.text, "thetoddlerkitchen.com", path)
                    self.assertIn(run.font.name, (bt.HEADING_FACE, bt.ACCENT_FACE), path)
                    self.assertEqual(bool(run.font.italic), run.font.name == bt.ACCENT_FACE, path)


if __name__ == "__main__":
    unittest.main(verbosity=1)
