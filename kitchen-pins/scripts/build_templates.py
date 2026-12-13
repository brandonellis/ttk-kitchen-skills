#!/usr/bin/env python3
"""Build the five pin templates as PowerPoint files that Canva can import.

How to run (needs python-pptx; nothing else beyond the standard library):

    python3 -m venv VENV && VENV/bin/pip install python-pptx   # VENV: any folder outside the skills
    VENV/bin/python -B build_templates.py            # writes ../templates/
    VENV/bin/python -B build_templates.py --out DIR  # writes somewhere else
    VENV/bin/python -B test_build_templates.py       # checks the files and the table

It writes one .pptx per layout, one slide per page of the template spec, at
1000 x 1500 px (96 px per inch). Every piece is a separate native object:
rectangles and circles with solid fills and no outline, text boxes holding
their field name as placeholder words, pictures cropped to their slots, real
rotation, and one group (the badge). No effects and no custom geometry.

The geometry lives in ONE place: the tables below. They mirror the piece
tables under "As Canva templates" in
../../kitchen-evidence/references/platforms/pinterest.md, and
test_build_templates.py compares the two, so they cannot drift silently.
Change a number here and in that file together.

The fruit row is ../templates/fruit-row.png: the site's own four fruit
drawings from ../../kitchen/references/home-page.html, rasterised once with
rsvg-convert at 116 px each and set side by side on a transparent ground.
When that file is missing the fruit pieces are left out.
"""
import argparse
import io
import math
import os
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(os.path.dirname(HERE), "templates")

# ------------------------------------------------------------------ tables

CANVAS_W, CANVAS_H = 1000, 1500     # px
EMU_PER_PX = 9525                   # 914400 EMU per inch / 96 px per inch
MARGIN = 60                         # every text box stays this far inside
CLEAR_CORNER = (820, 1320, 1000, 1500)  # Pinterest's buttons: x1, y1, x2, y2

HEADING_FACE = "Archivo Black"      # stand-in for the brand kit's heading face
ACCENT_FACE = "Georgia"             # set italic

TEAL, PINK, INK, WHITE, TEAL_LIGHT = "72A6AF", "E4ACAD", "32373C", "FFFFFF", "D5E4E7"

# One row per band colour: band fill, words on it, seam, the second colour
# (badge ring on Top band, chip on Label).
PAIRS = {
    "pink":     dict(band=PINK,  words=INK,   seam=PINK, badge=TEAL, chip=WHITE),
    "white":    dict(band=WHITE, words=INK,   seam=PINK, badge=TEAL, chip=PINK),
    "teal":     dict(band=TEAL,  words=INK,   seam=TEAL, badge=PINK, chip=WHITE),
    "charcoal": dict(band=INK,   words=WHITE, seam=INK,  badge=PINK, chip=PINK),
}

# Pages (slides) of each template, in the order the spec lists them.
PAGES = {
    "top-band": [("pink", None), ("white", None), ("charcoal", None)],
    "label":    [("white", None), ("pink", None)],
    "pair":     [("teal", None), ("pink", None), ("charcoal", None)],
    "list":     [("pink", "photo"), ("pink", "grid"), ("white", "photo"),
                 ("white", "grid"), ("charcoal", "photo"), ("charcoal", "grid")],
    "frame":    [("teal", None), ("pink", None), ("charcoal", None)],
}

TITLES = {"top-band": "Top band", "label": "Label", "pair": "Pair", "list": "List", "frame": "Frame"}

# Pieces, back to front. Positions and sizes in px from the top-left corner.
#   kind: picture | rect | circle | roundrect | text | seam | fruit | group
#   fill / colour: a key of PAIRS[colour] ("band", "words", ...) or a hex value
#   rot: degrees, clockwise positive, about the piece's own centre
# A piece may carry "only": a page kind ("photo" or "grid") it belongs to,
# and "on": {colour: {overrides}} for the few values that change by colour.

FOOTER = [
    dict(kind="rect", name="footer", x=0, y=1380, w=1000, h=120, fill=TEAL_LIGHT),
    dict(kind="text", name="address", x=60, y=1404, w=500, h=36, text="thetoddlerkitchen.com",
         face=HEADING_FACE, px=36, colour=INK),
    dict(kind="fruit", name="fruit-row", x=572, y=1390, w=244, h=50),
]


def seam(y, n=10, d=100, x=0):
    return dict(kind="seam", name="seam", x=x, y=y, w=d, h=d, n=n, fill="seam")


LAYOUTS = {
    "top-band": [
        dict(kind="picture", name="photo", x=0, y=380, w=1000, h=1000),
        seam(330),
        dict(kind="rect", name="band", x=0, y=0, w=1000, h=380, fill="band"),
        dict(kind="text", name="lead", x=60, y=60, w=880, h=79, face=HEADING_FACE, px=76, colour="words"),
        dict(kind="text", name="noun", x=60, y=143, w=880, h=170, face=HEADING_FACE, px=170, colour="words"),
        dict(kind="fruit", name="fruit-row-large", x=660, y=76, w=280, h=58),
        dict(kind="group", name="badge-group", rot=-8, children=[
            dict(kind="circle", name="badge", x=660, y=380, w=280, h=280, fill="badge"),
            dict(kind="circle", name="badge-centre", x=694, y=414, w=212, h=212, fill=WHITE),
            dict(kind="text", name="badge-number", x=694, y=450, w=212, h=99, face=HEADING_FACE, px=110,
                 colour=INK, align="centre"),
            dict(kind="text", name="badge-word", x=694, y=549, w=212, h=40, face=ACCENT_FACE, px=38,
                 colour=INK, align="centre", italic=True),
        ]),
    ] + FOOTER,
    "label": [
        dict(kind="picture", name="photo", x=0, y=0, w=1000, h=980),
        seam(930),
        dict(kind="rect", name="band", x=0, y=980, w=1000, h=400, fill="band"),
        dict(kind="text", name="lead", x=60, y=1010, w=880, h=87, face=HEADING_FACE, px=84, colour="words"),
        dict(kind="text", name="noun", x=60, y=1101, w=880, h=124, face=HEADING_FACE, px=124, colour="words"),
        dict(kind="roundrect", name="chip", x=60, y=1245, w=648, h=96, fill="chip", radius=16, rot=-2),
        dict(kind="text", name="accent", x=60, y=1245, w=648, h=96, face=ACCENT_FACE, px=80, colour=INK,
             italic=True, inset_left=28, anchor="middle", rot=-2),
    ] + FOOTER,
    "pair": [
        dict(kind="picture", name="photo-1", x=0, y=0, w=1000, h=700),
        seam(650),
        dict(kind="rect", name="band", x=0, y=700, w=1000, h=680, fill="band"),
        dict(kind="text", name="lead", x=60, y=730, w=880, h=79, face=HEADING_FACE, px=76, colour="words",
             on={"teal": dict(px=96, h=100)}),
        dict(kind="text", name="noun", x=60, y=813, w=880, h=150, face=HEADING_FACE, px=150, colour="words",
             on={"teal": dict(y=834)}),
    ] + FOOTER + [
        dict(kind="rect", name="card-backing", x=86, y=1021, w=828, h=358, fill=WHITE, rot=3),
        dict(kind="picture", name="photo-2", x=100, y=1035, w=800, h=330, rot=3),
    ],
    "list": [
        dict(kind="picture", name="photo", x=0, y=410, w=1000, h=970, only="photo"),
        dict(kind="rect", name="grid-backing", x=0, y=410, w=1000, h=970, fill=WHITE, only="grid"),
        dict(kind="picture", name="photo-1", x=0, y=410, w=494, h=479, only="grid"),
        dict(kind="picture", name="photo-2", x=506, y=410, w=494, h=479, only="grid"),
        dict(kind="picture", name="photo-3", x=0, y=901, w=494, h=479, only="grid"),
        dict(kind="picture", name="photo-4", x=506, y=901, w=494, h=479, only="grid"),
        seam(360),
        dict(kind="rect", name="band", x=0, y=0, w=1000, h=410, fill="band"),
        dict(kind="text", name="number", x=60, y=60, w=352, h=180, face=HEADING_FACE, px=180, colour="words"),
        dict(kind="text", name="accent", x=440, y=78, w=500, h=60, face=ACCENT_FACE, px=60, colour="words",
             italic=True),
        dict(kind="text", name="lead", x=440, y=146, w=500, h=87, face=HEADING_FACE, px=84, colour="words"),
        dict(kind="text", name="noun", x=60, y=248, w=880, h=124, face=HEADING_FACE, px=124, colour="words"),
    ] + FOOTER,
    "frame": [
        dict(kind="rect", name="band", x=0, y=0, w=1000, h=1380, fill="band"),
        dict(kind="picture", name="photo", x=60, y=310, w=880, h=1070),
        seam(255, n=8, d=110, x=60),
        dict(kind="text", name="lead", x=60, y=60, w=880, h=116, face=HEADING_FACE, px=112, colour="words"),
        dict(kind="text", name="noun", x=60, y=180, w=880, h=124, face=HEADING_FACE, px=124, colour="words"),
    ] + FOOTER,
}

# Pieces that may cross Pinterest's corner: full-width grounds and photos.
# Everything else (words, the badge, the chip, the fruit) must stay out.
BACKGROUND_PIECES = ("band", "footer", "photo", "seam", "card-backing", "grid-backing")


# ----------------------------------------------------------- pure helpers

def pieces_for(layout, colour, page_kind):
    """The layout's pieces for one page, with colour overrides applied and
    seams and groups left as they are (see flatten())."""
    out = []
    for piece in LAYOUTS[layout]:
        if piece.get("only") and piece["only"] != page_kind:
            continue
        p = dict(piece)
        p.update(p.pop("on", {}).get(colour, {}))
        out.append(p)
    return out


def flatten(pieces):
    """Every drawn object as (piece, group name or None): a seam becomes its
    circles, a group its children."""
    out = []
    for p in pieces:
        if p["kind"] == "seam":
            for i in range(p["n"]):
                c = dict(p, kind="circle", name="seam-%d" % (i + 1), x=p["x"] + i * p["w"])
                out.append((c, None))
        elif p["kind"] == "group":
            for child in p["children"]:
                out.append((dict(child, group_rot=p.get("rot", 0)), p["name"]))
        else:
            out.append((p, None))
    return out


def expected_names(layout, colour, page_kind, with_fruit=True):
    names = []
    for p, group in flatten(pieces_for(layout, colour, page_kind)):
        if p["kind"] == "fruit" and not with_fruit:
            continue
        names.append(p["name"])
    return names


def rotated_bounds(x, y, w, h, degrees):
    """The upright box that holds a w x h box rotated about its centre."""
    a = math.radians(degrees)
    bw = abs(w * math.cos(a)) + abs(h * math.sin(a))
    bh = abs(w * math.sin(a)) + abs(h * math.cos(a))
    cx, cy = x + w / 2, y + h / 2
    return cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2


def placeholder_png(size=400):
    """A flat teal-light square with a faint darker disc at its centre,
    written with the standard library only."""
    ground, mark = (0xD5, 0xE4, 0xE7), (0xC2, 0xD6, 0xDA)
    r2 = (size * 0.11) ** 2
    rows = bytearray()
    for yy in range(size):
        rows.append(0)
        for xx in range(size):
            inside = (xx - size / 2) ** 2 + (yy - size / 2) ** 2 <= r2
            rows.extend(mark if inside else ground)

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------ the builder

def build(out_dir=DEFAULT_OUT):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt

    os.makedirs(out_dir, exist_ok=True)
    fruit_path = os.path.join(out_dir, "fruit-row.png")
    if not os.path.exists(fruit_path):
        fruit_path = os.path.join(DEFAULT_OUT, "fruit-row.png")
    fruit = open(fruit_path, "rb").read() if os.path.exists(fruit_path) else None
    photo = placeholder_png()

    def emu(px):
        return Emu(int(round(px * EMU_PER_PX)))

    def colour_of(value, pair):
        return RGBColor.from_string(pair.get(value, value))

    def plain(shape):
        """Solid fill set by the caller; no outline, no theme style, no effects."""
        shape.line.fill.background()
        style = shape._element.find(qn("p:style"))
        if style is not None:
            shape._element.remove(style)
        shape.shadow.inherit = False

    def turn(shape, degrees):
        if degrees:
            shape.rotation = degrees % 360

    def draw(shapes, p, pair):
        kind = p["kind"]
        box = (emu(p["x"]), emu(p["y"]), emu(p["w"]), emu(p["h"]))
        if kind in ("rect", "circle", "roundrect"):
            preset = {"rect": MSO_SHAPE.RECTANGLE, "circle": MSO_SHAPE.OVAL,
                      "roundrect": MSO_SHAPE.ROUNDED_RECTANGLE}[kind]
            shape = shapes.add_shape(preset, *box)
            if kind == "roundrect":
                shape.adjustments[0] = p["radius"] / min(p["w"], p["h"])
            shape.fill.solid()
            shape.fill.fore_color.rgb = colour_of(p["fill"], pair)
            plain(shape)
        elif kind in ("picture", "fruit"):
            if kind == "fruit" and fruit is None:
                return None
            shape = shapes.add_picture(io.BytesIO(fruit if kind == "fruit" else photo), *box)
            if kind == "picture":  # the square placeholder, cropped to the slot
                if p["w"] >= p["h"]:
                    shape.crop_top = shape.crop_bottom = (1 - p["h"] / p["w"]) / 2
                else:
                    shape.crop_left = shape.crop_right = (1 - p["w"] / p["h"]) / 2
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
            run.text = p.get("text", p["name"])
            run.font.name = p["face"]
            run.font.size = Pt(p["px"] * 0.75)
            run.font.bold = False
            run.font.italic = bool(p.get("italic"))
            run.font.color.rgb = colour_of(p["colour"], pair)
        else:
            raise ValueError(kind)
        shape.name = p["name"]
        turn(shape, p.get("rot", 0))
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
            pair = PAIRS[colour]
            for p in pieces_for(layout, colour, page_kind):
                if p["kind"] == "seam":
                    for circle, _ in flatten([p]):
                        draw(slide.shapes, circle, pair)
                elif p["kind"] == "group":
                    group = slide.shapes.add_group_shape()
                    for child in p["children"]:
                        draw(group.shapes, child, pair)
                    group.name = p["name"]
                    if p.get("rot"):
                        xfrm = group._element.find(qn("p:grpSpPr")).find(qn("a:xfrm"))
                        xfrm.set("rot", str(int(round((p["rot"] % 360) * 60000))))
                else:
                    draw(slide.shapes, p, pair)
        path = os.path.join(out_dir, "ttk-template-%s.pptx" % layout)
        prs.save(path)
        written.append((path, len(pages)))
    return written, fruit is not None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=DEFAULT_OUT, help="folder to write the .pptx files to")
    args = parser.parse_args(argv)
    try:
        import pptx  # noqa: F401
    except ImportError:
        sys.exit("python-pptx is not installed. See the top of this file for how to run it.")
    written, has_fruit = build(args.out)
    for path, slides in written:
        print("%s  %d slides  %d bytes" % (path, slides, os.path.getsize(path)))
    if not has_fruit:
        print("fruit-row.png was not found, so the fruit pieces were left out")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
