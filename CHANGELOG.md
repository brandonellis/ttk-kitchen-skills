# Changelog

All notable changes to the TTK Kitchen Skills suite.

## [Unreleased]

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
- **`kitchen-email`** — weekly Sunday Kit email: 1-3 seasonal recipes from
  the site, a starter intro for Ali, a 3x5 Dinner Prep Method sale box in
  sale windows (Black Friday, New Year, back to school, or on request), a
  3x5 P.S. every week, built in the TTK palette on her "Monthly Newsletter"
  Kit template. Saves an unsent draft only. Reachable as `/kitchen email`.
- **Performance & trends** (`performance-and-trends.md`) — the metric hierarchy
  (shares/saves/follows/watch-time over likes), attribution method, and a
  ranked trend-source list (own account, peers, Google/Pinterest Trends,
  seasonality). New `trends` mode; `analyze` now ranks on growth metrics and
  tags each post by topic/ingredient/format.
- **Recipe structure** (`recipe-structure.md`) — WP Recipe Maker schema
  (grounded in the live site), the reliable create path via
  `WPRM_Recipe_Saver::create_recipe`, and API connection via WP-CLI/SSH or
  Application Passwords. `kitchen-post` now emits a structured WPRM recipe
  block so recipe drafts ship as real cards.

### Changed
- **`kitchen`** router — new `email` (or `newsletter`) route to
  `kitchen-email`; it runs on its own and is not part of `full`.
- **`sync-from-project.sh`** — syncs `kitchen-email` too.
- **README** — four skills, the email skill's files, and Kit connector setup.

## [0.1.0] - 2026-09-02

First published version. Built over two sessions from a single request
("a skill for Instagram hooks") into a three-skill suite.

### Added
- **`kitchen-hooks`** — reel hooks tailored to real footage (`shoot`), account
  analysis (`analyze`), inspiration study of other accounts (`study`), and a
  drift-reporting `refresh`. Accepts a file, a folder, or a dish name; scouts
  directories and converts iPhone HEIC automatically.
- **`kitchen-post`** — a fresh blog post from a shoot, delivered on the shared
  creation-kit artifact. Net-new by default; complementary angle when a post on
  the recipe already exists. WordPress update package only on explicit request.
- **`kitchen`** — router with `full`, `guide` (checkpointed), `update`
  (rework one piece), and pass-through dispatch to the workers.
- **Shared writing floor** (`hook-writing-floor.md`) — grep-gated bans on food
  negativity, parent shaming, clinical overreach, and hype; plus the catchy
  floor requiring every hook to name its catch mechanism.
- **Measured voice profile** (`ttk-voice.md`) — derived from all 143 published
  posts (183,908 words): Canadian spellings, spaced-hyphen dash, no emoji, the
  brand vocabulary, the three proven openers, and the post skeleton.
- **Instagram data ladder** (`instagram-data.md`) — Graph API insights →
  Business Discovery → scraping, each with its provenance grade.

### Notes
- Voice corpus covers the site through 2026-07-13 (the mirror's newest post);
  refresh after the next DB import.
- Instagram caption voice not yet measured — the `analyze` mode adds it on
  first run.
- `data/` working folders are excluded from this repo by design.
