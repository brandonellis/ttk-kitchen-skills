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
ROW = re.compile(r"^\| `([a-z0-9-]+)` \|[^|]*\| (-?\d+), (-?\d+) \| (\d+) x (\d+) \|", re.M)


def px(emu):
    return emu / bt.EMU_PER_PX


def is_background(name):
    return name.startswith(bt.BACKGROUND_PIECES)


def contrast(a, b):
    """WCAG contrast of two hex colours."""
    def lum(h):
        out = []
        for i in (0, 2, 4):
            c = int(h[i:i + 2], 16) / 255.0
            out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
        return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]
    hi, lo = max(lum(a), lum(b)), min(lum(a), lum(b))
    return (hi + 0.05) / (lo + 0.05)


def every_page():
    for layout, pages in bt.PAGES.items():
        for colour, kind in pages:
            yield layout, colour, kind, bt.flatten(bt.pieces_for(layout, colour, kind))


class TableTest(unittest.TestCase):
    """The data table on its own: no python-pptx needed."""

    def test_pieces_stay_on_the_canvas_unless_they_bleed_on_purpose(self):
        for layout, colour, kind, pieces in every_page():
            for p, group in pieces:
                if p["name"].endswith(bt.BLEED_SUFFIXES) or p["kind"] == "text":
                    continue  # strips run off the left edge; words are checked below
                x1, y1, x2, y2 = bt.bounds(bt.shape_corners(p))
                where = "%s %s %s" % (layout, colour, p["name"])
                self.assertGreaterEqual(x1, -0.5, where)
                self.assertGreaterEqual(y1, -0.5, where)
                self.assertLessEqual(x2, bt.CANVAS_W + 0.5, where)
                self.assertLessEqual(y2, bt.CANVAS_H + 0.5, where)

    def test_strips_only_bleed_off_the_left_edge(self):
        for layout, colour, kind, pieces in every_page():
            for p, group in pieces:
                if not p["name"].endswith("-strip"):
                    continue
                x1, y1, x2, y2 = bt.bounds(bt.shape_corners(p))
                where = "%s %s %s" % (layout, colour, p["name"])
                self.assertLessEqual(x2, bt.CANVAS_W - 10, where)
                self.assertGreaterEqual(y1, 0, where)
                self.assertLessEqual(y2, bt.CANVAS_H, where)

    def test_words_keep_the_margins(self):
        m = bt.MARGIN - 4  # a tilted line's box swings a few px past its own start
        for layout, colour, kind, pieces in every_page():
            for p, group in pieces:
                if p["kind"] != "text":
                    continue
                x1, y1, x2, y2 = bt.bounds(bt.words_corners(p))
                where = "%s %s %s" % (layout, colour, p["name"])
                self.assertGreaterEqual(x1, m, where)
                self.assertGreaterEqual(y1, m, where)
                self.assertLessEqual(x2, bt.CANVAS_W - m, where)
                self.assertLessEqual(y2, bt.CANVAS_H - m, where)

    def test_words_fit_their_strips(self):
        for layout, colour, kind, pieces in every_page():
            table = {p["name"]: p for p, _ in pieces}
            for name, p in table.items():
                strip = table.get(name + "-strip")
                if p["kind"] != "text" or strip is None:
                    continue
                room = strip["w"] - p["inset_left"]
                self.assertLessEqual(bt.width_of(p["text"], p["px"]), room, "%s %s" % (layout, name))
                self.assertLessEqual(bt.width_of(p["text"], p["px"]), 860, "%s %s" % (layout, name))
                self.assertGreaterEqual(p["px"], bt.FLOOR, "%s %s" % (layout, name))

    def test_nothing_but_grounds_and_photos_crosses_the_corner(self):
        for layout, colour, kind, pieces in every_page():
            for p, group in pieces:
                if is_background(p["name"]):
                    continue
                pts = bt.words_corners(p) if p["kind"] == "text" else bt.shape_corners(p)
                self.assertFalse(bt.crosses(pts, bt.CLEAR_CORNER),
                                 "%s %s %s is in the clear corner" % (layout, colour, p["name"]))

    def test_names_are_unique_on_a_page(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                names = bt.expected_names(layout, colour, kind)
                self.assertEqual(len(names), len(set(names)), "%s %s" % (layout, colour))

    def test_every_page_has_a_palette_row(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                self.assertIn(colour, bt.PALETTES[layout], layout)

    def test_white_words_only_on_charcoal(self):
        for layout, pages in bt.PAGES.items():
            for colour, kind in pages:
                pal = bt.PALETTES[layout][colour]
                for role in ("lead", "noun"):
                    if pal[role + "_words"] == bt.WHITE:
                        self.assertEqual(pal[role], bt.INK, "%s %s %s" % (layout, colour, role))
                    self.assertNotEqual(pal[role], pal[role + "_words"], "%s %s %s" % (layout, colour, role))
                    self.assertGreaterEqual(contrast(pal[role], pal[role + "_words"]), 4.4,
                                            "%s %s %s" % (layout, colour, role))
                if "field" in pal:
                    self.assertNotEqual(pal["field"], pal["noun"], "%s %s" % (layout, colour))

    def test_sizing_rule(self):
        self.assertEqual(bt.units("Quesadillas"), 9.5)
        self.assertEqual(bt.units("Hummus Wraps"), 13.0)
        self.assertEqual(bt.size_for("Quesadillas", bt.NOUN_CAP), 167)
        self.assertEqual(bt.size_for("Pie", bt.NOUN_CAP), bt.NOUN_CAP)
        self.assertEqual(bt.size_for("Zucchini Blueberry Muffins", bt.NOUN_CAP), bt.FLOOR)
        self.assertLessEqual(bt.width_of("Hummus Wraps", bt.size_for("Hummus Wraps", bt.NOUN_CAP)), 860)

    def test_sticker_sizes(self):
        self.assertEqual([bt.sticker_number_px(t) for t in ("6", "28", "25+", "100+")], [139, 139, 109, 84])
        self.assertEqual([bt.sticker_word_px(t) for t in ("minutes", "easy ideas", "ingredients")], [50, 42, 36])

    def test_crosses(self):
        corner = bt.CLEAR_CORNER
        self.assertTrue(bt.crosses(bt.corners(800, 1300, 100, 100, 0), corner))
        self.assertFalse(bt.crosses(bt.corners(0, 1300, 700, 100, 0), corner))
        self.assertFalse(bt.crosses(bt.corners(600, 1200, 300, 100, -3), corner))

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
            table = {p["name"]: p for p, _ in bt.flatten(bt.LAYOUTS[layout])}
            seen = set()
            for row in ROW.findall(block):
                name, nums = row[0], tuple(int(n) for n in row[1:])
                self.assertIn(name, table, "%s: %s is in pinterest.md but not in the table" % (title, name))
                p = table[name]
                self.assertEqual(nums, (p["x"], p["y"], p["w"], p["h"]), "%s %s" % (title, name))
                seen.add(name)
                checked += 1
            footer = set(p["name"] for p in bt.FOOTER)
            missing = [n for n in table if n not in seen and n not in footer and not n.startswith("seam-")]
            self.assertEqual(missing, [], "%s: in the table but not in pinterest.md" % title)
        every = text[text.find("On every template"):]
        footer = {p["name"]: p for p in bt.FOOTER}
        for row in ROW.findall(every):
            name, nums = row[0], tuple(int(n) for n in row[1:])
            if name in footer:
                p = footer[name]
                self.assertEqual(nums, (p["x"], p["y"], p["w"], p["h"]), "footer " + name)
                checked += 1
        self.assertGreaterEqual(checked, 50, "too few rows of pinterest.md could be compared")

    def test_spec_output_is_what_pinterest_md_holds(self):
        if not os.path.exists(SPEC):
            self.skipTest("pinterest.md is not beside this skill")
        text = open(SPEC, encoding="utf-8").read()
        for line in bt.spec().splitlines():
            if line.startswith("| `"):
                self.assertIn(line, text, "run build_templates.py --spec and paste it into pinterest.md")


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
        """(shape, is a group) for every drawn object, groups opened."""
        from pptx.enum.shapes import MSO_SHAPE_TYPE
        out = []
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                out.append((shape, True))
                for child in shape.shapes:
                    out.append((child, False))
            else:
                out.append((shape, False))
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
                got = [s.name for s, is_group in self.shapes_of(slide) if not is_group]
                self.assertEqual(sorted(got), sorted(want), "%s %s %s" % (layout, colour, kind))

    def test_geometry_matches_the_table(self):
        from pptx.oxml.ns import qn
        for layout, pages, prs, path in self.slides():
            for (colour, kind), slide in zip(pages, prs.slides):
                pieces = bt.pieces_for(layout, colour, kind)
                table = {p["name"]: p for p, _ in bt.flatten(pieces)}
                groups = {p["name"]: p for p in pieces if p["kind"] == "group"}
                for shape, is_group in self.shapes_of(slide):
                    where = "%s %s %s" % (layout, colour, shape.name)
                    if is_group:
                        xfrm = shape._element.find(qn("p:grpSpPr")).find(qn("a:xfrm"))
                        self.assertAlmostEqual(int(xfrm.get("rot", "0")) / 60000.0, groups[shape.name]["rot"] % 360,
                                               places=3, msg=where)
                        continue
                    p = table[shape.name]
                    got = tuple(round(px(v)) for v in (shape.left, shape.top, shape.width, shape.height))
                    self.assertEqual(got, (p["x"], p["y"], p["w"], p["h"]), where)
                    self.assertAlmostEqual(shape.rotation % 360, p.get("rot", 0) % 360, places=3, msg=where)

    def test_page_colours(self):
        from pptx.dml.color import RGBColor
        for layout, pages, prs, path in self.slides():
            for (colour, kind), slide in zip(pages, prs.slides):
                pal = bt.PALETTES[layout][colour]
                table = {p["name"]: p for p, _ in bt.flatten(bt.pieces_for(layout, colour, kind))}
                for shape, is_group in self.shapes_of(slide):
                    if is_group:
                        continue
                    p = table[shape.name]
                    where = "%s %s %s" % (layout, colour, shape.name)
                    if p["kind"] in ("rect", "circle", "roundrect"):
                        want = pal.get(p["fill"], p["fill"])
                        self.assertEqual(shape.fill.fore_color.rgb, RGBColor.from_string(want), where)
                    elif p["kind"] == "text":
                        want = pal.get(p["colour"], p["colour"])
                        run = shape.text_frame.paragraphs[0].runs[0]
                        self.assertEqual(run.font.color.rgb, RGBColor.from_string(want), where)

    def test_text_fields_hold_their_sample_words_and_faces(self):
        for layout, pages, prs, path in self.slides():
            for slide in prs.slides:
                held = {}
                for shape, is_group in self.shapes_of(slide):
                    if is_group or not shape.has_text_frame or not shape.text_frame.text:
                        continue
                    run = shape.text_frame.paragraphs[0].runs[0]
                    held[shape.name] = shape.text_frame.text
                    self.assertIn(run.font.name, (bt.HEADING_FACE, bt.ACCENT_FACE), path)
                    self.assertEqual(bool(run.font.italic), run.font.name == bt.ACCENT_FACE, path)
                    self.assertEqual(bool(run.font.bold), bt.HEADING_BOLD and run.font.name == bt.HEADING_FACE, path)
                want = dict(bt.SAMPLE[layout], address=bt.ADDRESS)
                self.assertEqual(held, want, path)
                self.assertEqual(len(set(held.values())), len(held), path + ": two fields hold the same words")


if __name__ == "__main__":
    unittest.main(verbosity=1)
