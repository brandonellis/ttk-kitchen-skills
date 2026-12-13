#!/usr/bin/env python3
"""Build the five pin templates as PowerPoint files that Canva can import.

How to run (needs python-pptx; nothing else beyond the standard library):

    python3 -m venv VENV && VENV/bin/pip install python-pptx   # VENV: any folder outside the skills
    VENV/bin/python -B build_templates.py            # writes ../templates/
    VENV/bin/python -B build_templates.py --out DIR  # writes somewhere else
    python3 -B build_templates.py --spec             # prints the piece tables for pinterest.md
    VENV/bin/python -B test_build_templates.py       # checks the files and the table

It writes one .pptx per layout, one slide per page of the template spec, at
1000 x 1500 px (96 px per inch). Every piece is a separate object: rectangles
and circles with solid fills and no outline, text boxes holding sample words,
pictures cropped to their slots, real rotation, and one group (the sticker
and its two words). No effects and no custom geometry.

The family is "labels": the photo runs full size, and each line of the title
sits on its own rounded strip with a white keyline. The lines of a stack
tilt opposite ways, like stickers put on by hand. Each line is laid out
upright and then turned about the middle of its left end, so the numbers in
the files are each piece's own place and its own rotation.

The geometry lives in ONE place: this file. `--spec` prints the piece tables
that sit under "As Canva templates" in
../../kitchen-evidence/references/platforms/pinterest.md, and
test_build_templates.py compares the two, so they cannot drift silently.
Change a number here, run `--spec`, and paste the tables into that file.

Pictures that ship beside the files, in ../templates/:
  fruit-row.png          the site's four fruit drawings side by side
  sticker-<colour>.png   the scalloped sticker: ring, white centre, white cut
                         edge (teal, pink, red, mango). SVG circles, 700 px
  buddy-<fruit>.png      one fruit drawing with a white cut edge, 420 px
  confetti-multi.png     dots for a colour field, 1000 x 1500, clear ground
  confetti-white.png     the same dots in white only (not used by default)
  photo-placeholder.png  what a photo slot holds until a photo goes in
When fruit-row.png is missing the fruit row is left out. The others are
needed.
"""
import argparse
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(os.path.dirname(HERE), "templates")

# ------------------------------------------------------------------ tables

CANVAS_W, CANVAS_H = 1000, 1500     # px
EMU_PER_PX = 9525                   # 914400 EMU per inch / 96 px per inch
MARGIN = 60                         # every word stays this far inside
CLEAR_CORNER = (820, 1320, 1000, 1500)  # Pinterest's buttons: x1, y1, x2, y2

HEADING_FACE = "Lilita One"         # one weight: rounded, heavy, friendly
HEADING_BOLD = False                # Lilita One has no bold; a face with weights sets this True
ACCENT_FACE = "Georgia"             # set italic

TEAL, PINK, INK, WHITE = "72A6AF", "E4ACAD", "32373C", "FFFFFF"
MANGO = "E8C47A"                    # the yellow of the site's own mango drawing

KEY = 10            # the white keyline round every stuck-on piece
TILT_NOUN, TILT_LEAD, TILT_TOP = -2.5, 1.5, -2.5   # degrees, clockwise positive, noun upward
GAP = 44            # between two strips of a stack
LEAD_PX, NOUN_CAP, FLOOR = 116, 170, 96     # type sizes, px
LEAD_H, NOUN_H = 152, 200                   # strip heights, px
STRIP_R, KEY_R = 28, 38                     # corner rounding of a strip and of its keyline
BLEED = 40          # a stack starts this far left of the canvas
PAD_L, PAD_R = 100, 46                      # words start PAD_L into a strip: x 60 on the canvas
FLOAT_PAD = 46      # either end of a strip that does not run off the edge
TEXT_W = 1000       # a stack line's text box: from the bleed to x 960
FIT = 1590          # a line's size in px = FIT / its letter count (see units)
EM = 0.54           # a counted letter is at most this wide, in ems (Lilita One)
TAPE_PX, TAPE_H, TAPE_PAD, TAPE_EM = 84, 112, 34, 0.5   # the italic note
STICKER, STICKER_BOX = 330, 350             # the ring, and its picture with the cut edge

# Strips straight on a photo (Top band, Pair): one row per page colour, named
# for the noun strip. Every word is #32373C.
ON_PHOTO = {
    "pink":  dict(lead=MANGO, lead_words=INK, noun=PINK,  noun_words=INK, sticker="red"),
    "teal":  dict(lead=PINK,  lead_words=INK, noun=TEAL,  noun_words=INK, sticker="mango"),
    "mango": dict(lead=TEAL,  lead_words=INK, noun=MANGO, noun_words=INK, sticker="red"),
}
# Strips on a colour field (Label, List, Frame): one row per page colour,
# named for the field. Lead strips are white; the noun strip stands off the field.
ON_FIELD = {
    "pink":  dict(field=PINK,  lead=WHITE, lead_words=INK, noun=MANGO, noun_words=INK, sticker="teal"),
    "teal":  dict(field=TEAL,  lead=WHITE, lead_words=INK, noun=PINK,  noun_words=INK, sticker="mango"),
    "mango": dict(field=MANGO, lead=WHITE, lead_words=INK, noun=TEAL,  noun_words=INK, sticker="red"),
}
CONFETTI = "multi"                  # which confetti picture a colour field gets
BUDDY = {"top-band": "strawberry", "label": "peach", "pair": "mango", "list": "avocado", "frame": "avocado"}
PALETTES = {"top-band": ON_PHOTO, "pair": ON_PHOTO, "label": ON_FIELD, "list": ON_FIELD, "frame": ON_FIELD}

# Pages (slides) of each template, in the order the spec lists them.
PAGES = {
    "top-band": [("pink", None), ("teal", None), ("mango", None)],
    "label":    [("teal", None), ("pink", None), ("mango", None)],
    "pair":     [("mango", None), ("pink", None), ("teal", None)],
    "list":     [("pink", "photo"), ("pink", "grid"), ("teal", "photo"),
                 ("teal", "grid"), ("mango", "photo"), ("mango", "grid")],
    "frame":    [("teal", None), ("pink", None), ("mango", None)],
}

TITLES = {"top-band": "Top band", "label": "Label", "pair": "Pair", "list": "List", "frame": "Frame"}

# The sample words each text field holds. The skill finds a field by these
# words and replaces them.
SAMPLE = {
    "top-band": {"lead-top": "Sheet Pan", "lead": "Black Bean", "noun": "Quesadillas",
                 "badge-number": "28", "badge-word": "minutes"},
    "label":    {"lead": "Black Bean", "noun": "Quesadillas", "accent": "for the lunchbox"},
    "pair":     {"lead": "How to Make", "noun": "Quesadillas"},
    "list":     {"number": "25+", "accent": "easy ideas", "lead": "Healthy", "noun": "Toddler Snacks"},
    "frame":    {"lead": "Easy Toddler", "noun": "Breakfast Bars"},
}
ADDRESS = "thetoddlerkitchen.com"

# Pieces that may cross Pinterest's corner: full-size grounds and photos.
BACKGROUND_PIECES = ("field", "photo", "seam", "grid-backing", "snapshot-backing", "confetti")
# Pieces that run off the canvas edge on purpose.
BLEED_SUFFIXES = ("-strip", "-keyline")

NARROW, WIDE = set("ijlI .,'!:;|-"), set("mwMW")


# ----------------------------------------------------------- pure helpers

def units(text):
    """A line's letter count for sizing: narrow letters, spaces and
    punctuation count half, m and w one and a half, the rest one."""
    return sum(0.5 if c in NARROW else 1.5 if c in WIDE else 1.0 for c in text)


def size_for(text, cap):
    """The type size, px, that keeps a line inside 860 px."""
    return max(FLOOR, min(cap, int(FIT / units(text))))


def width_of(text, px):
    """The most room a line can need, px."""
    return int(math.ceil(units(text) * px * EM))


def sticker_number_px(text):
    """The sticker's number: 139 px for one or two characters, 109 for
    three, 84 for four."""
    return 139 if len(text) <= 2 else 109 if len(text) == 3 else 84


def sticker_word_px(text):
    """The sticker's word, so it stays on the white centre: 50 px up to 8
    characters, 42 for 9 or 10, 36 for 11 or 12."""
    return 50 if len(text) <= 8 else 42 if len(text) <= 10 else 36


def turned(x, y, w, h, pivot, degrees):
    """Top-left corner of a w x h box after its centre is turned about a
    pivot. The box then carries the same rotation about its own centre."""
    a = math.radians(degrees)
    cx, cy = x + w / 2.0 - pivot[0], y + h / 2.0 - pivot[1]
    nx = pivot[0] + cx * math.cos(a) - cy * math.sin(a)
    ny = pivot[1] + cx * math.sin(a) + cy * math.cos(a)
    return int(round(nx - w / 2.0)), int(round(ny - h / 2.0))


def corners(x, y, w, h, degrees):
    """The four corners of a box rotated about its own centre."""
    a = math.radians(degrees)
    cx, cy = x + w / 2.0, y + h / 2.0
    out = []
    for dx, dy in ((-w / 2.0, -h / 2.0), (w / 2.0, -h / 2.0), (w / 2.0, h / 2.0), (-w / 2.0, h / 2.0)):
        out.append((cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
    return out


def words_box(p):
    """Where a text piece's words can reach: (x, y, w, h, rotation)."""
    em = TAPE_EM * len(p["text"]) if p.get("italic") else units(p["text"]) * EM
    w = int(math.ceil(em * p["px"]))
    if p.get("align") == "centre":
        return p["x"] + (p["w"] - w) / 2.0, p["y"], w, p["h"], 0
    return p["x"] + p.get("inset_left", 0), p["y"], w, p["h"], p.get("rot", 0)


def words_corners(p):
    """The four corners of the room a text piece's words can take, turned
    with the piece about the piece's own centre."""
    x, y, w, h, rot = words_box(p)
    a = math.radians(rot)
    cx, cy = p["x"] + p["w"] / 2.0, p["y"] + p["h"] / 2.0
    pts = []
    for px_, py_ in ((x, y), (x + w, y), (x + w, y + h), (x, y + h)):
        dx, dy = px_ - cx, py_ - cy
        pts.append((cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)))
    return pts


def bounds(points):
    return (min(q[0] for q in points), min(q[1] for q in points), max(q[0] for q in points), max(q[1] for q in points))


def shape_corners(p):
    """A drawn piece's corners. The sticker is round and a fruit sits well
    inside its picture, so a turn does not move their edges."""
    return corners(p["x"], p["y"], p["w"], p["h"], 0 if p["kind"] in ("sticker", "buddy") else p.get("rot", 0))


def crosses(points, rect):
    """True when a convex shape, given by its corners, overlaps an upright
    box (x1, y1, x2, y2). Separating-axis test."""
    box = [(rect[0], rect[1]), (rect[2], rect[1]), (rect[2], rect[3]), (rect[0], rect[3])]
    for poly in (points, box):
        for i in range(len(poly)):
            ax = poly[(i + 1) % len(poly)][1] - poly[i][1]
            ay = poly[i][0] - poly[(i + 1) % len(poly)][0]
            a = [ax * q[0] + ay * q[1] for q in points]
            b = [ax * q[0] + ay * q[1] for q in box]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True


# ---------------------------------------------------------- piece makers
# A piece: kind (picture | rect | circle | roundrect | text | seam | fruit |
# sticker | group), name, x, y, w, h in px from the top-left corner, rot in
# degrees about the piece's own centre. A fill or colour is a key of the
# page's palette row ("lead", "noun_words", ...) or a hex value.

def tilt_of(index_from_noun):
    """The tilt of a stack line: the noun, the line above it, the line above that."""
    return (TILT_NOUN, TILT_LEAD, TILT_TOP)[index_from_noun]


def stack(layout, lines, top=None, bottom=None):
    """A title stack: one rounded strip per line, placed by its top or its
    bottom edge. Each line is turned about the middle of its own left end,
    opposite to its neighbours."""
    words = SAMPLE[layout]
    heights = [NOUN_H if role == "noun" else LEAD_H for _, role in lines]
    total = sum(heights) + GAP * (len(lines) - 1)
    y = top if top is not None else bottom - total
    out = []
    for i, ((field, role), h) in enumerate(zip(lines, heights)):
        text = words[field]
        tilt = tilt_of(len(lines) - 1 - i)
        px = size_for(text, NOUN_CAP if role == "noun" else LEAD_PX)
        w = PAD_L + width_of(text, px) + PAD_R
        pivot = (-BLEED, y + h / 2.0)
        kx, ky = turned(-BLEED - KEY, y - KEY, w + 2 * KEY, h + 2 * KEY, pivot, tilt)
        sx, sy = turned(-BLEED, y, w, h, pivot, tilt)
        tx, ty = turned(-BLEED, y, TEXT_W, h, pivot, tilt)
        out += [
            dict(kind="roundrect", name=field + "-keyline", x=kx, y=ky, w=w + 2 * KEY, h=h + 2 * KEY, fill=WHITE,
                 radius=KEY_R, rot=tilt),
            dict(kind="roundrect", name=field + "-strip", x=sx, y=sy, w=w, h=h, fill=role, radius=STRIP_R, rot=tilt),
            dict(kind="text", name=field, x=tx, y=ty, w=TEXT_W, h=h, text=text, face=HEADING_FACE, px=px,
                 colour=role + "_words", inset_left=PAD_L, anchor="middle", rot=tilt),
        ]
        y += h + GAP
    return out


def floating(layout, field, x, y):
    """One lead strip that does not run off the edge (List)."""
    text = SAMPLE[layout][field]
    px = size_for(text, LEAD_PX)
    w = 2 * FLOAT_PAD + width_of(text, px)
    pivot = (x + w / 2.0, y + LEAD_H / 2.0)
    text_w = CANVAS_W - BLEED - x
    tx, ty = turned(x, y, text_w, LEAD_H, pivot, TILT_LEAD)
    return [
        dict(kind="roundrect", name=field + "-keyline", x=x - KEY, y=y - KEY, w=w + 2 * KEY, h=LEAD_H + 2 * KEY,
             fill=WHITE, radius=KEY_R, rot=TILT_LEAD),
        dict(kind="roundrect", name=field + "-strip", x=x, y=y, w=w, h=LEAD_H, fill="lead", radius=STRIP_R,
             rot=TILT_LEAD),
        dict(kind="text", name=field, x=tx, y=ty, w=text_w, h=LEAD_H, text=text, face=HEADING_FACE, px=px,
             colour="lead_words", inset_left=FLOAT_PAD, anchor="middle", rot=TILT_LEAD),
    ]


def buddy(x, y, size, rot):
    """The layout's fruit, with its white cut edge."""
    return dict(kind="buddy", name="buddy", x=x, y=y, w=size, h=size, rot=rot)


def confetti(x, y, w, h):
    """Dots on a colour field, in front of the field and behind the labels."""
    return dict(kind="confetti", name="confetti", x=x, y=y, w=w, h=h)


def sticker(layout, cx, cy, number, word, rot, friend=None):
    """The liner sticker: a picture, a number and one italic word, grouped,
    with the layout's fruit tucked against it."""
    words = SAMPLE[layout]
    big = len(words[number]) <= 2
    half = STICKER // 2
    children = [
        dict(kind="sticker", name="sticker", x=cx - STICKER_BOX // 2, y=cy - STICKER_BOX // 2,
             w=STICKER_BOX, h=STICKER_BOX),
        dict(kind="text", name=number, x=cx - half, y=cy - (98 if big else 80), w=STICKER, h=126 if big else 110,
             text=words[number], face=HEADING_FACE, px=sticker_number_px(words[number]), colour=INK,
             align="centre", anchor="middle"),
        dict(kind="text", name=word, x=cx - half, y=cy + (24 if big else 26), w=STICKER, h=56,
             text=words[word], face=ACCENT_FACE, px=sticker_word_px(words[word]), colour=INK,
             align="centre", anchor="middle", italic=True),
    ]
    if friend:
        children.append(friend)
    return dict(kind="group", name="badge-group", rot=rot, children=children)


def tape(layout, field, x, y, rot=-2):
    """The italic note on a white tape (Label)."""
    text = SAMPLE[layout][field]
    w = 2 * TAPE_PAD + int(math.ceil(len(text) * TAPE_PX * TAPE_EM)) + 2 * KEY
    h = TAPE_H + 2 * KEY
    return [
        dict(kind="roundrect", name="tape", x=x - KEY, y=y - KEY, w=w, h=h, fill=WHITE, radius=24, rot=rot),
        dict(kind="text", name=field, x=x - KEY, y=y - KEY, w=w, h=h, text=text, face=ACCENT_FACE, px=TAPE_PX,
             colour=INK, italic=True, inset_left=KEY + TAPE_PAD, anchor="middle", rot=rot),
    ]


def seam(y, n=10, d=100):
    return dict(kind="seam", name="seam", x=0, y=y, w=d, h=d, n=n, fill="field")


FOOTER = [
    dict(kind="roundrect", name="pill", x=36, y=1364, w=668, h=80, fill=WHITE, radius=40),
    dict(kind="fruit", name="fruit-row", x=62, y=1384, w=200, h=41),
    dict(kind="text", name="address", x=280, y=1376, w=400, h=56, text=ADDRESS, face=HEADING_FACE, px=36,
         colour=INK, anchor="middle"),
]

LAYOUTS = {
    "top-band": (
        [dict(kind="picture", name="photo", x=0, y=0, w=1000, h=1500)]
        + stack("top-band", [("lead-top", "lead"), ("lead", "lead"), ("noun", "noun")], top=110)
        + [sticker("top-band", 806, 850, "badge-number", "badge-word", 8, friend=buddy(525, 623, 250, -12))]
        + FOOTER),
    "label": (
        [dict(kind="picture", name="photo", x=0, y=0, w=1000, h=910),
         seam(850),
         dict(kind="rect", name="field", x=0, y=900, w=1000, h=600, fill="field"),
         confetti(0, 900, 1000, 600)]
        + stack("label", [("lead", "lead"), ("noun", "noun")], bottom=1330)
        + tape("label", "accent", 190, 800)
        + [buddy(0, 742, 236, -10)]
        + FOOTER),
    "pair": (
        [dict(kind="picture", name="photo-1", x=0, y=0, w=1000, h=900),
         dict(kind="picture", name="photo-2", x=0, y=912, w=1000, h=588)]
        + stack("pair", [("lead", "lead"), ("noun", "noun")], top=730)
        + [buddy(760, 700, 230, 10)]
        + FOOTER),
    "list": (
        [dict(kind="picture", name="photo", x=0, y=640, w=1000, h=860, only="photo"),
         dict(kind="rect", name="grid-backing", x=0, y=640, w=1000, h=860, fill=WHITE, only="grid"),
         dict(kind="picture", name="photo-1", x=0, y=640, w=494, h=424, only="grid"),
         dict(kind="picture", name="photo-2", x=506, y=640, w=494, h=424, only="grid"),
         dict(kind="picture", name="photo-3", x=0, y=1076, w=494, h=424, only="grid"),
         dict(kind="picture", name="photo-4", x=506, y=1076, w=494, h=424, only="grid"),
         seam(590),
         dict(kind="rect", name="field", x=0, y=0, w=1000, h=640, fill="field"),
         confetti(0, 0, 1000, 640),
         sticker("list", 196, 200, "number", "accent", -8, friend=buddy(236, 4, 220, 12))]
        + floating("list", "lead", 440, 150)
        + stack("list", [("noun", "noun")], top=384)
        + FOOTER),
    "frame": (
        [dict(kind="rect", name="field", x=0, y=0, w=1000, h=1500, fill="field"),
         confetti(0, 0, 1000, 1500),
         dict(kind="rect", name="snapshot-backing", x=76, y=350, w=848, h=1010, fill=WHITE, rot=2.5),
         dict(kind="picture", name="photo", x=96, y=370, w=808, h=970, rot=2.5)]
        + stack("frame", [("lead", "lead"), ("noun", "noun")], top=110)
        + [buddy(4, 1130, 240, -10)]
        + FOOTER),
}


def pieces_for(layout, colour, page_kind):
    """The layout's pieces for one page (seams and groups left whole)."""
    return [dict(p) for p in LAYOUTS[layout] if not p.get("only") or p["only"] == page_kind]


def flatten(pieces):
    """Every drawn object as (piece, group name or None): a seam becomes its
    circles, a group its children."""
    out = []
    for p in pieces:
        if p["kind"] == "seam":
            for i in range(p["n"]):
                out.append((dict(p, kind="circle", name="seam-%d" % (i + 1), x=p["x"] + i * p["w"]), None))
        elif p["kind"] == "group":
            for child in p["children"]:
                out.append((dict(child, group_rot=p.get("rot", 0)), p["name"]))
        else:
            out.append((p, None))
    return out


def expected_names(layout, colour, page_kind, with_fruit=True):
    return [p["name"] for p, _ in flatten(pieces_for(layout, colour, page_kind))
            if with_fruit or p["kind"] != "fruit"]


# ------------------------------------------------------------- the spec

OBJECTS = {"picture": "Picture", "rect": "Rectangle", "circle": "Circle", "roundrect": "Rounded rectangle",
           "fruit": "Picture: the fruit row", "sticker": "Picture: the sticker", "buddy": "Picture: the fruit",
           "confetti": "Picture: confetti"}


def _fill_note(p):
    fill = p.get("fill") or p.get("colour")
    if fill is None:
        return ""
    names = {"lead": "lead strip colour", "noun": "noun strip colour", "field": "field colour",
             "lead_words": "#32373C", "noun_words": "the noun strip's word colour"}
    return names.get(fill, "#" + fill)


def spec_row(p, group=None, extra=None):
    notes = []
    if p["kind"] == "text":
        obj = "Text, %s, %d px" % ("Georgia italic" if p.get("italic") else "heading face", p["px"])
        notes.append('"%s", %s' % (p["text"], _fill_note(p)))
        if p.get("align") == "centre":
            notes.append("centred")
        elif p.get("inset_left"):
            notes.append("words start %d px in" % p["inset_left"])
    else:
        obj = OBJECTS[p["kind"]]
        if _fill_note(p):
            notes.append(_fill_note(p))
        if p["kind"] == "roundrect":
            notes.append("corners rounded %d px" % p["radius"])
    if group:
        notes.append("in `%s`" % group)
    if extra:
        notes.append(extra)
    rot = p.get("rot", 0)
    return "| `%s` | %s | %d, %d | %d x %d | %s | %s |" % (
        p["name"], obj, p["x"], p["y"], p["w"], p["h"], ("%g" % rot) if rot else "0", "; ".join(notes))


def spec():
    """The piece tables for pinterest.md, as Markdown."""
    head = "| Piece | Object | Position x, y | Size | Turn | Fill and notes |\n|---|---|---|---|---|---|"
    out = []
    for layout, title in TITLES.items():
        out.append("**`TTK Template - %s`**, back to front:\n" % title)
        out.append(head)
        for p in LAYOUTS[layout]:
            if any(p is f for f in FOOTER):
                continue
            if p["kind"] == "seam":
                out.append("| `seam-1` to `seam-%d` | %d circles | x %d to %d in steps of %d, y %d | %d x %d each | 0 | "
                           "field colour; behind `field`, so half of each circle shows on the photo |"
                           % (p["n"], p["n"], p["x"], p["x"] + (p["n"] - 1) * p["w"], p["w"], p["y"], p["w"], p["h"]))
            elif p["kind"] == "group":
                for child in p["children"]:
                    out.append(spec_row(child, p["name"]))
                out.append("| `%s` | Group of the %d pieces above | | | %g | turned as one |"
                           % (p["name"], len(p["children"]), p["rot"]))
            else:
                out.append(spec_row(p, extra=("%s pages only" % p["only"]) if p.get("only") else None))
        out.append("")
    out.append("On every template, in front of everything else:\n")
    out.append(head)
    for p in FOOTER:
        out.append(spec_row(p))
    return "\n".join(out)


# ------------------------------------------------------------ the builder

def build(out_dir=DEFAULT_OUT):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt

    os.makedirs(out_dir, exist_ok=True)

    def asset(name, needed=True):
        for folder in (out_dir, DEFAULT_OUT):
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return open(path, "rb").read()
        if needed:
            sys.exit("%s is missing from %s. See the top of this file." % (name, DEFAULT_OUT))
        return None

    fruit = asset("fruit-row.png", needed=False)
    photo = asset("photo-placeholder.png")
    stickers = dict((name, asset("sticker-%s.png" % name))
                    for name in sorted(set(row["sticker"] for pal in PALETTES.values() for row in pal.values())))
    buddies = dict((name, asset("buddy-%s.png" % name)) for name in sorted(set(BUDDY.values())))
    dots = asset("confetti-%s.png" % CONFETTI)

    def emu(px):
        return Emu(int(round(px * EMU_PER_PX)))

    def colour_of(value, pal):
        return RGBColor.from_string(pal.get(value, value))

    def plain(shape):
        """Solid fill set by the caller; no outline, no theme style, no effects."""
        shape.line.fill.background()
        style = shape._element.find(qn("p:style"))
        if style is not None:
            shape._element.remove(style)
        shape.shadow.inherit = False

    def draw(shapes, p, pal, layout):
        kind = p["kind"]
        box = (emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
        if kind in ("rect", "circle", "roundrect"):
            preset = {"rect": MSO_SHAPE.RECTANGLE, "circle": MSO_SHAPE.OVAL,
                      "roundrect": MSO_SHAPE.ROUNDED_RECTANGLE}[kind]
            shape = shapes.add_shape(preset, *box)
            if kind == "roundrect":
                shape.adjustments[0] = p["radius"] / float(min(p["w"], p["h"]))
            shape.fill.solid()
            shape.fill.fore_color.rgb = colour_of(p["fill"], pal)
            plain(shape)
        elif kind in ("picture", "fruit", "sticker", "buddy", "confetti"):
            if kind == "fruit" and fruit is None:
                return None
            data = {"fruit": fruit, "sticker": stickers[pal["sticker"]], "buddy": buddies[BUDDY[layout]],
                    "confetti": dots, "picture": photo}[kind]
            shape = shapes.add_picture(io.BytesIO(data), *box)
            if kind == "picture":  # the square placeholder, cropped to the slot
                if p["w"] >= p["h"]:
                    shape.crop_top = shape.crop_bottom = (1 - p["h"] / float(p["w"])) / 2
                else:
                    shape.crop_left = shape.crop_right = (1 - p["w"] / float(p["h"])) / 2
            elif kind == "confetti":  # the 1000 x 1500 sheet, cut to the field from its top
                shape.crop_bottom = 1 - p["h"] / float(CANVAS_H)
        elif kind == "text":
            shape = shapes.add_textbox(*box)
            frame = shape.text_frame
            frame.word_wrap = True
            frame.auto_size = MSO_AUTO_SIZE.NONE
            frame.margin_left = emu(p.get("inset_left", 0))
            frame.margin_right = frame.margin_top = frame.margin_bottom = 0
            frame.vertical_anchor = MSO_ANCHOR.MIDDLE if p.get("anchor") == "middle" else MSO_ANCHOR.TOP
            para = frame.paragraphs[0]
            para.alignment = PP_ALIGN.CENTER if p.get("align") == "centre" else PP_ALIGN.LEFT
            run = para.add_run()
            run.text = p["text"]
            run.font.name = p["face"]
            run.font.size = Pt(p["px"] * 0.75)
            run.font.bold = HEADING_BOLD and p["face"] == HEADING_FACE
            run.font.italic = bool(p.get("italic"))
            run.font.color.rgb = colour_of(p["colour"], pal)
        else:
            raise ValueError(kind)
        shape.name = p["name"]
        if p.get("rot"):
            shape.rotation = p["rot"] % 360
        return shape

    written = []
    for layout, pages in PAGES.items():
        prs = Presentation()
        prs.slide_width = Emu(CANVAS_W * EMU_PER_PX)
        prs.slide_height = Emu(CANVAS_H * EMU_PER_PX)
        size = prs.part._element.find(qn("p:sldSz"))
        if size is not None and "type" in size.attrib:
            del size.attrib["type"]  # the stock file says 4:3; this size is its own
        prs.core_properties.title = "TTK Template - " + TITLES[layout]
        prs.core_properties.author = "kitchen-pins"
        blank = prs.slide_layouts[6]
        for colour, page_kind in pages:
            slide = prs.slides.add_slide(blank)
            label = TITLES[layout] + " - " + colour + (" - " + page_kind if page_kind else "")
            slide._element.find(qn("p:cSld")).set("name", label)
            pal = PALETTES[layout][colour]
            for p in pieces_for(layout, colour, page_kind):
                if p["kind"] == "seam":
                    for circle, _ in flatten([p]):
                        draw(slide.shapes, circle, pal, layout)
                elif p["kind"] == "group":
                    group = slide.shapes.add_group_shape()
                    for child in p["children"]:
                        draw(group.shapes, child, pal, layout)
                    group.name = p["name"]
                    if p.get("rot"):
                        xfrm = group._element.find(qn("p:grpSpPr")).find(qn("a:xfrm"))
                        xfrm.set("rot", str(int(round((p["rot"] % 360) * 60000))))
                else:
                    draw(slide.shapes, p, pal, layout)
        path = os.path.join(out_dir, "ttk-template-%s.pptx" % layout)
        prs.save(path)
        written.append((path, len(pages)))
    return written, fruit is not None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=DEFAULT_OUT, help="folder to write the .pptx files to")
    parser.add_argument("--spec", action="store_true", help="print the piece tables for pinterest.md and stop")
    args = parser.parse_args(argv)
    if args.spec:
        print(spec())
        return
    try:
        import pptx  # noqa: F401
    except ImportError:
        sys.exit("python-pptx is not installed. See the top of this file for how to run it.")
    written, has_fruit = build(args.out)
    for path, slides in written:
        print("%s  %d slides  %d bytes" % (path, slides, os.path.getsize(path)))
    if not has_fruit:
        print("fruit-row.png was not found, so the fruit piece was left out")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
