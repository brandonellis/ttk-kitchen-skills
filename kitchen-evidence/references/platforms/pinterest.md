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
| Overlay | 3 to 7 words in two parts: a lead of supporting words and the dish noun, plus the number and accent on List. Noun: one line, at most 14 characters, 96 px or more on the canvas, about 23 px when shown 236 px wide, the phone grid width. Lead: at most 20 characters a line; two lines on Top band, one elsewhere; at most 16 on Label, 14 on Frame and on a teal band, 8 on List. The one extra fact is not counted in the 3 to 7: the accent on Label, at most 16 characters; the badge on Top band, a number of at most 3 characters and one word of at most 11. List number: at most 4 characters; its accent, at most 12. | Word count: house rule from the emailed `kitchen-pins` skill and design review DD5. Lead, noun, accent, badge and number limits: the layout review of 2026-12-13, second pass, from mock pins rendered at 1000 x 1500 and at 236 px; they leave room for a heading face up to a third wider than the system sans in the mocks. Not a Pinterest limit. | 2026-12-13 |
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
trusted with the scalloped seam, the badge, a tilt or the fruit row, so the
brief asks for the plain build of the layout: straight band edges, nothing
rotated, nothing on the photo. Those pieces belong to the templates. The
generator has no other context, so the brief carries every rule. Send the
block below with its blanks filled, followed by the block for that pin's
layout from "The five layouts". Sizes go in px and colours as hex codes.
The lines are in order of importance: when a generator cannot do
everything, the first lines are the ones that must hold.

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
  supporting words before it ("Sheet Pan Black Bean"). Limits are in
  Specs, "Overlay". When a keyword will not fit, move a word to the pin
  title, which still carries the whole keyword. The noun never wraps and
  never goes below 96 px.
- **Noun size.** A Canva text box does not shrink to fit, so the size is
  set from the noun's length: 1350 divided by its characters, in px,
  rounded down, no more than the layout's largest size and no less than
  96. That holds for a heading face up to a third wider than a plain
  system sans.
- **The one extra fact** (optional), from the post only: a number and one
  word for Top band's badge ("28 minutes", "6 ingredients"), or a short
  phrase for Label's chip ("no added sugar", "for the lunchbox"). It is
  set in Georgia italic, and it is that pin's only Georgia. List's accent
  is its Georgia. Pair and Frame have none.
- **Photo.** The post's own photo, with no words on it already (a labelled
  ingredient shot or an older pin graphic is not usable) and no other
  brand's packaging in the crop. Crop medium or tight, so one dish fills
  the frame. The seam covers the first 50 px of the photo along the band,
  and Top band's badge covers the photo's top-right corner, 280 px across:
  crop so that both fall on background or plate rim, never on food. No
  such corner: leave the badge off.
- **Busy photo** (many items or many colours): the white band, whose seam
  and chip are pink, and a tighter crop.
- **Decor.** The seam, the badge, the tilted pieces and the fruit row stay
  out of a generated pin: a generator draws its own. They belong to the
  templates below.

### The five layouts

One family with one signature: the scalloped seam. Wherever the colour band
meets the photo, a row of half-circles in the band colour runs along the
edge. It is the fluted rim of the muffin liners in so many of the site's
photos, it is the one edge in a feed of recipe pins that is not straight,
and in Canva it is ten plain circles tucked half behind the band. The dish
noun is the largest type on the pin, the supporting words are smaller, and
each layout adds one piece of its own. A pale teal footer carries the
address. Positions are px on the 1000 x 1500 canvas, from its top-left
corner.

| Layout | Job | Use it for | Its own piece | Takes | Photo share |
|---|---|---|---|---|---|
| **Top band** | Names the dish. | The strongest-demand angle of a recipe post. | The liner badge: a number and one Georgia italic word in a scalloped circle, tilted, on the photo's top-right corner. | pink with a teal badge, white with a teal badge, charcoal with a pink badge | 60.5 percent; 64 without the badge |
| **Label** | Says one attribute or use under the dish name. | An attribute or use angle (no added sugar, freezer-friendly, for the lunchbox). | The chip: the attribute in Georgia italic on a rounded bar, tilted like a strip of tape. | white with a pink chip, pink with a white chip | 62.7 percent |
| **Pair** | Two different photos: the finished dish large, a step or a second setting small. | A how-to or use-case angle, when the post has a second, different photo. | The snapshot: the second photo on a white backing, tilted, on the colour block. | teal, pink, charcoal | 61.6 percent |
| **List** | Leads with the count. | The strongest-demand angle of a roundup whose title carries a number. | The number, 180 px, with its unit in Georgia italic beside it. | pink, white, charcoal | 62 percent; 60.5 as a grid |
| **Frame** | The band colour wraps the photo, so a repeated photo reads as a different pin. | The third pin when the post has one usable photo, or a photo with cluttered edges. | The card: colour on three sides of the photo, the seam along its top. | teal, pink, charcoal | 60.2 percent |

A recipe post takes Top band, Label, and Pair or Frame. A roundup takes
List, Label, and Pair or Top band. With one usable photo: Top band, Label
and Frame, each cropped differently (medium, tight, wide). The three pins
never share a layout, and Pair never shows two crops of one photo.

Pop is not clutter. A pin holds at most three sets of words - the overlay,
the one extra fact and the address - and at most one badge or chip.
Georgia italic appears once on a pin at most. Nothing covers the food.

The layout block that follows the brief on route B, one per pin. Each is
the plain build: the template adds the seam and the layout's own piece.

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
minutes" or "freezer-friendly" (the badge and the chip); that most top
pins showed one hero dish in a medium or tight crop (so Split's equal
halves are gone); and that about 45 percent of top traffic-driving pins
used more than one image to show steps or angles (so Pair stays, with two
real photos). Tailwind's 2025 benchmark, part 2
(tailwindapp.com/pinterest-marketing/research/2025-benchmark-study-part-2,
2024-12-09), flagged over-customized designs among viral pins, which is
why a pin keeps to one signature and one piece of its own.

### Approved overlay colour pairs (design review DD7)

| Fill | Words | Contrast | Use |
|---|---|---|---|
| pink #E4ACAD | #32373C | 6.18:1 | the default band, at any type size; the chip on a white band; the seam under a white band; the badge ring on a charcoal band, with no words on the ring |
| white #FFFFFF | #32373C | 12.02:1 | the band beside a busy photo, on Top band, Label and List, always with a pink seam; the chip on a pink band; the centre of every badge; never the band on Pair or Frame, where the backing or the frame has to show |
| teal #72A6AF | #32373C | 4.46:1 | a band on Pair and Frame only, where every word is heavy and 96 px or more (3:1 is the bar for large bold type); elsewhere the badge ring, with no words on it; never under Georgia italic or the address |
| charcoal #32373C | white #FFFFFF | 12.02:1 | the only fill that takes white text; a band on one pin of a set at most, never on Label |
| teal light #D5E4E7 | #32373C | 9.20:1 | the footer strip on every pin |

Never: white text on teal (2.70:1) or on pink (1.94:1); teal or pink text on
white. Across the three pins of a set, use three different band colours
where the photos allow, and never one colour three times. Ratios computed
with the WCAG formula, 2026-11-29; teal light added 2026-12-13.

### As Canva templates

This is the default route for building a pin (`kitchen-pins`, step 8, route
A): a copied template keeps the fonts, the layout and the photo it is given,
which a generator is not promised to do. The templates ship with the skill
as PowerPoint files in `kitchen-pins/templates/`, one per layout, and the
skill's `templates` mode imports each into Ali's Canva as an editable
design, so nobody builds them by hand. Each file is 1000 x 1500 px, with one
slide per page listed below, and every piece is a separate, named, native
object at the place the piece tables give. The files are written by
`kitchen-pins/scripts/build_templates.py` from one table of the same
numbers, and `test_build_templates.py` fails when that table and the piece
tables here disagree, so change both together. Name each imported design
exactly as below. Each text field holds its own name as its placeholder
words (`lead`, `noun`, `accent`, `number`, `badge-number`, `badge-word`),
so the skill can find it and replace it; each photo slot holds a pale
placeholder picture. Fields:

| Template | File | Fields to fill | Pages, in order |
|---|---|---|---|
| `TTK Template - Top band` | `ttk-template-top-band.pptx` | `photo`, `lead`, `noun`, `badge-number`, `badge-word` | 3: pink, white, charcoal. |
| `TTK Template - Label` | `ttk-template-label.pptx` | `photo`, `lead`, `noun`, `accent` | 2: white, pink. |
| `TTK Template - Pair` | `ttk-template-pair.pptx` | `photo-1`, `photo-2`, `lead`, `noun` | 3: teal, pink, charcoal. `photo-1` is the finished dish. |
| `TTK Template - List` | `ttk-template-list.pptx` | `number`, `accent`, `lead`, `noun`, `photo` | 6: pink, white, charcoal, each first with one photo and then as the grid with `photo-1` to `photo-4`. |
| `TTK Template - Frame` | `ttk-template-frame.pptx` | `photo`, `lead`, `noun` | 3: teal, pink, charcoal. |

The piece tables are the reference for what each file contains, back to
front. Position is the piece's top-left corner in px before any rotation;
rotation is in degrees about the piece's own centre, and a minus sign turns
it anticlockwise. Every object in a file carries its piece name.

**`TTK Template - Top band`**, back to front:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `photo` | Picture | 0, 380 | 1000 x 1000 | Back layer |
| `seam-1` to `seam-10` | Ten circles | x 0 to 900 in steps of 100, y 330 | 100 x 100 each | Band colour; pink on the white page. Behind `band`, so the lower half of each circle shows on the photo. Fallback: delete them for a straight edge |
| `band` | Rectangle | 0, 0 | 1000 x 380 | Band colour |
| `lead` | Text box, heading face, 76 px | 60, 60 | 880 x 79 | One or two lines. 64 px when a line runs past 17 characters |
| `noun` | Text box, heading face | 60, 143 | 880 x 170 | One line, 170 px in the file. On filling: 1350 divided by its characters, in px; at most 170, at least 96. Under a two-line lead it moves to y 222 and is at most 150 px |
| `fruit-row-large` | Picture: the fruit row | 660, 76 | 280 x 58 | Optional. Delete it unless every lead line ends left of x 620 |
| `badge` | Circle | 660, 380 | 280 x 280 | Teal; pink on the charcoal page. Optional swap in Canva: a scalloped circle from Elements, same size and colour |
| `badge-centre` | Circle | 694, 414 | 212 x 212 | #FFFFFF |
| `badge-number` | Text box, heading face, 110 px, centred | 694, 450 | 212 x 99 | #32373C. 84 px for three characters |
| `badge-word` | Text box, Georgia italic, 38 px, centred | 694, 549 | 212 x 40 | #32373C. 34 px past 8 characters. The four badge pieces are one group, `badge-group`, rotated -8. Delete the group when the pin has no fact for it |

**`TTK Template - Label`**, back to front:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `photo` | Picture | 0, 0 | 1000 x 980 | Back layer |
| `seam-1` to `seam-10` | Ten circles | x 0 to 900 in steps of 100, y 930 | 100 x 100 each | Band colour; pink on the white page. Behind `band`, so the upper half of each circle shows on the photo |
| `band` | Rectangle | 0, 980 | 1000 x 400 | Band colour |
| `lead` | Text box, heading face, 84 px | 60, 1010 | 880 x 87 | One line |
| `noun` | Text box, heading face | 60, 1101 | 880 x 124 | One line, 124 px in the file. On filling: 1350 divided by its characters; at most 124, at least 96 |
| `chip` | Rounded rectangle, corner rounding 16 | 60, 1245 | 648 x 96 | Pink on the white page, white on the pink page. Rotated -2. 648 px holds 16 characters; for a shorter accent make it 56 px plus 37 for each character |
| `accent` | Text box, Georgia italic, 80 px, middle-aligned, 28 px left inset | 60, 1245 | 648 x 96 | #32373C. The same box as the chip, rotated -2 with it. Fallback: no rotation on either |

**`TTK Template - Pair`**, back to front:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `photo-1` | Picture | 0, 0 | 1000 x 700 | Back layer. The finished dish |
| `seam-1` to `seam-10` | Ten circles | x 0 to 900 in steps of 100, y 650 | 100 x 100 each | Band colour. Behind `band`, so the upper half of each circle shows on the photo |
| `band` | Rectangle | 0, 700 | 1000 x 680 | Band colour |
| `lead` | Text box, heading face, 76 px | 60, 730 | 880 x 79 | One line. On the teal page it is 96 px, in a box 100 px tall |
| `noun` | Text box, heading face | 60, 813 | 880 x 150 | One line, 150 px in the file; on the teal page it sits at y 834. On filling: 1350 divided by its characters; at most 150, at least 96 |
| `card-backing` | Rectangle | 86, 1021 | 828 x 358 | #FFFFFF. Rotated 3. In front of the footer strip |
| `photo-2` | Picture | 100, 1035 | 800 x 330 | Rotated 3 about the same centre as the backing. Not grouped, so the picture stays easy to swap. Fallback: no rotation on either |

**`TTK Template - List`**, back to front:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `photo` | Picture | 0, 410 | 1000 x 970 | Back layer, on the one-photo pages |
| `grid-backing` | Rectangle | 0, 410 | 1000 x 970 | #FFFFFF, on the grid pages. It shows between the photos as 12 px keylines |
| `photo-1` | Picture | 0, 410 | 494 x 479 | Grid pages, top left |
| `photo-2` | Picture | 506, 410 | 494 x 479 | Grid pages, top right |
| `photo-3` | Picture | 0, 901 | 494 x 479 | Grid pages, lower left |
| `photo-4` | Picture | 506, 901 | 494 x 479 | Grid pages, lower right |
| `seam-1` to `seam-10` | Ten circles | x 0 to 900 in steps of 100, y 360 | 100 x 100 each | Band colour; pink on the white pages. Behind `band` |
| `band` | Rectangle | 0, 0 | 1000 x 410 | Band colour |
| `number` | Text box, heading face, 180 px | 60, 60 | 352 x 180 | At most 4 characters; 136 px for four |
| `accent` | Text box, Georgia italic, 60 px | 440, 78 | 500 x 60 | At most 12 characters |
| `lead` | Text box, heading face, 84 px | 440, 146 | 500 x 87 | At most 8 characters |
| `noun` | Text box, heading face | 60, 248 | 880 x 124 | One line, 124 px in the file. On filling: 1350 divided by its characters; at most 124, at least 96 |

**`TTK Template - Frame`**, back to front:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `band` | Rectangle | 0, 0 | 1000 x 1380 | Band colour. Back layer |
| `photo` | Picture | 60, 310 | 880 x 1070 | In front of `band` |
| `seam-1` to `seam-8` | Eight circles | x 60 to 830 in steps of 110, y 255 | 110 x 110 each | Band colour, in front of `photo`, so the lower half of each circle shows on the photo |
| `lead` | Text box, heading face, 112 px | 60, 60 | 880 x 116 | One line. On filling: 1350 divided by its characters; at most 112, at least 96 |
| `noun` | Text box, heading face | 60, 180 | 880 x 124 | One line, 124 px in the file. On filling: 1350 divided by its characters; at most 124, at least 96 |

On every template, in front of the photo:

| Piece | Object | Position x, y | Size | Fill and notes |
|---|---|---|---|---|
| `footer` | Rectangle | 0, 1380 | 1000 x 120 | #D5E4E7 |
| `address` | Text box, heading face, 36 px | 60, 1404 | 500 x 36 | #32373C. Reads thetoddlerkitchen.com. The box is 500 px wide so a wider face still fits on one line |
| `fruit-row` | Picture: the fruit row | 572, 1390 | 244 x 50 | The site's own four fruit drawings as one picture with a clear ground (`templates/fruit-row.png`). Fallback: leave it out |

In the files, every shape has a solid fill and no outline, shadow or
effect, and nothing is drawn by hand: only rectangles, circles, one rounded
rectangle, pictures and text boxes. Each page is built in its band colour,
with the seam, the chip and the badge ring already in theirs, so filling a
copy changes words and photos and nothing else. Words on the band take the
band's text colour: #32373C, or #FFFFFF on the charcoal pages. Text boxes
have no inset, do not resize and do not shrink their words, so the limits
in Specs still hold and the noun's size is set from its length. The
placeholder words `number` and `badge-number` are longer than the words
that replace them, so in the template they run past their boxes; they fit
once filled. The heading face in the files is Archivo Black, a single
heavy weight that Canva's own font-pairing guide uses
(canva.com/learn/font-pairs-for-you-to-try, read as a search excerpt on
2026-12-13). The accent is Georgia italic.

What may need a touch by hand after import. None of this has been run
against Canva:

- **Heading face.** Swap Archivo Black for the brand kit's heading face on
  each template. This is the one change that is certain. Then set a
  14-character noun at 96 px: if it runs past 880 px, lower the 1350; if it
  leaves room, raise it.
- **Georgia.** If Canva puts another serif in its place, choose Georgia,
  uploading it to the brand kit if it is not listed.
- **Type sizes.** The files give sizes in points, three to every four px
  (76 px is 57 pt). If an imported size does not match the px in the
  tables, set it once.
- **Where the words sit in their boxes.** An import can move a line a few
  px up or down and change the spacing of a two-line `lead`. Nudge so the
  lead starts 60 px from the top and nothing touches the seam.
- **Layer order.** The seam's circles sit behind `band` (in front of
  `photo` on Frame), and the snapshot sits in front of the footer.
- **Rotation.** The badge group -8, the chip and its accent -2, the
  snapshot's backing and picture 3.
- **Photo slots.** Each placeholder picture should fill its slot exactly,
  so a photo swapped in is cropped to fill.
- **The badge.** A plain circle in the file. Swap it for a scalloped circle
  from Elements, same size and colour, if Ali's plan has one.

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
italic only as a small accent. No other colour and no other font family.

### Links and tracking

Each pin's destination is the post URL plus
`utm_source=pinterest&utm_medium=social&utm_campaign=<post-slug>&utm_content=<angle-slug>-<yyyymmdd>`.
No personal data in any tag. Suggest posting the three pins days apart.
The one standard for every link the suite writes, and what Pinterest's own
automatic tags do, is in `../../../kitchen-analytics/references/tracking.md`.
