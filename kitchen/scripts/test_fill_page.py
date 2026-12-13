#!/usr/bin/env python3
"""Tests for fill_page.py, the script that fills a page template's data slot.

Run by hand before a release: python3 kitchen/scripts/test_fill_page.py
Standard library only. Nothing is written inside the skill folder: every
file goes to a temporary directory, and no bytecode is kept.
"""
import sys

sys.dont_write_bytecode = True

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fill_page  # noqa: E402

SCRIPT = HERE / "fill_page.py"
HOME_TEMPLATE = HERE.parent / "references" / "home-page.html"

TEMPLATE = (
    "<title>Test</title>\n<style>a > b { color: red; }</style>\n"
    "<p>caf\u00e9 1 < 2</p>\r\n<!-- SLOT page-data -->\n"
    '<script type="application/json" id="page-data">\n{"old": true}\n</script>\n'
    "<!-- /SLOT page-data -->\n<script>var a = 1 < 2;</script>\n"
).encode("utf-8")

DATA = {
    "built": "2026-12-13 09:30:00",
    "text": "a </script><!-- <script> b",
    "accent": "cr\u00e8me br\u00fbl\u00e9e",
    "lines": "one\ntwo",
    "n": 1.5,
    "list": [None, True, "<b>bold</b>"],
    "nested": {"<key>": "v"},
}


def run(*args):
    """Run the script as a skill would; -B keeps bytecode out of the folder."""
    return subprocess.run([sys.executable, "-B", str(SCRIPT)] + [str(a) for a in args],
                          capture_output=True, text=True)


class FillInMemory(unittest.TestCase):
    def test_only_the_slot_changes(self):
        page = fill_page.fill(TEMPLATE, DATA, "page-data")
        start, end = fill_page.find_slot(page, "page-data")
        old_start, old_end = fill_page.find_slot(TEMPLATE, "page-data")
        self.assertEqual(page[:start], TEMPLATE[:old_start])
        self.assertEqual(page[end:], TEMPLATE[old_end:])

    def test_every_lt_is_escaped(self):
        page = fill_page.fill(TEMPLATE, DATA, "page-data")
        start, end = fill_page.find_slot(page, "page-data")
        self.assertNotIn(b"<", page[start:end])
        self.assertIn(b"\\u003c/script>", page[start:end])

    def test_data_is_one_line_and_reads_back(self):
        page = fill_page.fill(TEMPLATE, DATA, "page-data")
        start, end = fill_page.find_slot(page, "page-data")
        content = page[start:end]
        self.assertTrue(content.startswith(b"\n") and content.endswith(b"\n"))
        self.assertEqual(content.strip().count(b"\n"), 0)
        self.assertEqual(json.loads(content.decode("utf-8")), DATA)
        self.assertEqual(fill_page.read_slot(page, "page-data"), DATA)

    def test_accents_stay_readable(self):
        page = fill_page.fill(TEMPLATE, DATA, "page-data")
        self.assertIn("cr\u00e8me br\u00fbl\u00e9e".encode("utf-8"), page)

    def test_filling_twice_gives_the_same_page(self):
        page = fill_page.fill(TEMPLATE, DATA, "page-data")
        self.assertEqual(fill_page.fill(page, DATA, "page-data"), page)

    def test_an_empty_slot_gets_its_own_line(self):
        empty = TEMPLATE.replace(b'\n{"old": true}\n', b"")
        page = fill_page.fill(empty, {"a": 1}, "page-data")
        self.assertIn(b'id="page-data">\n{"a": 1}\n</script>', page)

    def test_any_json_value_is_accepted(self):
        for value in (None, [], [1, 2], "text", 3):
            page = fill_page.fill(TEMPLATE, value, "page-data")
            self.assertEqual(fill_page.read_slot(page, "page-data"), value)

    def test_another_slot_id(self):
        template = TEMPLATE.replace(b"page-data", b"email-data")
        page = fill_page.fill(template, DATA, "email-data")
        self.assertEqual(fill_page.read_slot(page, "email-data"), DATA)
        with self.assertRaises(fill_page.FillError):
            fill_page.fill(template, DATA, "page-data")

    def test_no_slot_is_refused(self):
        with self.assertRaises(fill_page.FillError):
            fill_page.fill(b"<title>No slot</title>\n", DATA, "page-data")

    def test_two_slots_are_refused(self):
        with self.assertRaises(fill_page.FillError):
            fill_page.fill(TEMPLATE + TEMPLATE, DATA, "page-data")

    def test_a_tag_quoted_in_a_comment_is_refused(self):
        quoted = b'<!-- replace <script type="application/json" id="page-data"> below -->\n' + TEMPLATE
        with self.assertRaises(fill_page.FillError) as caught:
            fill_page.fill(quoted, DATA, "page-data")
        self.assertIn("lines 1, 6", str(caught.exception))

    def test_a_slot_with_no_closing_tag_is_refused(self):
        with self.assertRaises(fill_page.FillError):
            fill_page.fill(b'<script type="application/json" id="page-data">{}', DATA, "page-data")

    def test_a_bad_slot_id_is_refused(self):
        for slot in ("", "two words", 'x"><script>', None):
            with self.assertRaises(fill_page.FillError):
                fill_page.fill(TEMPLATE, DATA, slot)

    def test_nan_and_infinity_are_refused(self):
        for text in ('{"a": NaN}', '{"a": Infinity}', '{"a": -Infinity}'):
            with self.assertRaises(fill_page.FillError):
                fill_page.parse_json(text)
        with self.assertRaises(fill_page.FillError):
            fill_page.serialise({"a": float("nan")})


class CommandLine(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.template = self.tmp / "template.html"
        self.template.write_bytes(TEMPLATE)
        self.data = self.tmp / "data.json"
        self.data.write_text(json.dumps(DATA), encoding="utf-8")
        self.out = self.tmp / "out.html"

    def tearDown(self):
        self._tmp.cleanup()

    def test_fills_and_prints_the_bytes_written(self):
        proc = run(self.template, self.data, "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        page = self.out.read_bytes()
        self.assertIn("wrote %d bytes" % len(page), proc.stdout)
        self.assertEqual(fill_page.read_slot(page, "page-data"), DATA)
        self.assertEqual(self.template.read_bytes(), TEMPLATE)

    def test_a_byte_order_mark_in_the_data_is_accepted(self):
        self.data.write_bytes(b"\xef\xbb\xbf" + json.dumps(DATA).encode("utf-8"))
        proc = run(self.template, self.data, "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_bad_json_exits_2_and_writes_nothing(self):
        self.data.write_text('{"recipes": [{"name": "A",}]}', encoding="utf-8")
        proc = run(self.template, self.data, "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("not valid JSON", proc.stderr)
        self.assertIn("line 1", proc.stderr)
        self.assertFalse(self.out.exists())

    def test_no_slot_exits_2(self):
        proc = run(self.template, self.data, "--slot", "kitchen-data", "--out", self.out)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("exactly one", proc.stderr)
        self.assertFalse(self.out.exists())

    def test_two_slots_exit_2(self):
        self.template.write_bytes(TEMPLATE + TEMPLATE)
        proc = run(self.template, self.data, "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("holds 2", proc.stderr)
        self.assertFalse(self.out.exists())

    def test_a_missing_file_exits_2(self):
        proc = run(self.tmp / "nowhere.html", self.data, "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 2)
        proc = run(self.template, self.tmp / "nowhere.json", "--slot", "page-data", "--out", self.out)
        self.assertEqual(proc.returncode, 2)

    def test_missing_arguments_exit_2(self):
        self.assertEqual(run(self.template, self.data).returncode, 2)
        self.assertEqual(run().returncode, 2)

    def test_the_template_is_never_overwritten(self):
        proc = run(self.template, self.data, "--slot", "page-data", "--out", self.template)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(self.template.read_bytes(), TEMPLATE)

    def test_selftest(self):
        proc = run("--selftest")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "selftest OK")


@unittest.skipUnless(HOME_TEMPLATE.is_file(), "the home page template is not beside this script")
class HomePageTemplate(unittest.TestCase):
    """The real template: one slot, and a fill that leaves the rest alone."""

    def test_the_slot_tag_appears_once(self):
        template = HOME_TEMPLATE.read_bytes()
        self.assertEqual(template.count(fill_page.open_tag("kitchen-data")), 1)

    def test_the_shipped_slot_is_valid_and_empty(self):
        data = fill_page.read_slot(HOME_TEMPLATE.read_bytes(), "kitchen-data")
        self.assertEqual(data["recipes"], [])
        self.assertIsNone(data["analytics"])

    def test_a_fill_changes_one_line(self):
        template = HOME_TEMPLATE.read_bytes()
        page = fill_page.fill(template, DATA, "kitchen-data")
        before, after = template.split(b"\n"), page.split(b"\n")
        self.assertEqual(len(before), len(after))
        changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        self.assertEqual(len(changed), 1)
        self.assertEqual(json.loads(after[changed[0]].decode("utf-8")), DATA)
        self.assertEqual(fill_page.read_slot(page, "kitchen-data"), DATA)


if __name__ == "__main__":
    unittest.main(verbosity=1)
