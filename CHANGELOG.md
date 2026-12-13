# Changelog

All notable changes to the TTK Kitchen Skills suite.

## [Unreleased]

## [0.5.0] - not yet tagged

A new weekly email, a tip Ali can verify and approve, and the fixes from an
audit of all seven skills.

### Added
- **`kitchen-email`, new format** - one featured recipe (the newest post,
  found from the site's feed), a seasonal roundup of up to nine more in two
  or three groups with two photos each, one dietitian tip, and the P.S.
  Two buttons in the whole email; everything else is a text link. Word
  budget per part, 300 to 400 words in all.
- **The dietitian tip** is written through a responsive feeding lens
  (`references/tip-lens.md`: the lens, a "never" list, what each topic can
  say and which source it rests on, where authorities disagree). Every
  statement gets a row in a check: source, link, quoted passage, dates. A
  curated tip waits for Ali's approval, once per write-up: `tip approve`,
  `tip decline`, `tips`, and `tip "<topic>"` to choose the topic.
- **`email-preview.html`** - the email's design as a page, with review
  notes above it: subject options with their lengths, preview text, the
  tip check and what to confirm.
- **`kitchen/scripts/fill_page.py`** with tests - fills a page template's
  data slot, escaping as it goes. Used for the home page and the email
  preview.
- **Tip and email records** in `kitchen-email/data/`, and post drafts with
  recipe card data in `kitchen-post/data/`, each with a sub-folder in the
  evidence home (six in all).
- **Four header lines in every record** (`Recipe`, `Creation kit`, `Post
  slug`, `Post URL`) so the home page joins a recipe's shoot, post and pins
  reliably.
- **`/kitchen setup`** gains a ninth check, WordPress.
- **Five pin layouts** (Top band, Label, Pair, List, Frame) replace the
  three, as one family of labels made to read as food for toddlers. The
  photo runs as large as it can, and each line of the title sits on its own
  rounded strip of colour with a white keyline, in a chunky rounded face,
  the lines tilting opposite ways like stickers put on by hand. Lead lines
  are 116 px and the dish noun up to 170. One extra fact may ride on a
  scalloped sticker or on a strip of white tape in Georgia italic. Each
  layout carries one of the site's own fruit drawings as a cut-out sticker,
  each colour field is scattered with confetti, a scalloped join marks
  where a field meets a photo, and a white pill carries the site address
  and the fruit row. Pages are pink, teal and mango yellow; the yellow and
  the red of the sticker ring come from the fruit drawings. Each line's
  size and each strip's width are set from a letter count, so a copy can
  be filled without measuring. Each layout has a generator brief with
  explicit "do not" lines for when no template exists. A roundup now has
  its own layout.
- **Pin templates ship as files.** The five layouts are PowerPoint files in
  `kitchen-pins/templates/`, one slide per page colour, built by a script
  that holds the measurements and prints the piece tables for the
  Pinterest profile. Each file holds sample words and a placeholder photo,
  so it opens looking like a finished pin. `/kitchen pins templates`
  imports them into Canva as editable designs, checks each, repairs once,
  and reports what still needs a touch. The files name Lilita One for the
  title.
- **Pins built from templates, filled by name.** `/kitchen pins templates`
  tags each template's text fields and photo slots as Canva data fields.
  Each pin is a one-page copy of the template page for its colour, filled
  by name with Canva's autofill, which keeps the design exactly as made,
  including anything added to the template in Canva's editor. The skill
  then sizes each line and strip, checks the photo sits well in its slot,
  asks once before saving, and downloads the export instead of linking
  it. A copy with no data fields (an untagged template, or a Canva plan
  below Pro) is filled by finding its sample words, and a brief is
  generated only when no template exists. Generation never stands in for the photo: Canva's own
  guidance says it tends to redraw a lifestyle photo, so the real photo is
  put back and compared at full size.
- **A "Post from Canva" link on each pin card**, which opens the saved
  design on Canva's Pinterest publish screen. The person still posts.
- **A suggested board for each pin**, the keyword inside the first 40
  characters of every title, new angles on a repeat run for a post, and a
  note that the three pins can be scheduled in one sitting.
- **A one-time Pinterest profile check** in the tracking audit.
- **Search against last year is read on clicks only.** Search Console
  logged impressions, click rate and position wrongly from 13 May 2025 to
  27 April 2026 (Google's own anomalies page), so the refresh check no
  longer uses places lost against last year.
- **Tracking audit:** the sender of the confirmation email, and one recipe
  block on a published recipe page.
- **Posts:** FAQ questions taken from what people actually ask, one line on
  what the post adds, a hero image at least 1,200 px wide. FAQ blocks no
  longer earn a Google result of their own (since 7 May 2026).
- **Reels:** five hashtags at most and the dish's plain name once in the
  caption.
- **Refreshes** protect the searches a post still earns clicks for.
- **`analyze.py`** - a `warnings` list; anchor columns and a "Not scored"
  verdict for ideas; `year_ago` and total revenue per 1,000 visits for the
  monthly review; `ad_weeks`.
- **`mine.py`** - `top`, `laggards` and each pattern's standing;
  re-engineer buckets that cover every line the writing gates catch.

### Changed
- **Email colours** - the recipe button is dark text on teal and links are
  dark and underlined; white on teal and teal as text are gone.
- **No export or screenshot is asked for anywhere.** The connected
  platform is the source; a file the user offers is used, never requested.
- **`kitchen-post`** finds shared files with the same stop as the other
  skills, checks for duplicates on the live site first, and rebuilds the
  home page.
- **`/kitchen home`** reads the evidence home by time, groups a run's
  files into one row, builds the numbers from whichever files exist, and
  carries the setup result over on rebuilds instead of re-checking.
- **`kitchen-analytics`** - `month`, `pages` and `funnel` save under their
  own names; every threshold is in `rules.json`.
- `kitchen-evidence` records each scan and results page address in its
  brief.

### Fixed
- A `pages`, `funnel` or `month` run replaced the week on the home page.
- Ad revenue per 1,000 visits was divided by weeks that had no ad revenue.
- Percentages were shown on counts under 30.
- A missing optional column was read as zero; unreadable dates and
  amounts were dropped silently; a table could be picked by a look-alike
  file name; `--asof` did not apply to the page table.
- Page sign-up rates compared different pages and windows.
- An idea could be marked "Already made" by a word inside another word,
  and empty readings were worded as findings.
- A large page listed for the first time read "new" instead of "spiking".
- `mine.py --top` dropped the laggards; "12 min" parsed as twelve million.
- Home page: the saved-where pill, setup gaps without a date, unreadable
  data, and time stamps in file-name form.
- The escape for `<` in page data had been lost from two instruction
  files.
- Pinterest title, description and size limits now cite Pinterest's own
  page, opened and read, instead of secondary sources.

## [0.4.0] - not yet tagged

The business numbers join the suite. One new skill, seven in all, and the
kitchen home page becomes the one page for outputs and numbers.

### Added
- **`kitchen-analytics`** - `week` (the weekly review: site views split into
  top pages and everything else, visits by channel with AI assistants as
  their own row, pages marked spiking, cooling, slipping, rising or new,
  each social platform's week against its own usual, list growth, where sign-ups come from and how many confirm, the path to a
  product sale, what shipped that week, and at most three decisions),
  `month` (against last year, revenue per 1,000 visits, the refresh list,
  searches in reach), `pages`, `funnel`, `ideas` (a scored list of what to
  make next) and `tracking` (what cannot be measured yet, with who makes
  each fix). Read-only. Reachable as `/kitchen analytics`, or `/kitchen
  week`, `month`, `funnel`, `ideas` and `tracking`.
- **`analyze.py`** - turns small derived tables into the weekly snapshot and
  the scored ideas list. Standard library only, with `test_analyze.py` and
  synthetic fixtures. Reads against a median of the 8 weeks before, with a
  noise band wide enough for small counts; gives every share its likely
  range; says "too early to tell" and "too few to call" by rule. Every
  threshold is in `rules.json`.
- **Numbers views on the kitchen home page** - This week, Email list, Sales
  and What to make next, beside the existing Kitchen home view, each with
  its own address (`#week`, `#list`, `#sales`, `#ideas`). Filled from the
  newest week, ideas and tracking files; charts are inline SVG with their
  numbers in a table beneath.
- **One link standard** for pins, email, Instagram and Facebook
  (`kitchen-analytics/references/tracking.md`), so visits and sign-ups are
  credited to the right place.
- **Idea scoring** - search and Pinterest demand against one anchor term,
  video appetite, own proof and business value, with the parts shown; a
  publish-by date for seasonal ideas (last year's peak less 45 days); a
  check for a twin already posted.
- **Connected platforms as the source** - Google Analytics, Search Console,
  Kit (growth, sign-up attribution, broadcasts, purchases), the social
  platforms (Instagram, Pinterest, YouTube, TikTok) and the ideas table,
  each fact dated 2026-11-29 with its source. Nothing is exported or
  screenshotted; a platform that is not connected is listed as missing.
  Ad revenue has no connection and is the one number asked for.

### Changed
- `/kitchen setup` checks seven skills, both scripts' self-tests, Kit's
  growth numbers, each analytics and social platform and the ideas table,
  and offers to add the
  `kitchen-analytics` sub-folder to an evidence home made earlier.
- `/kitchen home` copies the newest analytics files into the page's
  `analytics` object; it recomputes nothing.
- `kitchen-pins next` ranks up pages the weekly review marks spiking or
  slipping. `kitchen-email` treats a spiking page as a strong pick, and
  writes plain links because Kit tags email links itself. `kitchen-hooks
  trends` reads a recent ideas file before fetching trends again.
- The Pinterest profile's lead time now cites Pinterest's own guidance
  (launch 4 to 6 weeks before a big moment).
- `kitchen-evidence results` reads the connected platform first and no
  longer offers screenshots or exports up front; one that is offered still
  counts as a source.
- The install prompt and README name seven folders.

### Notes for the first live run
- Which analytics and social platforms are connected on Ali's account,
  and whether Kit's sign-up attribution comes back through its connector,
  decide how much of the weekly review is filled on the first run.
- Sales are counted in Kit. Google Analytics cannot follow a visitor onto
  the Kit product page; the buy-button click becomes measurable once its
  key event is made (`tracking.md`, section 3).

## [0.3.0] - not yet tagged

Pinterest pins and a shared evidence loop. Two new skills, six in all.

### Added
- **`kitchen-pins`** - three researched Pinterest pins for a live post,
  built in Canva on the Toddler Kitchen brand kit (Canva is the output;
  copy plus design briefs only when the connector is off), with title,
  description, alt text and a tracked link each, on one review page per
  recipe. Also `next` (five posts to pin this week, read 30 to 45 days
  ahead of the season), `update` (one pin or the copy) and `posted`
  (records pins as live). Only accepts addresses on the site's own host.
  Never posts to Pinterest. Reachable as `/kitchen pins`.
- **`kitchen-evidence`** - `scan` (what is working now on a platform and
  topic, graded and cited, with a page), `mine` (rank real hooks from a
  table into patterns), `teardown` (one reel or pin, one schema) and
  `results` (own numbers against the account's own median and the pins
  link register, with a page). Reachable as `/kitchen evidence`.
- **Platform profiles** for Pinterest and Instagram reels: intent, hook
  surface, ranking metric, specs with source and date checked, lead time,
  source and tool ladders, producer notes. The Pinterest profile carries the
  pin design brief, three named layouts and the approved overlay colour
  pairs with their contrast ratios.
- **`mine.py`** - adapted from Ootto's MIT-licensed `mine_hooks.py` (see
  `THIRD_PARTY_NOTICES.md`), with `vocabulary.json`, `test_mine.py` and
  synthetic fixtures. Standard library only.
- **`test_gates.py`** - runs the four writing-floor gates, with real
  `grep -ciE`, on a fixture holding one line for every term they match, in
  the UTF-8 and C locales.
- **Evidence home** - a private Google Drive folder, `TTK Kitchen Evidence`,
  holds a dated, create-only copy of what the skills learn, so both accounts
  see it. Each skill writes only its own `data/` folder; newer files are
  pulled at the start of a run.
- **`/kitchen setup`** - read-only check of the six skills, the shared
  rules, Canva, Drive, Kit, an analytics source, web research and Python.
- **`/kitchen home`** - one home page, rebuilt from the saved records: each
  recipe's stage and next step, the 20 most recent runs in order, the
  newest scan and results headlines, and connectors that are off. Designed
  once as `kitchen/references/home-page.html` in the TTK brand; the scan,
  results and pins pages take their styles from it.

### Changed
- **Writing floor gates** (still four; `kitchen-email`, `kitchen-post` and
  `kitchen-hooks` pick these up with no edits):
  - Gate 1 (food negativity) adds hiding food: `sneaky`,
    `sneak(s|ing|ed)? (in|it|them|some|more|the|veg)` and
    `hid(e|es|ing|den) (the )?veg`.
  - Gate 3 (clinical overreach): `fix your picky` becomes `fix (your )?picky`,
    so "fix picky eating" is caught; `cure|cured` becomes `\bcure[ds]?\b`, so
    "secure" no longer matches (this also stops matches inside words such as
    "procure" and "manicure").
  - Gate 4 (hype): `you won'?t believe` becomes `you won.{0,3}t believe`, so a
    curly apostrophe is caught in any locale.
- **`kitchen-hooks`** - `analyze` and `study` are handed to
  `kitchen-evidence`, which now owns snapshots, pattern reports, inspiration
  files and the swipe file (copied once from `kitchen-hooks/data/`; the
  originals stay). The first-run caption-voice step moves with `analyze`;
  it now writes a dated file, ready to add to `ttk-voice.md` in the repo,
  and never edits `ttk-voice.md` at run time.
  `shoot` reads its evidence from `kitchen-evidence/data/`; with none on
  file it still writes hooks labelled Inferred. A republished creation kit
  links to the recipe's pins page.
- **`kitchen`** router - `pins`, `evidence` (and `scan`, `mine`, `teardown`,
  `results`), `setup` and `home` routes; the one-artifact wording now says
  hooks and post share the kit while pins and email have their own output;
  `full` ends by pointing to `/kitchen pins <url>` once the post is live.
- **`performance-and-trends.md`** - one line pointing at the machine copy of
  the reel metric rule in `vocabulary.json`.
- **`sync-from-project.sh`** - syncs `kitchen-evidence` and `kitchen-pins`.
- **README** - six skills, `/kitchen setup` first, connector setup,
  troubleshooting, a first-live-run checklist.

### Not in this release
- Video pins from reel footage (deferred).
- Posting or scheduling to Pinterest (never; a person publishes).

## [0.2.0] - 2026-10-22

Adds a fourth skill, `kitchen-email`, alongside the performance and recipe
references built since 0.1.0.

### Added
- **`kitchen-email`** - weekly Sunday Kit email: 1-3 seasonal recipes from
  the site, a starter intro for Ali, a 3x5 Dinner Prep Method sale box in
  sale windows (Black Friday, New Year, back to school, or on request), a
  3x5 P.S. every week, built in the TTK palette on her "Monthly Newsletter"
  Kit template. Saves an unsent draft only. Reachable as `/kitchen email`.
- **Performance & trends** (`performance-and-trends.md`) - the metric hierarchy
  (shares/saves/follows/watch-time over likes), attribution method, and a
  ranked trend-source list (own account, peers, Google/Pinterest Trends,
  seasonality). New `trends` mode; `analyze` now ranks on growth metrics and
  tags each post by topic/ingredient/format.
- **Recipe structure** (`recipe-structure.md`) - WP Recipe Maker schema
  (grounded in the live site), the reliable create path via
  `WPRM_Recipe_Saver::create_recipe`, and API connection via WP-CLI/SSH or
  Application Passwords. `kitchen-post` now emits a structured WPRM recipe
  block so recipe drafts ship as real cards.

### Changed
- **`kitchen`** router - new `email` (or `newsletter`) route to
  `kitchen-email`; it runs on its own and is not part of `full`.
- **`sync-from-project.sh`** - syncs `kitchen-email` too.
- **README** - four skills, the email skill's files, and Kit connector setup.

## [0.1.0] - 2026-09-02

First published version. Built over two sessions from a single request
("a skill for Instagram hooks") into a three-skill suite.

### Added
- **`kitchen-hooks`** - reel hooks tailored to real footage (`shoot`), account
  analysis (`analyze`), inspiration study of other accounts (`study`), and a
  drift-reporting `refresh`. Accepts a file, a folder, or a dish name; scouts
  directories and converts iPhone HEIC automatically.
- **`kitchen-post`** - a fresh blog post from a shoot, delivered on the shared
  creation-kit artifact. Net-new by default; complementary angle when a post on
  the recipe already exists. WordPress update package only on explicit request.
- **`kitchen`** - router with `full`, `guide` (checkpointed), `update`
  (rework one piece), and pass-through dispatch to the workers.
- **Shared writing floor** (`hook-writing-floor.md`) - grep-gated bans on food
  negativity, parent shaming, clinical overreach, and hype; plus the catchy
  floor requiring every hook to name its catch mechanism.
- **Measured voice profile** (`ttk-voice.md`) - derived from all 143 published
  posts (183,908 words): Canadian spellings, spaced-hyphen dash, no emoji, the
  brand vocabulary, the three proven openers, and the post skeleton.
- **Instagram data ladder** (`instagram-data.md`) - Graph API insights →
  Business Discovery → scraping, each with its provenance grade.

### Notes
- Voice corpus covers the site through 2026-07-13 (the mirror's newest post);
  refresh after the next DB import.
- Instagram caption voice not yet measured - the `analyze` mode adds it on
  first run.
- `data/` working folders are excluded from this repo by design.
