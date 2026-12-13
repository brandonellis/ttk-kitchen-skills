# Platform profile: Pinterest pin

Loaded by `kitchen-evidence` (scan, mine, results) and `kitchen-pins` (every
mode). Every character limit used by `kitchen-pins` lives here and nowhere
else (E4). A later platform is one new file with these same eight headings.

## Intent

Search. People come to Pinterest with a question ("easy toddler lunch",
"banana muffins no added sugar") and save what answers it. So a pin states
the answer, keyword first. Tension and suspense, the reel's tools, cost a
pin its search match.

## Hook surface

What a person reads before deciding to save or tap, in order:

1. **Overlay text** on the image, 3 to 7 words, built on the pin's keyword.
2. **Pin title**, keyword first.
3. The first line of the description, which shows on the close-up view.

A platform's own numbers carry titles and descriptions, not the overlay
words. Overlay patterns come from scans and teardowns only.

## Ranking metric

The machine copy is the `pinterest` metric rule in `../vocabulary.json`. In
words, the first that is present:

1. Outbound clicks - a visit to the post, the thing the pin is for. Measured.
2. Saves - intent to make it later. Measured.
3. Pin clicks - a close-up open. Measured.
4. Impressions - reach only. Measured, and the weakest of the four.
5. Search position - from a public scan, ascending, 1 is best. Public.

Rank against the account's own median, never against other accounts.

## Specs

| Spec | Value | Source | Checked |
|---|---|---|---|
| Pin size | 1000 x 1500 px, 2:3 vertical. Taller pins can be cut off in feeds. | Pinterest Business, "Make ads that perform" (business.pinterest.com/creative-best-practices), opened and read: "We recommend using a 2:3 aspect ratio, or 1000 x 1500 pixels. Larger aspect ratios may get cut off in people's feeds." | 2026-12-13 |
| Title | 100 characters at most. The keyword sits inside the first 40, which are the ones most likely to show. Aim for 40 to 70. | The same page: "Pin title: Up to 100 characters. The first 40 are most likely to show for people on the platform." The 40 to 70 aim is house guidance. | 2026-12-13 |
| Description | 800 characters at most. Aim for 300 to 500. | The same page: "Pin description: Up to 800 characters." The 300 to 500 aim is house guidance: enough for the keyword, two or three related phrases and a true detail. | 2026-12-13 |
| Alt text | 500 characters at most. Aim for 150 to 300. | Limit: as for the title. Aim: the emailed `kitchen-pins` skill. | 2026-11-29 |
| Link | 2,048 characters at most. | As for the title. | 2026-11-29 |
| Overlay | 3 to 7 words in two parts: a lead of supporting words and the dish noun, plus the count on List. Each line sits on its own strip and takes its size from its letters ("Line size", under the design brief), never below 96 px on the canvas, about 23 px when shown 236 px wide, the phone grid width. Noun: one line, at most 16 characters. Lead: at most 16 characters a line, and 14 or fewer keeps it at full size; two lines on Top band (`lead-top` above `lead`), one elsewhere; at most 11 characters on Pair, so the fruit has room, and 7 on List. The one extra fact is not counted in the 3 to 7: the accent on Label, at most 16 characters; the sticker on Top band, a number of at most 3 characters and one word of at most 11. List number: at most 4 characters; its accent, at most 12. | Word count: house rule from the emailed `kitchen-pins` skill and design review DD5. Line limits: the layout review of 2026-12-13, fourth pass, from the template files drawn at 1000 x 1500 and at 236 px in Lilita One, the face the files name. Not a Pinterest limit. | 2026-12-13 |
| Hashtags | None. Pinterest ranks on keywords, and the site has never used them. Add them only when asked. | House rule from the emailed `kitchen-pins` skill. | 2026-11-29 |
| Bottom-right corner | Keep 180 x 180 px clear. Pinterest places its buttons there. | Emailed `kitchen-pins` skill; size from design review DD5. | 2026-11-29 |

When a live run finds a limit that disagrees with this table, the live form
wins: say so in the handback and record it under "vocabulary suggestions" in
the next results brief, so the repo is corrected.

## Lead time

Plan 30 to 45 days ahead of the season: what parents will search a recipe
for shows up on Pinterest that early. Source: `../../../kitchen-hooks/references/performance-and-trends.md`
("Pinterest Trends", lines 66-68), the suite's standing guidance.

Checked against Pinterest's own guidance on 2026-11-29: Pinterest Creators,
"Leverage seasonal trends and moments"
(create.pinterest.com/blog/leverage-seasonal-trends-moments, 2025-08-27),
says to launch content 4 to 6 weeks before a big moment, which is 28 to 42
days and agrees with the figure above. Pinterest Business, "Holiday 2026
starts now: A Pinterest guide to success" (business.pinterest.com/blog,
search-result excerpt), says holiday activity starts as early as September
and advises going live between September and November. So for the
November and December holidays, start in September; for every other season,
use 30 to 45 days.

`kitchen-pins next` reads the seasonal calendar for today plus this lead time.

## Source ladder

Take the highest rung reached, say which rung it was, and grade what came
back. A missing rung is reported, never filled in.

| Rung | Source | Grade |
|---|---|---|
| 1 | Any connected Pinterest analytics source on Ali's account (a connector or token the session has). The skills name no single vendor. | Measured |
| 2 | Google Analytics: sessions by `utm_content` and landing page, through any connected Google Analytics tool. Ties a session to one pin through the link register. | Measured |
| 3 | Pinterest search results, autocomplete, guided-search chips and Pinterest Trends (trends.pinterest.com), read in public. No clicks or saves; rank on search position. | Public |
| - | Something the user offers (a screenshot or an export of the account's own Pinterest Analytics): used when offered, never asked for. | Measured |

Rungs 1 and 2 are own numbers, and the connected platform is the source:
when neither is connected, say "no own-numbers source connected" and carry
on without them. Rung 3 is niche signal: what wins this search today, for
anyone.

## Tool ladder

For reading Pinterest in public (rung 3), in order:

1. **Claude Code:** the gstack `/browse` skill (never the Chrome MCP tools),
   then web search (`site:pinterest.com <term>` and Pinterest phrasing).
2. **Cowork or claude.ai:** the host's own browser tool (load its skill first,
   for example `built-in-browser`), then web search.

A pin link the user gives is read like any other page. A screenshot is used
when offered, never asked for.

Pinterest search often sits behind a login wall. Fall one rung, say which
rung was reached, and never retry aggressively. When nothing reads the
page, say so and leave that source out. Read only: never save, follow,
comment or pin.

## Producer notes

### Copy

- Title: the keyword phrase first and inside the first 40 characters, then
  a benefit or audience, Title Case.
- Description: the keyword in the first sentence as natural language, two or
  three related phrases from the cluster, one or two true details from the
  post, a soft call to action ("Get the recipe on The Toddler Kitchen"), no
  hashtags. At most one exclamation mark.
- Alt text: describe the image for someone who cannot see it, quote the
  overlay, use the keyword once, and never start with "Image of".
- Voice: `../../../kitchen-hooks/references/ttk-voice.md`. Rules:
  `../../../kitchen-hooks/references/hook-writing-floor.md`.

### Boards

- Each pin goes on one board: the existing board whose name carries the
  pin's keyword or theme ("Toddler Snacks", "Toddler Lunch Ideas"). Read
  the account's boards from the connected Pinterest platform, or from its
  public profile page.
- No board fits: say so, and suggest a board name with the keyword in it
  and a short description that says what the board holds and who it is
  for. Ali creates boards; the skill never does.
- Why: Pinterest's own advice is to add keywords to board names and to
  group pins into topic boards (Pinterest Creators, "Leverage seasonal
  trends and moments",
  create.pinterest.com/blog/leverage-seasonal-trends-moments, 2025-08-27).

### Design brief for each pin (sent to Canva in plain words)

Used on route B, when a layout has no template yet. A generator cannot be
trusted with tilted strips, a keyline, the sticker or the fruit row, so the
brief asks for the plain build of the layout: flat bands with straight
edges, nothing rotated, nothing on the photo. The labels belong to the
templates. The generator has no other context, so the brief carries every
rule. Send the block below with its blanks filled, followed by the block
for that pin's layout from "The five layouts". Sizes go in px and colours as
hex codes. The lines are in order of importance: when a generator cannot do
everything, the first lines are the ones that must hold. On route B the
band takes the page colour, except that a teal page becomes pink on Top
band, Label and List, whose plain build has words under 96 px. A mango
page takes a mango band with #32373C words.

> Make one Pinterest pin, 1000 x 1500 px, vertical 2:3. Follow every line.
>
> 1. **Photo.** Use the uploaded photo "<asset name>" exactly as it is. It
>    fills its frame edge to edge, with the food in the middle of the
>    frame. Do not replace it, redraw it or generate another. Do not add a
>    filter, tint, blur, shadow, border or rounded corners. Do not put
>    words, shapes, icons or a logo on top of it.
> 2. **Words.** Put only these words on the pin, spelled and capitalised
>    as written, each on its own line: <lead>; <noun>; <the accent, or the
>    number and accent, when the layout has one>; thetoddlerkitchen.com.
>    Do not add, drop or change a word: no "recipe", no "yum", no call to
>    action, no arrows, no emoji, no hashtags.
> 3. **Bands.** Every word sits on a flat, solid, fully opaque band with
>    straight edges, never on the photo. The layout below gives each
>    band's place in px. Do not move, resize, round, curve, tilt or fade a
>    band.
> 4. **Type.** One typeface: the brand kit's heading face at its heaviest
>    weight, or a plain heavy sans when there is no brand kit. Every line
>    is left-aligned, 60 px from the left edge. Do not use a script,
>    handwritten, slab, condensed or outlined face, and no serif except
>    where the layout names Georgia italic. Do not set words in all
>    capitals. No text shadow, outline, glow, gradient, curve or rotation.
> 5. **Size of the words.** The noun is the largest type on the pin: one
>    line, as large as fits inside 880 px, up to the size the layout gives
>    and never below 96 px. The lead sits above it at the smaller size the
>    layout gives. Do not wrap the noun onto a second line.
> 6. **Colours.** Band <band hex> with words <text hex>. Chip <chip hex>
>    with words #32373C. Footer #D5E4E7 with words #32373C. Flat fills
>    only. Do not put white words on #72A6AF or on #E4ACAD. Do not use any
>    other colour, a gradient or transparency.
> 7. **Margins.** Every word stays at least 60 px from every edge. The
>    bottom-right corner, 180 px wide and 180 px tall, holds no words, logo
>    or shape: Pinterest puts its buttons there.
> 8. **Footer.** A flat #D5E4E7 strip, full width, from 1380 px down to
>    the bottom edge. In it, "thetoddlerkitchen.com", bold, 36 px, #32373C,
>    60 px from the left, its lower edge 60 px above the bottom of the
>    canvas. Do not add a logo, an icon or an illustration, and do not
>    invent one.
> 9. **Nothing else.** No frames, stickers, badges, dividers, patterns,
>    drop shadows, curved edges, extra photos or decorative shapes.

On either route, the words and the photo are fitted to the layout first:

- **Lead and noun.** Split the overlay in two: the noun is the dish word
  or two at its end ("Quesadillas", "Breakfast Bars"), and the lead is the
  supporting words before it ("Sheet Pan Black Bean"). On Top band a long
  lead goes on two lines, `lead-top` above `lead`, split where the phrase
  breaks ("Sheet Pan" / "Black Bean"); a short one uses `lead` alone.
  Limits are in Specs, "Overlay". When a keyword will not fit, move a word
  to the pin title, which still carries the whole keyword. No line wraps.
- **Line size.** A Canva text box does not shrink to fit, so each line's
  size is set from its letters. Count them: i, j, l, capital I, spaces and
  punctuation count a half; m and w, small or capital, count one and a
  half; every other character counts one. The size in px is 1590 divided
  by that count, rounded down, and never more than 116 for a lead line or
  170 for the noun. Under 96 px the line is too long: move a word to the
  pin title. "Quesadillas" counts 9.5, so 167 px; "Breakfast Bars" counts
  13.5, so 117 px. The 1590 was measured for Lilita One, the face the
  files name.
- **Strip width.** A strip hugs its line. A line's room is its count x
  its size x 0.54, in px. A strip is 146 px wider than its line's room,
  and the white keyline behind it 20 px wider again. The lead strip on
  List, which does not run off the edge, is 92 px wider than its line's
  room. The tape on Label is 88 px plus 42 px for each character of the
  accent.
- **The one extra fact** (optional), from the post only: a number and one
  word for Top band's sticker ("28 minutes", "6 ingredients"), or a short
  phrase for Label's tape ("no added sugar", "for the lunchbox"). It is
  set in Georgia italic, and it is that pin's only Georgia. On List the
  sticker carries the count and its unit ("25+ easy ideas"). Pair and
  Frame have none. In the sticker the number is 139 px for one or two
  characters, 109 for three and 84 for four; the word is 50 px up to 8
  characters, 42 for 9 or 10 and 36 for 11 or 12.
- **Photo.** The post's own photo, with no words on it already (a labelled
  ingredient shot or an older pin graphic is not usable) and no other
  brand's packaging in the crop. Crop medium or tight, so one dish fills
  the frame.
- **Where the labels land.** On Top band the strips cover the photo's top
  left, down to about 700 px, and the sticker with its fruit covers a
  patch about 430 px across on the right, centred 830 px down: crop so the
  food sits in the lower half and both fall on background or plate rim. No
  such patch: leave the sticker group off. No clear top: use Label. On
  Pair the strips cover the join, about 170 px of the upper photo and
  215 px of the lower one: keep each subject in the middle of its own
  photo. On Label, List and Frame only the tape and the fruit touch the
  photo's edge.
- **Busy photo** (many items or many colours): Label, List or Frame, where
  the words sit on the colour field.
- **Decor.** The tilts, the rounded strips and keylines, the sticker, the
  fruit, the confetti, the tape, the scalloped join and the fruit row stay
  out of a generated pin: a generator draws its own. They belong to the
  templates below.

### The five layouts

One family: labels, made to read as a toddler's food at a glance. The photo
runs as large as it can, and each line of the title sits on its own rounded
strip of colour with a white keyline, in a chunky rounded face. The lines
of a stack tilt opposite ways, 2.5 degrees up and 1.5 down, like stickers
put on by hand. Lead lines are 116 px and the dish noun up to 170 px, so
every line reads at phone-grid size. The one extra fact rides on a
scalloped sticker, the fluted rim of the muffin liners in so many of the
site's photos, or on a strip of white tape. Each layout carries one of the
site's own fruit drawings as a cut-out sticker, and each colour field is
scattered with confetti dots, like the spotted plates in the photos. Where
a field meets a photo, scallops run along the join. A white pill at the
bottom left carries the address and the fruit row. Positions are px on the
1000 x 1500 canvas, from its top-left corner.

| Layout | Job | Use it for | How it is built | Its own piece | Its fruit | Photo |
|---|---|---|---|---|---|---|
| **Top band** | Names the dish. | The strongest-demand angle of a recipe post, when the top of the photo is background or plate rim. | The photo fills the pin. Two or three strips at the top left. | The sticker: a number and one Georgia italic word on a scalloped ring, 330 px, tilted, on the photo's right. | Strawberry, tucked against the sticker | The whole pin |
| **Label** | Says one attribute or use under the dish name. | An attribute or use angle (no added sugar, freezer-friendly, for the lunchbox), and any photo with no clear space, because nothing sits on it. | The photo on top, 900 px tall, and a colour field below with a scalloped join. Two strips on the field. | The tape: the attribute in Georgia italic on white, across the join. | Peach, at the tape's left end | 60 percent, uncovered |
| **Pair** | Two different photos: the finished dish large, a step or a second setting below. | A how-to or use-case angle, when the post has a second, different photo. | The finished dish on top, 900 px tall, and the second photo below. Two strips across the join. | The join: the finished dish above the labels, the step below them. | Mango, sitting on the noun strip's right end | Two photos, the first the larger |
| **List** | Leads with the count. | The strongest-demand angle of a roundup whose title carries a number. | A colour field on top, 640 px tall, with a scalloped join, and one photo or four below. One strip beside the sticker and the noun strip under them. | The sticker carries the count and its unit. | Avocado, tucked against the sticker | 57 percent, uncovered |
| **Frame** | The colour wraps the photo, so a repeated photo reads as a different pin. | The third pin when the post has one usable photo, or a photo with cluttered edges. | A colour field all round. The photo as a snapshot with a white border, tilted 2.5 degrees. Two strips over its top. | The snapshot. | Avocado, on the snapshot's lower left corner | 52 percent |

A recipe post takes Top band, Label, and Pair or Frame. A roundup takes
List, Label, and Pair or Top band. With one usable photo: Top band, Label
and Frame, each cropped differently (medium, tight, wide). The three pins
never share a layout or a page colour, and Pair never shows two crops of
one photo.

Pop is not clutter. A pin holds at most three sets of words - the title,
the one extra fact and the address - one sticker or tape at most, and one
fruit. Georgia italic appears once on a pin at most. On Top band and Pair
the strips sit on the photo, so the crop keeps the food clear of them; on
Label, List and Frame nothing sits on the food. The fruit is the brand's
decor, not an ingredient list: it stays the same whatever the recipe.

The layout block that follows the brief on route B, one per pin. Each is
the plain build, with flat bands: the templates carry the labels, the
sticker, the fruit and the tilt.

> **Layout: Top band.**
> - Band: full width, from the top edge down to 380 px, in the band colour.
> - Lead: on the band, 76 px, starting 60 px from the top, in one or two
>   lines as written.
> - Noun: directly under the lead, one line, up to 170 px.
> - Photo: full width, from 380 px down to 1380 px.
> - Footer: from 1380 px to the bottom edge.

> **Layout: Label.**
> - Photo: full width, from the top edge down to 980 px.
> - Band: full width, from 980 px to 1380 px, in the band colour.
> - Lead: on the band, 84 px, starting at 1010 px. Noun: directly under
>   it, one line, up to 124 px.
> - Chip: a flat rectangle with slightly rounded corners in the chip
>   colour, 96 px tall, starting 60 px from the left at 1245 px, just wide
>   enough for its words and ending left of 820 px. In it, the accent in
>   Georgia italic, regular weight, 80 px, #32373C. This is the only serif
>   on the pin. Do not make it bold and do not swap it for a script face.
> - Footer: from 1380 px to the bottom edge.

> **Layout: Pair.**
> - First photo "<asset 1>", the finished dish: full width, from the top
>   edge down to 700 px.
> - Band: full width, from 700 px to 1040 px, in the band colour. Lead:
>   76 px (96 px on a #72A6AF band), starting at 730 px. Noun: directly
>   under it, one line, up to 150 px.
> - Second photo "<asset 2>", the step or the second setting: full width,
>   from 1040 px to 1380 px.
> - Do not use one photo twice. Do not put a gap, a line or a border
>   between the photos and the band.
> - Footer: from 1380 px to the bottom edge.

> **Layout: List.**
> - Band: full width, from the top edge down to 410 px, in the band colour.
> - Number: "<number>", heaviest weight, 180 px, 60 px from the left and
>   60 px from the top.
> - Accent: "<accent>" in Georgia italic, regular weight, 60 px, 28 px to
>   the right of the number, starting 78 px from the top. This is the only
>   serif on the pin. Do not make it bold and do not swap it for a script
>   face.
> - Lead: 84 px, directly under the accent, starting 146 px from the top.
> - Noun: one line, up to 124 px, 60 px from the left, starting 248 px
>   from the top.
> - Photo: full width, from 410 px to 1380 px. As a grid: four photos, two
>   across and two down, each filling its cell, with a 12 px #FFFFFF gap.
> - Footer: from 1380 px to the bottom edge.

> **Layout: Frame.**
> - Field: the band colour fills the canvas from the top edge down to
>   1380 px.
> - Lead: up to 112 px, starting 60 px from the top. Noun: directly under
>   it, one line, up to 124 px.
> - Photo: a plain rectangle on the field, from 60 px to 940 px across and
>   from 310 px down to 1380 px, so the field shows as a 60 px border on
>   its left and right. Square corners, no shadow, no tilt.
> - Footer: from 1380 px to the bottom edge.

Checked against Pinterest's own guidance on 2026-12-13, both pages read
through a fetch tool. Pinterest Business, "Make ads that perform"
(business.pinterest.com/creative-best-practices, undated), puts the visual
in the middle, the key message as text overlay at the top and extra
details at the bottom: the Top band shape. Pinterest Creators, "Food on
Pinterest: Content that performs and ideas you can try"
(create.pinterest.com/blog/food-content-ideas-examples, 2026-08-01),
reports from its own analysis that naming the dish in a small, readable
overlay often lined up with higher click rates (so the noun leads); that
top pins often paired a short headline with a brief line such as "30
minutes" or "freezer-friendly" (the sticker and the tape); that most top
pins showed one hero dish in a medium or tight crop (so Pair's first
photo is the larger); and that about 45 percent of top traffic-driving
pins used more than one image to show steps or angles (so Pair stays,
with two real photos). Tailwind's 2025 benchmark, part 2
(tailwindapp.com/pinterest-marketing/research/2025-benchmark-study-part-2,
2024-12-09), flagged over-customized designs among viral pins, which is
why a pin keeps to one family and one piece of its own.

One known trade. That Pinterest page says "small" for the overlay. The
third pass, 2026-12-13, sets the overlay larger than that at the owner's
direction, because the earlier, smaller pins read as bland in the feed.
The overlay still names the dish and still stays off the food. If own
numbers later show the smaller overlay earning more outbound clicks,
that is the evidence to go back on.

### Approved overlay colour pairs (design review DD7)

| Fill | Words | Contrast | Use |
|---|---|---|---|
| pink #E4ACAD | #32373C | 6.18:1 | a strip, at any type size; a colour field; the sticker's ring and confetti, with no words on them |
| white #FFFFFF | #32373C | 12.02:1 | lead strips on a colour field; the tape; the centre of every sticker; the address pill; the keyline round every strip and fruit, with no words on it |
| teal #72A6AF | #32373C | 4.46:1 | a strip, where every word is heavy and 96 px or more (3:1 is the bar for large bold type); a colour field; the sticker's ring and confetti; never under Georgia italic or the address |
| mango #E8C47A | #32373C | 7.42:1 | a strip, at any type size; a colour field; the sticker's ring and confetti. The yellow of the site's own mango drawing, approved by the owner for the pins on 2026-12-13 |
| strawberry #E26B6B | none | - | the sticker's ring and confetti only, never under words. The red of the site's own strawberry drawing, approved by the owner for the pins on 2026-12-13 |
| charcoal #32373C | white #FFFFFF | 12.02:1 | route B only, as a band. The templates use charcoal for words, not for fills |

Never: white text on teal (2.70:1), on pink (1.94:1) or on mango; teal, pink
or mango text on white. Confetti also carries the leaf green of the fruit
drawings (#7BA374), as dots only. Ratios computed with the WCAG formula,
2026-11-29; mango added 2026-12-13.

#### Page colours

Every template has one page per colour, and the page sets every colour on
the pin, so filling a copy never recolours anything. Across the three pins
of a set, use three different page colours.

| Layouts | Page | Lead strips | Noun strip | Colour field | Sticker ring |
|---|---|---|---|---|---|
| Top band, Pair (strips on the photo) | pink | mango | pink | none | strawberry |
| Top band, Pair | teal | pink | teal | none | mango |
| Top band, Pair | mango | teal | mango | none | strawberry |
| Label, List, Frame (strips on a field) | pink | white | mango | pink | teal |
| Label, List, Frame | teal | white | pink | teal | mango |
| Label, List, Frame | mango | white | teal | mango | strawberry |

Every word on a strip is #32373C. The tape is white with #32373C words on
every page.

### As Canva templates

This is the default route for building a pin (`kitchen-pins`, step 8, route
A): a copied template keeps the fonts, the layout and the photo it is given,
which a generator is not promised to do. The templates ship with the skill
as PowerPoint files in `kitchen-pins/templates/`, one per layout, and the
skill's `templates` mode imports each into Ali's Canva as an editable
design, so nobody builds them by hand. Each file is 1000 x 1500 px, with one
slide per page listed below, and every piece is a separate, named object at
the place the piece tables give. The files are written by
`kitchen-pins/scripts/build_templates.py`, which holds the measurements;
`build_templates.py --spec` prints the piece tables below, and
`test_build_templates.py` fails when the two disagree, so change the script
and paste its tables here. Name each imported design exactly as below. Each
text field holds sample words, the same on every page of its template, so
the skill can find the field and replace them; each photo slot holds the
placeholder picture, a plate of the site's fruit drawings.

| Template | File | Fields, with their sample words | Pages, in order |
|---|---|---|---|
| `TTK Template - Top band` | `ttk-template-top-band.pptx` | `photo`; `lead-top` "Sheet Pan"; `lead` "Black Bean"; `noun` "Quesadillas"; `badge-number` "28"; `badge-word` "minutes" | 3: pink, teal, mango |
| `TTK Template - Label` | `ttk-template-label.pptx` | `photo`; `lead` "Black Bean"; `noun` "Quesadillas"; `accent` "for the lunchbox" | 3: teal, pink, mango |
| `TTK Template - Pair` | `ttk-template-pair.pptx` | `photo-1`, the finished dish, on top; `photo-2`; `lead` "How to Make"; `noun` "Quesadillas" | 3: mango, pink, teal |
| `TTK Template - List` | `ttk-template-list.pptx` | `number` "25+"; `accent` "easy ideas"; `lead` "Healthy"; `noun` "Toddler Snacks"; `photo`, or `photo-1` to `photo-4` | 6: pink, teal, mango, each first with one photo and then with four |
| `TTK Template - Frame` | `ttk-template-frame.pptx` | `photo`; `lead` "Easy Toddler"; `noun` "Breakfast Bars" | 3: teal, pink, mango |

**Data fields.** The `templates` mode tags each field above as a Canva
data field, named as the field with underscores for hyphens (`lead_top`,
`badge_number`, `photo_1`), `text` for words and `image` for photos, the
same name on every page. A pin starts as a copy of the one page for its
colour, so every pin is its own one-page design, and the copy is filled
by name with `autofill-design`. Autofill keeps the layout, fonts and
colours exactly as designed and does not size a line, so steps 2 to 5
below still follow. A copy with no data fields is filled by finding the
sample words: that covers a template that has not been tagged and a Canva
plan below Pro, which Canva says autofill needs. Read from Canva's
published skills (github.com/canva-sdks/canva-skills) and its developer
pages on 2026-12-13; not run live.

Filling a copy, in this order:

1. **Words.** Replace each field's sample words with the pin's: by data
   field when the template is tagged, by finding the sample words when it
   is not.
2. **Sizes.** Set each line's size from its letters ("Line size", above),
   and the sticker's number and word to the sizes given under "The one
   extra fact".
3. **Strips.** Set each strip to the width "Strip width" gives for its new
   line, and the keyline behind it to 20 px more. Leave their positions
   alone: a strip grows and shrinks at its right end.
4. **What the pin does not have.** A pin with a one-line lead on Top band
   loses `lead-top`, `lead-top-strip` and `lead-top-keyline`. A pin with
   no fact loses `badge-group`, which holds the sticker, its two words
   and the fruit, or those four pieces if the group did not survive the
   import. On Pair, a lead that runs past 11 characters loses `buddy`.
5. **Photos.** Put each photo into its slot, by data field or by hand,
   then look at it there: the dish fills the slot as the placeholder did.
   Crop or move a photo that arrived small or off-centre.

Nothing else changes: not a colour, a face, a tilt or a position.

The piece tables are the reference for what each file contains, back to
front. Position is the piece's own top-left corner in px, before its own
turn; Turn is in degrees about the piece's own centre, and a minus sign is
anticlockwise. Each line of a stack is laid out upright and then turned
about the middle of its left end, which is why its pieces sit at uneven
numbers and start left of the canvas: the files hold exactly these numbers.
Every object in a file carries its piece name.

**`TTK Template - Top band`**, back to front:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `photo` | Picture | 0, 0 | 1000 x 1500 | 0 |  |
| `lead-top-keyline` | Rounded rectangle | -50, 85 | 699 x 172 | -2.5 | #FFFFFF; corners rounded 38 px |
| `lead-top-strip` | Rounded rectangle | -40, 95 | 679 x 152 | -2.5 | lead strip colour; corners rounded 28 px |
| `lead-top` | Text, heading face, 116 px | -40, 88 | 1000 x 152 | -2.5 | "Sheet Pan", #32373C; words start 100 px in |
| `lead-keyline` | Rounded rectangle | -50, 305 | 730 x 172 | 1.5 | #FFFFFF; corners rounded 38 px |
| `lead-strip` | Rounded rectangle | -40, 315 | 710 x 152 | 1.5 | lead strip colour; corners rounded 28 px |
| `lead` | Text, heading face, 116 px | -40, 319 | 1000 x 152 | 1.5 | "Black Bean", #32373C; words start 100 px in |
| `noun-keyline` | Rounded rectangle | -50, 470 | 1023 x 220 | -2.5 | #FFFFFF; corners rounded 38 px |
| `noun-strip` | Rounded rectangle | -40, 480 | 1003 x 200 | -2.5 | noun strip colour; corners rounded 28 px |
| `noun` | Text, heading face, 167 px | -40, 480 | 1000 x 200 | -2.5 | "Quesadillas", the noun strip's word colour; words start 100 px in |
| `sticker` | Picture: the sticker | 631, 675 | 350 x 350 | 0 | in `badge-group` |
| `badge-number` | Text, heading face, 139 px | 641, 752 | 330 x 126 | 0 | "28", #32373C; centred; in `badge-group` |
| `badge-word` | Text, Georgia italic, 50 px | 641, 874 | 330 x 56 | 0 | "minutes", #32373C; centred; in `badge-group` |
| `buddy` | Picture: the fruit | 525, 623 | 250 x 250 | -12 | in `badge-group` |
| `badge-group` | Group of the 4 pieces above | | | 8 | turned as one |

**`TTK Template - Label`**, back to front:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `photo` | Picture | 0, 0 | 1000 x 910 | 0 |  |
| `seam-1` to `seam-10` | 10 circles | x 0 to 900 in steps of 100, y 850 | 100 x 100 each | 0 | field colour; behind `field`, so half of each circle shows on the photo |
| `field` | Rectangle | 0, 900 | 1000 x 600 | 0 | field colour |
| `confetti` | Picture: confetti | 0, 900 | 1000 x 600 | 0 |  |
| `lead-keyline` | Rounded rectangle | -50, 933 | 730 x 172 | 1.5 | #FFFFFF; corners rounded 38 px |
| `lead-strip` | Rounded rectangle | -40, 943 | 710 x 152 | 1.5 | lead strip colour; corners rounded 28 px |
| `lead` | Text, heading face, 116 px | -40, 947 | 1000 x 152 | 1.5 | "Black Bean", #32373C; words start 100 px in |
| `noun-keyline` | Rounded rectangle | -50, 1098 | 1023 x 220 | -2.5 | #FFFFFF; corners rounded 38 px |
| `noun-strip` | Rounded rectangle | -40, 1108 | 1003 x 200 | -2.5 | noun strip colour; corners rounded 28 px |
| `noun` | Text, heading face, 167 px | -40, 1108 | 1000 x 200 | -2.5 | "Quesadillas", the noun strip's word colour; words start 100 px in |
| `tape` | Rounded rectangle | 180, 790 | 760 x 132 | -2 | #FFFFFF; corners rounded 24 px |
| `accent` | Text, Georgia italic, 84 px | 180, 790 | 760 x 132 | -2 | "for the lunchbox", #32373C; words start 44 px in |
| `buddy` | Picture: the fruit | 0, 742 | 236 x 236 | -10 |  |

**`TTK Template - Pair`**, back to front:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `photo-1` | Picture | 0, 0 | 1000 x 900 | 0 |  |
| `photo-2` | Picture | 0, 912 | 1000 x 588 | 0 |  |
| `lead-keyline` | Rounded rectangle | -50, 731 | 856 x 172 | 1.5 | #FFFFFF; corners rounded 38 px |
| `lead-strip` | Rounded rectangle | -40, 741 | 836 x 152 | 1.5 | lead strip colour; corners rounded 28 px |
| `lead` | Text, heading face, 116 px | -40, 743 | 1000 x 152 | 1.5 | "How to Make", #32373C; words start 100 px in |
| `noun-keyline` | Rounded rectangle | -50, 894 | 1023 x 220 | -2.5 | #FFFFFF; corners rounded 38 px |
| `noun-strip` | Rounded rectangle | -40, 904 | 1003 x 200 | -2.5 | noun strip colour; corners rounded 28 px |
| `noun` | Text, heading face, 167 px | -40, 904 | 1000 x 200 | -2.5 | "Quesadillas", the noun strip's word colour; words start 100 px in |
| `buddy` | Picture: the fruit | 760, 700 | 230 x 230 | 10 |  |

**`TTK Template - List`**, back to front:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `photo` | Picture | 0, 640 | 1000 x 860 | 0 | photo pages only |
| `grid-backing` | Rectangle | 0, 640 | 1000 x 860 | 0 | #FFFFFF; grid pages only |
| `photo-1` | Picture | 0, 640 | 494 x 424 | 0 | grid pages only |
| `photo-2` | Picture | 506, 640 | 494 x 424 | 0 | grid pages only |
| `photo-3` | Picture | 0, 1076 | 494 x 424 | 0 | grid pages only |
| `photo-4` | Picture | 506, 1076 | 494 x 424 | 0 | grid pages only |
| `seam-1` to `seam-10` | 10 circles | x 0 to 900 in steps of 100, y 590 | 100 x 100 each | 0 | field colour; behind `field`, so half of each circle shows on the photo |
| `field` | Rectangle | 0, 0 | 1000 x 640 | 0 | field colour |
| `confetti` | Picture: confetti | 0, 0 | 1000 x 640 | 0 |  |
| `sticker` | Picture: the sticker | 21, 25 | 350 x 350 | 0 | in `badge-group` |
| `number` | Text, heading face, 109 px | 31, 120 | 330 x 110 | 0 | "25+", #32373C; centred; in `badge-group` |
| `accent` | Text, Georgia italic, 42 px | 31, 226 | 330 x 56 | 0 | "easy ideas", #32373C; centred; in `badge-group` |
| `buddy` | Picture: the fruit | 236, 4 | 220 x 220 | 12 | in `badge-group` |
| `badge-group` | Group of the 4 pieces above | | | -8 | turned as one |
| `lead-keyline` | Rounded rectangle | 430, 140 | 520 x 172 | 1.5 | #FFFFFF; corners rounded 38 px |
| `lead-strip` | Rounded rectangle | 440, 150 | 500 x 152 | 1.5 | lead strip colour; corners rounded 28 px |
| `lead` | Text, heading face, 116 px | 440, 150 | 520 x 152 | 1.5 | "Healthy", #32373C; words start 46 px in |
| `noun-keyline` | Rounded rectangle | -50, 352 | 1023 x 220 | -2.5 | #FFFFFF; corners rounded 38 px |
| `noun-strip` | Rounded rectangle | -40, 362 | 1003 x 200 | -2.5 | noun strip colour; corners rounded 28 px |
| `noun` | Text, heading face, 122 px | -40, 362 | 1000 x 200 | -2.5 | "Toddler Snacks", the noun strip's word colour; words start 100 px in |

**`TTK Template - Frame`**, back to front:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `field` | Rectangle | 0, 0 | 1000 x 1500 | 0 | field colour |
| `confetti` | Picture: confetti | 0, 0 | 1000 x 1500 | 0 |  |
| `snapshot-backing` | Rectangle | 76, 350 | 848 x 1010 | 2.5 | #FFFFFF |
| `photo` | Picture | 96, 370 | 808 x 970 | 2.5 |  |
| `lead-keyline` | Rounded rectangle | -50, 111 | 856 x 172 | 1.5 | #FFFFFF; corners rounded 38 px |
| `lead-strip` | Rounded rectangle | -40, 121 | 836 x 152 | 1.5 | lead strip colour; corners rounded 28 px |
| `lead` | Text, heading face, 116 px | -40, 123 | 1000 x 152 | 1.5 | "Easy Toddler", #32373C; words start 100 px in |
| `noun-keyline` | Rounded rectangle | -50, 274 | 1019 x 220 | -2.5 | #FFFFFF; corners rounded 38 px |
| `noun-strip` | Rounded rectangle | -40, 284 | 999 x 200 | -2.5 | noun strip colour; corners rounded 28 px |
| `noun` | Text, heading face, 117 px | -40, 284 | 1000 x 200 | -2.5 | "Breakfast Bars", the noun strip's word colour; words start 100 px in |
| `buddy` | Picture: the fruit | 4, 1130 | 240 x 240 | -10 |  |

On every template, in front of everything else:

| Piece | Object | Position x, y | Size | Turn | Fill and notes |
|---|---|---|---|---|---|
| `pill` | Rounded rectangle | 36, 1364 | 668 x 80 | 0 | #FFFFFF; corners rounded 40 px |
| `fruit-row` | Picture: the fruit row | 62, 1384 | 200 x 41 | 0 |  |
| `address` | Text, heading face, 36 px | 280, 1376 | 400 x 56 | 0 | "thetoddlerkitchen.com", #32373C |

In the files, every shape has a solid fill and no outline, shadow or
effect, and nothing is drawn by hand: only rectangles, rounded rectangles,
circles, pictures and text boxes. The sticker (`sticker-teal.png`,
`sticker-pink.png`, `sticker-mango.png`, `sticker-red.png`), the fruit
(`buddy-strawberry.png`, `buddy-peach.png`, `buddy-mango.png`,
`buddy-avocado.png`), the confetti (`confetti-multi.png`), the fruit row
(`fruit-row.png`) and the photo placeholder (`photo-placeholder.png`) are
pictures, kept beside the files. Text boxes do not resize and do not shrink
their words, and the words in a strip are middle-aligned in a box as tall
as the strip. The heading face in the files is Lilita One, which has one
weight: rounded, heavy and friendly, approved by the owner on 2026-12-13
for the pins only, so they read as food for toddlers. The accent is Georgia italic.

What may need a touch by hand after import. None of this has been run
against Canva:

- **Heading face.** If Canva puts another face in place of Lilita One,
  pick Lilita One, or the brand kit's heading face, once on each page. For
  a face wider than Lilita One, lower the 1590 in "Line size" until a
  15-character noun stays inside its strip.
- **Georgia.** If Canva puts another serif in its place, choose Georgia,
  uploading it to the brand kit if it is not listed.
- **Type sizes.** The files give sizes in points, three to every four px
  (116 px is 87 pt). If an imported size does not match the px in the
  tables, set it once.
- **Where the words sit in their strips.** An import can move a line a few
  px up or down. Nudge so each line sits in the middle of its strip.
- **Strips that start left of the canvas.** If the import pulls a strip
  back to the edge, a sliver of photo shows at its left end: move it 40 px
  left.
- **Layer order.** Each keyline sits behind its strip, each strip behind
  its words, the scallops behind the colour field, and the pill in front
  of everything.
- **Turns.** In a stack, the noun line -2.5, the line above it 1.5 and
  the line above that -2.5, each strip, keyline and words alike; the tape
  and its words -2; the snapshot and its backing 2.5; the sticker group 8
  on Top band and -8 on List; a fruit outside a group 10 either way.
- **The sticker group.** If the sticker, its two words and the fruit
  arrive ungrouped, group them again so they move as one.
- **Rounded corners.** Strips are rounded 28 px and keylines 38 px. If
  they arrive square, set the rounding once on each page.
- **Photo slots.** Each placeholder picture should fill its slot exactly,
  so a photo swapped in is cropped to fill.

A template is filled by copying it and editing the copy; the template
itself is never edited. That was read from Canva's tool list on 2026-12-13
and has not been run live. Until the templates are in Canva, pins are
generated from the brief (route B).

### Brand palette fallback

When the Canva brand kit cannot be found or read (several match, none match,
or `list-brand-kits` is missing or refused because the brand kit needs Canva
Pro or above), use these values and say so in the handback: teal #72A6AF,
pink #E4ACAD, text #32373C, headings #555555, white #FFFFFF, teal light
#D5E4E7, pink light #FAEEEF. Fonts: a heavy sans for the overlay; Georgia
italic only as a small accent. The pin templates also use mango #E8C47A
and, with no words on it, strawberry #E26B6B, both taken from the site's
own fruit drawings. No other colour and no other font family.

### Links and tracking

Each pin's destination is the post URL plus
`utm_source=pinterest&utm_medium=social&utm_campaign=<post-slug>&utm_content=<angle-slug>-<yyyymmdd>`.
No personal data in any tag. Suggest posting the three pins days apart.
The one standard for every link the suite writes, and what Pinterest's own
automatic tags do, is in `../../../kitchen-analytics/references/tracking.md`.
