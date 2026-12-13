#!/usr/bin/env python3
"""Fill the data slot of a kitchen page template.

Used by `/kitchen home` for the home page (slot id `kitchen-data`) and by
`kitchen-email` for the email preview (slot id `email-data`).

Usage:
  fill_page.py <template.html> <data.json> --slot <id> --out <file>
  fill_page.py --selftest

A template holds one data slot, a JSON script block:

  <script type="application/json" id="<id>"> ... </script>

The script parses <data.json>, writes it on one line with every "<" as the
escape \\u003c, and replaces only what sits between the slot's opening tag
and its closing tag. With no "<" left in the data, no text from a record
can close the script tag or open a comment that hides it; JSON.parse turns
the escape back into "<". Every other byte of the template is kept, and
the template itself is never written to.

The opening tag must appear exactly once in the template. A copy of the tag
quoted in a comment counts as a second one, because a careless fill could
land there: reword the comment instead.

Exit codes:
  0  the page was written; the bytes written are printed
  2  the input cannot be used, and the message says why: the JSON does not
     parse, a file cannot be read or written, or the template does not hold
     exactly one slot with that id

Standard library only.
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

EXIT_OK = 0
EXIT_FAILED = 1     # the self-test failed
EXIT_INPUT = 2      # bad JSON, a missing file, or not exactly one slot

SLOT_ID = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
# How an HTML parser ends a script block: "</script" and then a space, "/" or ">".
CLOSE_TAG = re.compile(rb"</script[\s/>]", re.IGNORECASE)


class FillError(Exception):
    """The input cannot be used. The message is written for the person running it."""


def open_tag(slot):
    return ('<script type="application/json" id="%s">' % slot).encode("utf-8")


def _no_constants(name):
    raise ValueError("%s is not valid JSON" % name)


def parse_json(text, source="the data"):
    """Parse JSON text. NaN and Infinity are refused: a browser cannot read them."""
    try:
        return json.loads(text, parse_constant=_no_constants)
    except json.JSONDecodeError as e:
        raise FillError("%s is not valid JSON: line %d, column %d: %s" % (source, e.lineno, e.colno, e.msg))
    except ValueError as e:
        raise FillError("%s is not valid JSON: %s" % (source, e))


def load_data(path):
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as e:
        raise FillError("cannot read the data file %s: %s" % (path, e.strerror or e))
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        raise FillError("the data file %s is not UTF-8: %s" % (path, e))
    return parse_json(text, "the data file %s" % path)


def serialise(obj):
    """One line of JSON, UTF-8, with every "<" written as \\u003c."""
    try:
        line = json.dumps(obj, ensure_ascii=False, allow_nan=False)
        line.encode("utf-8")
    except UnicodeEncodeError:
        # a lone surrogate cannot be written as UTF-8; escape everything instead
        line = json.dumps(obj, ensure_ascii=True, allow_nan=False)
    except ValueError as e:
        raise FillError("the data cannot be written as JSON: %s" % e)
    return line.replace("<", "\\u003c").encode("utf-8")


def find_slot(template, slot):
    """Return (start, end) of the slot's content in the template bytes."""
    if not SLOT_ID.match(slot or ""):
        raise FillError("--slot must be an id made of letters, digits, '-' and '_' (got %r)" % slot)
    tag = open_tag(slot)
    found = [m.start() for m in re.finditer(re.escape(tag), template)]
    if len(found) != 1:
        where = ""
        if found:
            lines = ", ".join(str(template.count(b"\n", 0, at) + 1) for at in found)
            where = " (lines %s; a copy of the tag quoted in a comment counts, so reword the comment)" % lines
        raise FillError("the template must hold exactly one %s slot, and it holds %d%s"
                        % (tag.decode("utf-8"), len(found), where))
    start = found[0] + len(tag)
    close = CLOSE_TAG.search(template, start)
    if not close:
        raise FillError("the %s slot has no closing </script> tag" % slot)
    return start, close.start()


def fill(template, obj, slot):
    """Return the template bytes with the slot's content replaced by obj."""
    start, end = find_slot(template, slot)
    old = template[start:end]
    if old.strip():
        lead = old[:len(old) - len(old.lstrip())]
        trail = old[len(old.rstrip()):]
    else:
        lead = trail = b"\n"
    return template[:start] + lead + serialise(obj) + trail + template[end:]


def read_slot(page, slot):
    """Parse the slot's content back out of a page. Used to check a fill."""
    start, end = find_slot(page, slot)
    return parse_json(page[start:end].decode("utf-8"), "the filled slot")


def fill_file(template_path, data_path, slot, out_path):
    template_path, out_path = Path(template_path), Path(out_path)
    try:
        template = template_path.read_bytes()
    except OSError as e:
        raise FillError("cannot read the template %s: %s" % (template_path, e.strerror or e))
    obj = load_data(data_path)
    if out_path.exists() and out_path.resolve() == template_path.resolve():
        raise FillError("--out is the template itself; write the filled page somewhere else")
    page = fill(template, obj, slot)
    if read_slot(page, slot) != obj:
        raise FillError("the filled slot does not read back as the data; nothing was written")
    try:
        out_path.write_bytes(page)
    except OSError as e:
        raise FillError("cannot write %s: %s" % (out_path, e.strerror or e))
    return len(page)


def selftest():
    template = (
        "<title>Test</title>\n<!-- the slot is below; résumé -->\r\n"
        "<p>1 < 2</p>\n<!-- SLOT page-data -->\n"
        '<script type="application/json" id="page-data">\n{"old": true}\n</script>\n'
        "<!-- /SLOT page-data -->\n<script>var a = 1 < 2;</script>\n"
    ).encode("utf-8")
    data = {"text": "a </script><!-- <script> b", "accent": "crème brûlée", "n": 1.5,
            "list": [None, True, "<b>"], "nested": {"<key>": "two\nlines"}}
    page = fill(template, data, "page-data")
    start, end = find_slot(page, "page-data")
    content = page[start:end]
    assert b"<" not in content, "a '<' was left in the slot"
    assert content.startswith(b"\n") and content.endswith(b"\n"), "the slot's line breaks changed"
    assert content.strip().count(b"\n") == 0, "the data is not on one line"
    assert read_slot(page, "page-data") == data, "the data does not read back"
    old_start, old_end = find_slot(template, "page-data")
    assert page[:start] == template[:old_start], "bytes before the slot changed"
    assert page[end:] == template[old_end:], "bytes after the slot changed"
    assert fill(page, data, "page-data") == page, "filling twice changed the page"

    def refused(fn, *args):
        try:
            fn(*args)
        except FillError:
            return True
        return False

    assert refused(fill, template, data, "other-data"), "a missing slot was accepted"
    assert refused(fill, template + template, data, "page-data"), "two slots were accepted"
    quoted = b'<!-- fill <script type="application/json" id="page-data"> below -->\n' + template
    assert refused(fill, quoted, data, "page-data"), "a tag quoted in a comment was accepted"
    assert refused(fill, template, data, "bad id"), "a bad slot id was accepted"
    assert refused(parse_json, '{"a": 1,}'), "a trailing comma was accepted"
    assert refused(parse_json, '{"a": NaN}'), "NaN was accepted"

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "t.html").write_bytes(template)
        (tmp / "d.json").write_text(json.dumps(data), encoding="utf-8")
        n = fill_file(tmp / "t.html", tmp / "d.json", "page-data", tmp / "out.html")
        assert (tmp / "out.html").read_bytes() == page and n == len(page), "the written file differs"
        assert (tmp / "t.html").read_bytes() == template, "the template was changed"
        assert refused(fill_file, tmp / "t.html", tmp / "d.json", "page-data", tmp / "t.html"), \
            "writing over the template was accepted"
        (tmp / "bad.json").write_text('{"a": ', encoding="utf-8")
        assert refused(fill_file, tmp / "t.html", tmp / "bad.json", "page-data", tmp / "out2.html"), \
            "bad JSON was accepted"
        assert not (tmp / "out2.html").exists(), "a page was written from bad JSON"
    print("selftest OK")
    return EXIT_OK


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Fill the data slot of a kitchen page template (home page, email preview).")
    ap.add_argument("template", nargs="?", help="the page template, for example references/home-page.html")
    ap.add_argument("data", nargs="?", help="a JSON file holding the data for the slot")
    ap.add_argument("--slot", help="the slot's id, for example kitchen-data or email-data")
    ap.add_argument("--out", help="where to write the filled page (never the template)")
    ap.add_argument("--selftest", action="store_true", help="run the built-in checks and print 'selftest OK'")
    args = ap.parse_args(argv)
    if args.selftest:
        try:
            return selftest()
        except (AssertionError, FillError) as e:
            print("selftest FAILED: %s" % e, file=sys.stderr)
            return EXIT_FAILED
    missing = [name for name, value in (("<template.html>", args.template), ("<data.json>", args.data),
                                        ("--slot", args.slot), ("--out", args.out)) if not value]
    if missing:
        ap.error("missing: " + ", ".join(missing))   # exits 2
    try:
        n = fill_file(args.template, args.data, args.slot, args.out)
    except FillError as e:
        print("fill_page.py: %s" % e, file=sys.stderr)
        return EXIT_INPUT
    print("wrote %d bytes to %s (slot %s)" % (n, args.out, args.slot))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
