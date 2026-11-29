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

Exports and connector pulls carry titles and descriptions, not the overlay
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
| Pin size | 1000 x 1500 px, 2:3 vertical. Taller pins can be cut off in feeds. | Pinterest Help, "Promote app install Pins" (help.pinterest.com/en/articles/promote-app-install-pins) and Pinterest Business, "Make ads that perform" (business.pinterest.com/creative-best-practices). Read as search-result excerpts; the pages were not opened. | 2026-11-29 |
| Title | 100 characters at most. Aim for 40 to 70. | Limit: secondary sources citing Pinterest's API reference for `POST /v5/pins`; the official page was not reached. Aim: the emailed `kitchen-pins` skill (house guidance). | 2026-11-29 |
| Description | 800 characters at most (API limit). Aim for 300 to 500 (Pinterest's display recommendation). | Secondary sources citing Pinterest's API reference for `POST /v5/pins`; the official page was not reached. The 500 figure in older notes is the display recommendation, not the limit. | 2026-11-29 |
| Alt text | 500 characters at most. Aim for 150 to 300. | Limit: as for the title. Aim: the emailed `kitchen-pins` skill. | 2026-11-29 |
| Link | 2,048 characters at most. | As for the title. | 2026-11-29 |
| Overlay | 3 to 7 words. Readable at 236 px wide, the phone grid width. | House rule from the emailed `kitchen-pins` skill and design review DD5. Not a Pinterest limit. | 2026-11-29 |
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
| 3 | An export (CSV) or screenshots of Pinterest Analytics that the user supplies. | Measured |
| 4 | Pinterest search results, autocomplete, guided-search chips and Pinterest Trends (trends.pinterest.com), read in public. No clicks or saves; rank on search position. | Public |

Rungs 1 to 3 are own numbers. Rung 4 is niche signal: what wins this search
today, for anyone.

## Tool ladder

For reading Pinterest in public (rung 4), in order:

1. **Claude Code:** the gstack `/browse` skill (never the Chrome MCP tools),
   then web search (`site:pinterest.com <term>` and Pinterest phrasing).
2. **Cowork or claude.ai:** the host's own browser tool (load its skill first,
   for example `built-in-browser`), then web search.
3. **Either host:** links or screenshots the user supplies.

Pinterest search often sits behind a login wall. Fall one rung, say which
rung was reached, and never retry aggressively. Read only: never save,
follow, comment or pin.

## Producer notes

### Copy

- Title: the keyword phrase first, then a benefit or audience, Title Case.
- Description: the keyword in the first sentence as natural language, two or
  three related phrases from the cluster, one or two true details from the
  post, a soft call to action ("Get the recipe on The Toddler Kitchen"), no
  hashtags. At most one exclamation mark.
- Alt text: describe the image for someone who cannot see it, quote the
  overlay, use the keyword once, and never start with "Image of".
- Voice: `../../../kitchen-hooks/references/ttk-voice.md`. Rules:
  `../../../kitchen-hooks/references/hook-writing-floor.md`.

### Design brief for each pin (sent to Canva in plain words)

The generator has no other context, so the brief carries every rule:

- **Size:** 1000 x 1500 px, vertical 2:3.
- **Photo:** the real recipe photo from the post fills at least 60 percent
  of the canvas. The food is the star: bright, appetizing, not covered by
  text.
- **Overlay:** 3 to 7 words on the pin's keyword, bold, in a heavy sans or
  slab face, never script. At least 90 px tall type on the canvas (about
  21 px when shown 236 px wide).
- **Secondary line (optional):** 2 to 5 words such as "Freezer-friendly -
  30 minutes", sans, at least 48 px.
- **Branding:** "thetoddlerkitchen.com" at least 32 px, bottom left, plus the
  logo when the brand kit has one.
- **Margins:** 60 px on every side. The bottom-right 180 x 180 px stays clear.
- **Colours:** from the TTK palette only, with an approved overlay pair below.
- **Layout:** the one assigned to that pin, below. The three pins never share
  a layout.

### The three layouts (design review DD5)

| Layout | Shape | Use it for |
|---|---|---|
| **Top band** | A solid band across the top quarter holds the overlay, two lines at most. The photo fills the rest. | The angle with the strongest demand. |
| **Lower box** | One full-height photo. A solid box sits in the lower third, never over the main subject. | An attribute angle (no added sugar, iron-rich). |
| **Split** | Two photos stacked, with the band between them. With one usable photo, two crops of it. | A use-case or how-to angle. |

### Approved overlay colour pairs (design review DD7)

| Band | Text | Contrast | Use |
|---|---|---|---|
| pink #E4ACAD | #32373C | 6.18:1 | the default band |
| white #FFFFFF | #32373C | 12.02:1 | over a busy photo |
| teal #72A6AF | #32373C | 4.46:1 | large bold overlay words only |
| charcoal #32373C | white #FFFFFF | 12.02:1 | the only band that takes white text |

Never: white text on teal (2.70:1) or on pink (1.94:1); teal or pink text on
white. Ratios computed with the WCAG formula, 2026-11-29.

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
