# Kit layout and brand colours

The look of the weekly email, part by part, and the Kit block that carries
each part. The same design is fixed in `email-preview.html`, which is what
Ali reviews; the Kit draft is built to match it.

Brand palette and templates measured 2026-10-22 from Ali's Kit account
(`list_colors`, `list_email_templates`, her sent broadcasts). Layout
designed 2026-12-13, phone first: most readers open this on a phone.

## Brand palette and where each colour goes

The site palette (teal, pink, dark text) and the Kit brand palette
(`#72A6AF`, `#8DBEC7`, `#E4ACAD`, `#EFC795`, `#666666`) are one family.
Never introduce a colour that isn't on this list.

| Role | Colour | Notes |
|---|---|---|
| Email background (document) | `#F5F4F5` | From her template. Keep it. |
| Card background | `#FFFFFF` | The main content section. |
| Body text | `#32373C` | Site body colour. |
| Headings | `#555555` | Site heading colour. |
| Links | `#32373C`, underlined | Teal is too faint to read as text on white (2.70:1). |
| Recipe button | `#8DBEC7` background, `#32373C` bold text | 5.91:1. Never white text on teal: white on this teal is about 2:1. |
| 3x5 buttons (P.S. and sale) | `#E4ACAD` background, `#32373C` bold text | 6.18:1. Never white on pink. |
| Seasonal favourites band | `#E3EDEF` | Brand teal at 20% on white. |
| Tip box | `#FFFFFF` with a 2px `#72A6AF` border | |
| P.S. box | `#F9EEEF` | Brand pink at 20% on white. |
| Sale box | `#F9EEEF` with a 2px `#EFC795` border | Pink tint, so it does not run into the teal band below it. Gold is a border only, never text. |
| Divider | `#72A6AF`, 2px | Already in her footer area. |
| Fonts | `-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif` | Her template's font. Don't add fonts. |

Every text pair above is 5.9:1 or better. Teal and pink are fills and
borders, never text.

## Type and buttons

| Style | Kit block | Values |
|---|---|---|
| Body | paragraph | 16px, line height 1.6, regular, `#32373C` |
| Featured recipe title | heading level 1 | 28px, line height 1.2, bold, `#555555` |
| Sale, favourites and tip headings | heading level 2 | 22px, line height 1.25, bold, `#555555` |
| Group headings | heading level 3 | 18px, line height 1.3, bold, `#555555` |
| Small labels | paragraph, bold | 14px, line height 1.4, `#32373C` |
| Buttons | button | 16px bold, padding 13px 24px (46px tall), radius 8px, auto width, left-aligned |

Everything is left-aligned except the social row and the footer. Corner
radius is 8px on the featured image (top corners on the ribbon, bottom
corners on the image) and the four boxes, and 6px on tiles;
the design holds with square corners where a block has no radius setting.
Set sizes and colours through the card's theme where the schema allows it,
and never set a colour inline on a text run that the theme already
colours: theme values keep the email editable in Kit.

## The frame: start from her latest sent broadcast

- **Template:** "Monthly Newsletter" (`email_template_id` 3823624, a
  Starting point template). Every sent broadcast since spring uses it.
- `list_broadcasts` with `status: completed`, then `get_broadcast` with
  `include: ["content_tree"]` on the newest one. Keep these parts as they
  are and pass its `theme` through unchanged, apart from the card theme's
  `paragraph.color` (`#32373C`), heading colours (`#555555`) and
  `link.color` (`#32373C`):
  1. The header section with the banner image (`qWPd2YdFp1S3rTZoWXUij2`).
  2. The white card section and its `theme`.
  3. The about-me row (avatar plus "Hi, I'm Ali!..." bio), the teal divider
     and the social icons at the end of the card.
  4. The footer section with `{{ address }}`, Unsubscribe and Preferences.
     A broadcast without the unsubscribe link can't be sent, so never drop
     it.
- **Block shapes that this file cannot show** (a row inside a row, a row's
  border and radius, how two image columns behave on a phone) come from
  the draft Ali built by hand in this format, "Cheesy popovers + my
  favourite holiday recipes" (broadcast 27461951), or from the newest
  completed broadcast in this format once one has been sent. Read it once
  with `content_tree` and copy the settings of its blocks. Its content,
  order, colours and sizes are replaced by this file's.
- Call `get_broadcast_schema` with `email_template_id: 3823624` before
  building, and validate the tree against it. Images need a string `alt`
  (her older emails have `alt: null`, which the schema rejects).

## The middle of the card, top to bottom

Replace only the middle of the card (from the greeting down to the P.S.)
with this week's blocks.

| # | Part | Kit block | Values |
|---|---|---|---|
| 1 | Greeting | paragraph | "Hi {{ subscriber.first_name }}!", 16px below |
| 1 | Intro draft label | paragraph, bold | "INTRO DRAFT - Ali to rewrite", 14px, 8px below |
| 1 | Intro | 1-2 paragraphs | 12px between |
| 2 | Featured ribbon | row, one column, holding one bold paragraph | 32px above. Background `#8DBEC7`, padding 10px 16px, text `#32373C`, 16px bold, typed in capitals: "NEW THIS WEEK" or "THIS WEEK'S PICK". It sits flush on top of the featured image with no gap, so the two read as one piece. The same ribbon whichever words it carries. |
| 2 | Featured image | image, `href` = the post | Directly under the ribbon. Cropped 4:3, full content width (560px on a computer), `alt` descriptive and food-positive |
| 2 | Featured title | heading 1 | 18px above. Not a link: the image and the button carry it. |
| 2 | Blurb | paragraph | 10px above |
| 2 | List lead-in | paragraph, bold | 16px above |
| 2 | Mini-list | bulleted list, 3 items | 6px above |
| 2 | Featured button | button, `#8DBEC7` / `#32373C` bold | 20px above, label = the recipe name |
| 3 | Sale box (sale weeks) | row, one column | 32px above, `#F9EEEF`, border 2px `#EFC795`, padding 22px 20px 24px: heading 2, paragraphs, button `#E4ACAD` / `#32373C` 20px above |
| 4 | Favourites band | row, one column | 36px above, `#E3EDEF`, padding 24px 20px 26px |
| 4 | Band heading, intro | heading 2, paragraph | intro 6px above |
| 4 | Group heading | heading 3 | 28px above |
| 4 | Photo tiles | row, two equal columns, 12px between | 12px below the group heading. Each an image cropped square, filling its column, `href` = its recipe. |
| 4 | Links | one paragraph per link | 14px below the tiles, 12px apart: the title bold and linked, a line break, then the note in regular weight |
| 5 | Tip box | row, one column | 36px above, `#FFFFFF`, border 2px `#72A6AF`, padding 22px 20px 24px |
| 5 | Tip label (waiting tips only) | paragraph, bold | "TIP DRAFT - Ali to approve", 14px, 8px below |
| 5 | Tip heading, opening line | heading 2, paragraph | opening 8px above |
| 5 | Tip bullets | bulleted list, each with a bold lead-in | 10px above |
| 5 | Bonus, "Try it with" | paragraphs | 12px above each; "Bonus:" bold; the recipe names bold and linked |
| 6 | Sign-off | two paragraphs | 32px above: "Have a great week!" (or the line from her latest email), then "Ali" |
| 7 | P.S. box | row, one column | 28px above, `#F9EEEF`, padding 22px 20px 24px: a paragraph with "P.S." bold, then the button "See the 3x5 Dinner Prep Method" (`#E4ACAD` / `#32373C`) 20px above |
| 8 | Affiliate disclaimer | paragraph | Only if the email has an affiliate link, copied word for word from her latest email |

Two buttons in a normal week (featured recipe, P.S.) and three in a sale
week. Nothing else is a button.

## Images

- Use each post's featured image (its `og:image`). The site's image
  service crops on request: replace the address's `fit=` value with
  `resize=1120,840` for the featured image and `resize=480,480` for a tile.
  Open the new address once to confirm it returns an image.
- No featured image: leave that image out. A group with fewer than two
  usable images shows one tile, or none.
- Every image has an `alt` that says what is on the plate, in a
  food-positive way, and a link to its post.

## Fallbacks, when Kit does not accept a block as written

Use the fallback, and name it in the handback.

| If Kit will not | Do this |
|---|---|
| Put a row inside the band row | Build the band as consecutive rows with the same background and no gap between them. |
| Keep two tiles side by side on a phone | Set each tile's width to 200px and let them stack. |
| Carry a line break inside a paragraph | Put the note on the title's line, after " - ". |
| Set a 14px paragraph | Use the body size, still bold. |
| Place the ribbon flush on the featured image | Keep the ribbon as its own row and leave 8px below it. |
| Carry a border on a row | Keep the row's background and padding; put a 2px `#72A6AF` divider above and below the tip. |
| Set a corner radius | Leave the corners square. |
| Offer heading level 1 | Use the largest heading level the schema has for the featured title, and the next two below it. |

## If the latest broadcast can't be read

Use `get_email_template` (id 3823624, `include: ["content_tree"]`) and
apply the palette above to its theme. Say in the handback that the email was
built from the template, not her last email, so the header banner and bio
may need adding by hand.

## Preview

`email-preview.html` is the same design as a page, with the review notes
above the email (subject options, preview text, the tip check, what to
confirm). `SKILL.md`, Phase 4, says how to fill and publish it. Its data
shape is in the comment at the top of that file; these optional keys change
how it draws:

- `favourites.note_style: "inline"` shows the note after " - " (the
  line-break fallback above).
- `stack_tiles: true` shows the 200px stacked tiles (the tile fallback).
- An image `src` must be `https://...`. Where the page cannot load it, a
  labelled box with the `alt` text stands in, so the layout still reads.
