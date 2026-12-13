# TTK Kitchen Skills

**After installing, run `/kitchen setup` first.** It checks that all seven
skills and their connectors are working, and tells you what to fix.

A suite of [Claude](https://claude.com/claude-code) skills for turning a food
shoot into content for **The Toddler Kitchen** - Instagram reel hooks and a
matching blog post on one reviewable page, the weekly Sunday email,
Pinterest pins built in Canva, a shared record of what is working, and a
weekly read of the business numbers that ends in decisions - always in the
dietitian's own voice and never negative about food.

Built for one business, but the design ideas (a measured voice profile, a
grep-gated writing floor, provenance grades on every number) transfer to any
content-generation skill.

## The seven skills

| Skill | Role |
|---|---|
| **`kitchen`** | Router. `full` runs the hooks-and-post pipeline; `guide` walks it with checkpoints; `update` reworks one piece of a creation that already ran; `setup` checks the install; `home` publishes the kitchen home page; `instagram` / `post` / `email` / `pins` / `evidence` / `analytics` dispatch to the workers. |
| **`kitchen-hooks`** | Instagram reel hooks tailored to real footage (`shoot`), plus `trends` and `refresh`. `analyze` and `study` still work and are handed to `kitchen-evidence`. |
| **`kitchen-post`** | A fresh blog post from the shoot, in the site's measured voice, delivered on the same creation kit. Net-new by default; pivots to a complementary angle when a post on the recipe already exists. Drafts and recipe card data are saved with dated names and shared with both accounts. |
| **`kitchen-email`** | The weekly Sunday email in Kit, skimmable on a phone: one featured recipe (the newest post), a short seasonal roundup of up to nine more in two or three groups with their photos, one dietitian tip written through a responsive feeding lens, a 3x5 Dinner Prep Method sale box in sale windows and a 3x5 P.S. every week, in the TTK palette. Every curated tip carries a source check and waits for Ali's approval (`tip approve`), once per write-up. Saves an **unsent Kit draft** and a preview page only; Ali schedules it. Runs on its own, not as part of `full`. |
| **`kitchen-pins`** | Three researched Pinterest pins for a live post, built in **Canva** from the suite's five layouts (by copying a saved template, or generating from a brief when no template exists yet), each with title, description, alt text, a suggested board and a tracked link, on one review page per recipe. Also `next` (what to pin this week), `update` and `posted`. Never posts to Pinterest. Runs on its own, after a post is live. |
| **`kitchen-evidence`** | What is working, graded and cited: `scan` a platform and topic, `mine` a table of real hooks into patterns, `teardown` one reel or pin, and `results` for own numbers. Feeds `kitchen-pins` and `kitchen-hooks`. Read-only on every platform. |
| **`kitchen-analytics`** | The business numbers, read against the site's own usual and turned into at most three decisions: `week` (site views split into top pages and everything else, where visits came from, how each social platform did, the list, the path to a sale), `month`, `pages` (spiking, slipping, busy with few sign-ups, searches in reach), `funnel`, `ideas` (a scored list of what to make next, with publish-by dates) and `tracking` (what cannot be measured yet, and who fixes it). Fills the numbers views of the kitchen home page. Read-only on every platform. |

The workers stay independently invocable; the router just adds less typing and
the combined pipeline.

## Principles that make it safe to run unattended

- **One creation kit for hooks and post; pins and email have their own
  output.** Hooks and post publish to the same creation-kit page and updates
  republish to the same URL. Pins get one review page per recipe, linked to
  the kit when both exist. The email is a Kit draft.
- **Food-positive, RD-safe voice.** A shared, grep-gated writing floor bans food
  negativity, parent shaming, clinical overreach, and hype - the account
  belongs to a registered dietitian, so every line has to survive her saying
  it to a peer. See `kitchen-hooks/references/hook-writing-floor.md`. Every
  skill that writes copy loads it and stops if it cannot.
- **Catchy is enforced, not hoped for.** Every hook names its catch mechanism
  (curiosity gap, vivid specific, twist, claimed payoff) or it isn't done.
- **The voice is measured, not invented.** `ttk-voice.md` is derived from the
  site's full published corpus (spellings, dash style, vocabulary, the post
  skeleton) rather than guessed.
- **Numbers are sourced, never invented.** Every metric and every "why it
  worked" claim carries a provenance grade: Measured (own analytics), Public
  (read in public), or Inferred (labelled judgment).
- **Popular is not the same as on-brand.** Patterns found in public that run
  on fear, shame or hype are logged and re-engineered, never imported.
- **Brand, not borrowed.** Anything visual uses the established TTK palette and
  fonts; when another account inspires a pattern, only the mechanism is taken,
  never the look.

## Layout

```
kitchen/SKILL.md                        router: pipeline, setup, home
kitchen/references/
  home-page.html                        the designed home page template, with the numbers views; style source for the other pages
kitchen/scripts/
  fill_page.py                          fills a page template's data slot safely (home page, email preview)
  test_fill_page.py                     script tests, run by hand
kitchen-hooks/SKILL.md                  reel hooks; analyze and study hand off to kitchen-evidence
kitchen-hooks/references/
  hook-writing-floor.md                 the food-positive + catchy voice rules (four grep gates)
  ttk-voice.md                          measured site voice profile
  instagram-data.md                     Graph API / Business Discovery / scrape ladder
  performance-and-trends.md             metric hierarchy, attribution, trend sources
kitchen-post/SKILL.md                   blog post from the shoot
kitchen-post/references/
  post-template.md                      post block template
  recipe-structure.md                   WP Recipe Maker schema and create path
kitchen-email/SKILL.md                  weekly Sunday Kit email (draft only)
kitchen-email/references/
  email-template.md                     email shape, section rules, word budget + measured email voice
  kit-layout.md                         palette, sizes, the Kit block for each part, fallbacks
  email-preview.html                    the designed preview page: review notes, tip check, the email
  tip-lens.md                           the responsive feeding lens, sources, the tip check, approval
  seasonal-calendar.md                  month-by-month fit + sale windows
  3x5-method.md                         3x5 product facts and off-limits claims
kitchen-evidence/SKILL.md               scan, mine, teardown, results
kitchen-evidence/references/
  evidence-home.md                      Drive folder layout, create-only rule, pulls, fallback
  teardown.md                           one schema: reel fields and pin fields, by input type
  vocabulary.json                       patterns per platform, benefit words, metric rules
  platforms/pinterest.md                Pinterest profile: specs, ladders, pin design brief
  platforms/instagram-reel.md           Instagram reel profile
kitchen-evidence/scripts/
  mine.py                               rank and bucket hooks from a CSV (adapted, MIT)
  test_mine.py                          script tests, run by hand
  test_gates.py                         writing-floor gate tests (real grep), run by hand
  fixtures/                             synthetic CSVs and the gate fixture
kitchen-pins/SKILL.md                   Pinterest pins in Canva, next, update, posted, templates
kitchen-pins/templates/                 the five pin layouts as PowerPoint files, imported into Canva, with the sticker, fruit, confetti and placeholder pictures they use
kitchen-pins/scripts/
  build_templates.py                    holds the measurements and builds those files (needs python-pptx); --spec prints the piece tables
  test_build_templates.py               checks sizes, colours, sample words, margins and the tables in the Pinterest profile; skips the file checks without python-pptx
kitchen-analytics/SKILL.md              week, month, pages, funnel, ideas, tracking
kitchen-analytics/references/
  sources.md                            where each number comes from: the connected analytics and social platforms
  tables.md                             the small derived tables the script reads
  snapshot.md                           the saved files and the home page's analytics object
  metrics.md                            what each number means, reading rules, finding-to-decision pairings
  idea-scoring.md                       the ideas table, the score and the verdicts
  tracking.md                           the link standard, the measurement audit, the path to a sale
  rules.json                            every threshold the script uses
kitchen-analytics/scripts/
  analyze.py                            weekly snapshot and ideas score from CSV tables (standard library)
  test_analyze.py                       script tests, run by hand
  fixtures/                             synthetic tables only
THIRD_PARTY_NOTICES.md                  the Ootto MIT notice and method credits
```

**`data/` is intentionally not in this repo.** Each skill writes its working
output (shoot notes, drafts, scans, pins records, swipe files, voice
exemplars) to its own local `data/` folder. That content is per-shoot and
includes the client's published material, so it stays out of version control
(see `.gitignore`). The shared copy lives in the evidence home (below).

## Using these in a project

Copy this prompt into a new chat with Claude:

```text
Install the Toddler Kitchen skills from https://github.com/brandonellis/ttk-kitchen-skills. Add all seven skill folders together, side by side: kitchen, kitchen-hooks, kitchen-post, kitchen-email, kitchen-pins, kitchen-evidence and kitchen-analytics. Do not install them one by one, and do not copy any data folders. When they are in, run /kitchen setup and show me the results table. If you cannot install skills yourself here, tell me exactly where to add them instead.
```

The seven skills load shared files from each other's folders, so they always go
in as a set, never one by one. In Claude Code they go in a project's
`.claude/skills/` folder.

`kitchen-post` and the analysis modes look for a local WordPress mirror when
one is available and degrade gracefully when it isn't.

## Connectors and access (setup on a new machine or account)

`/kitchen setup` reports each of these as ready or missing.

**Canva connector - required for finished pins.** `kitchen-pins` builds every
pin in Canva and puts each design's edit link on the review page. The
reliable route is the suite's five pin templates, one per layout. They ship
as PowerPoint files in `kitchen-pins/templates/`, and `/kitchen pins
templates` imports them into Ali's Canva as editable designs and tags their
fields; after that each pin is a one-page copy of a template page, filled
by field name with Canva's autofill and then sized line by line. Canva
says autofill needs Canva Pro or above; without it the copy is filled by
finding the template's sample words. A template can be dressed further in
Canva and still fills the same way. Until they
are set up it generates each pin from a written brief on the
Toddler Kitchen brand kit, which needs Canva Pro or above; without the
kit, pins use the palette written in the Pinterest profile. Saving an
edited design asks for approval once per run. Without the connector,
pins arrive as copy plus a design brief. For real pin previews on the review
page, add `media.canva.com` and `export-download.canva.com` to the allowed
domains (Settings, Capabilities).

**Google Drive connector - required for the shared evidence folder.** A
private folder named exactly `TTK Kitchen Evidence`, with sub-folders
`kitchen-evidence`, `kitchen-hooks`, `kitchen-pins`, `kitchen-analytics`,
`kitchen-email` and `kitchen-post`, shared with Ali's and Brandon's accounts
only (no link sharing). `/kitchen setup` offers to
create it and asks first. Files there are never edited: every save is a new
dated file. Without Drive, everything still works and is "saved locally
only".

**The analytics and social platforms - where the numbers come from.** The
platforms connected on Ali's account: Google Analytics and Search Console
for the site, Kit for the list and sales, and Instagram, Pinterest, YouTube
and TikTok for reach and for what people watch. The skills name no single
vendor, and `kitchen-analytics` never asks for an export or a screenshot. A platform that is not
connected is listed as missing: `results` says so, `pins next` ranks without
own numbers, and the weekly review leaves out that platform's part.

**The ideas table - for `/kitchen analytics ideas`.** A connector to the
table the recipe ideas are kept in (Airtable has its own), or a list given
in the chat.

**Ad revenue - the one number that is asked for.** The ad network has no
connector and no public reporting, so the weekly review asks once for the
week's total and carries on without it if there is no answer.

**WordPress Application Password - required for the post/recipe pipeline.**
The only access that matters when there's no local WordPress. It runs the
live REST API: kitchen-post uses it to read existing posts (duplicate check,
quantities, internal links, voice study) and to create recipes + **draft**
posts on the live site; kitchen-pins and kitchen-email use it to read posts
when present. Create it in WP admin → Users → Profile → Application
Passwords, then store (chmod 600):
- `~/.config/ttk/wp-url` - e.g. `https://www.thetoddlerkitchen.com`
- `~/.config/ttk/wp-user` - the WordPress username it belongs to
- `~/.config/ttk/wp-app-password` - the 24-character password

Prod posts are always created as **drafts**; a human publishes.

**Instagram Graph API token - optional.** Only for *Measured* reel analysis
(reach / saves / shares / watch time), when no Instagram connection is on
the account. The suite works without it, from a read of the public grid.
Setup and endpoints in `kitchen-hooks/references/instagram-data.md`
(`~/.config/ttk/ig-token`, `ig-user-id`, `app-id`, `app-secret`).

**Kit connector - required for `kitchen-email` drafts and for list and
sales numbers.** The claude.ai Kit (ConvertKit) connector, connected via
OAuth; it needs a paid Kit plan. `kitchen-email` uses `list_broadcasts`,
`get_broadcast`, `get_broadcast_schema` and `create_broadcast`, which only
ever creates drafts; without the connector, the email is delivered as an
HTML preview and text instead. `kitchen-analytics` uses read tools only
(`get_growth_stats`, subscribers with their sign-up attribution, broadcast
numbers, `list_purchases`) and keeps counts, never people.

**Web research - for scans.** gstack `/browse` in Claude Code, or the host's
browser tool in Cowork or claude.ai, then web search. Without either, scans
fall back to links and screenshots you supply.

**Python 3 - for mining and the weekly numbers.**
`kitchen-evidence/scripts/mine.py` and `kitchen-analytics/scripts/analyze.py`
use the standard library only. Without Python, both are done by hand and
say so.

Credentials live **outside this repo** in `~/.config/ttk/` (never committed).
No analytics, brand kit id or Drive id is ever written into this repo.

## One-time setup

1. **Local step, on a host that ran `kitchen-hooks` before 0.3.0.** Copy
   `kitchen-hooks/data/swipe.md` and `kitchen-hooks/data/inspiration/` into
   `kitchen-evidence/data/`. Keep the originals.
2. **The evidence home.** Create the `TTK Kitchen Evidence` folder (or let
   `/kitchen setup` offer to), share it with the two accounts only, and
   upload copies of the local `data/` files under dated names. The steps are
   in `kitchen-evidence/references/evidence-home.md`, "One-time setup". A
   folder made earlier needs the newer sub-folders: `kitchen-analytics`
   (0.4.0), `kitchen-email` and `kitchen-post` (0.5.0). `/kitchen setup`
   offers to add them.
3. **Pin templates, once.** Run `/kitchen pins templates` with Canva
   connected. It imports the five template files, checks each against the
   measurements in the Pinterest profile, tags the fields so pins fill by
   name, and says what still needs a
   touch (most likely a font that did not arrive as Lilita One, which Canva's
   tools cannot change). The pins on the "Pin layouts" page show what each
   should look like.
4. **Tracking, once.** Run `/kitchen analytics tracking` and work through
   its fix list. The two that matter most: switch on Kit's automatic tags
   for email links (Ali), and make the buy-button click a key event in
   Google Analytics (Brandon). The steps are in
   `kitchen-analytics/references/tracking.md`.

## Tests (run by hand before a release)

```
python3 kitchen-evidence/scripts/test_mine.py
python3 kitchen-evidence/scripts/test_gates.py
python3 kitchen-analytics/scripts/test_analyze.py
python3 kitchen/scripts/test_fill_page.py
```

`test_gates.py` runs the writing floor's four `grep -ciE` gates on a fixture
with one line for every term they match; any change to a gate pattern must
keep it green.

## Troubleshooting

| Message | What it means | Fix |
|---|---|---|
| "Cannot load `<path>`; stopping before writing any copy." (the path is the writing floor, the voice profile, a platform profile or `vocabulary.json`) | The skill could not find a shared file, by its own folder or by searching the install, so it stopped before writing anything. | Install all seven folders together as siblings; run `/kitchen setup` to see which attempt failed. |
| "That isn't a Toddler Kitchen post address" | `kitchen-pins` only accepts `https://thetoddlerkitchen.com/…` or `https://www.thetoddlerkitchen.com/…`. | Paste the post's own address. |
| "Two records name two different review pages" | Pins records for one recipe point at two pages. | Answer which page is the real one; the skill does nothing until then. |
| "The brand kit needs Canva Pro" | `list-brand-kits` was missing or refused. | Upgrade the Canva account, or accept pins in the profile's palette. |
| "Evidence saved locally only" | Drive was not connected, the folder was not found, or the write was refused. | Connect Drive or create the folder; the next connected run offers to upload what was missed. |
| "Two folders named TTK Kitchen Evidence" | Drive search found two folders. | Keep one, rename or remove the other. |
| `mine.py: error: no metric column found … Headers found: …` | The table has no column the platform's metric rule knows. | Say which column to rank on; the skill re-runs with `--metric "<column>"`. |
| `mine.py: error: no hook column found …` | No title, hook or overlay column. | Rename the column so the table carries the titles. |
| "No own-numbers source connected" | `results` found no analytics source. | Connect one per platform; `/kitchen setup` lists what was found. |
| `analyze.py: <file> has no column for <name>. Headers found: …` | A table's header does not match the shapes in `kitchen-analytics/references/tables.md`. | Rename the header; the skill never guesses a column. |
| `analyze.py: no tables found in <folder>` | The weekly review had nothing to read: no analytics or social platform is connected in this chat. | Switch the connections on; `/kitchen setup` lists what was found. |
| "Too early to tell" or "too few to call" on the numbers views | Fewer than 4 earlier weeks, or fewer than 30 sign-ups for a source or form. | Nothing to fix. The read arrives as the weeks add up. |
| "Not tracked yet" on the Sales view | A step on the path to a sale has no measurement behind it. | `/kitchen analytics tracking` names the fix and who makes it. |

## First live run checklist

In the host where Ali works, after installing the seven folders:

1. `/kitchen help` lists `pins`, `evidence`, `analytics`, `setup` and `home`.
2. `/kitchen setup`: the shared rules load (note which attempt succeeded),
   the Canva tool names resolve, and the Drive folder is found.
3. A file created in the evidence home from one account reads back
   unchanged from the other.
4. `/kitchen scan pinterest <topic>`, `/kitchen pins <post-url>` (three
   designs appear in Canva on the brand kit, with edit links on the page),
   `/kitchen pins next`.
5. `/kitchen evidence results`, once an own-numbers source is connected.
6. `/kitchen home` twice, from two different chats: does the second run
   update the page at the same address?
7. `/kitchen analytics tracking`, then `/kitchen analytics week`: which
   analytics and social platforms were read, whether Kit's sign-up attribution comes back
   through the connector, and whether the numbers views of the home page
   fill and open at `#week`, `#list`, `#sales` and `#ideas`.
8. `/kitchen analytics ideas`: whether the ideas table can be read, and
   whether Google Trends and Pinterest Trends can be read in public from
   this host.

9. `/kitchen email`: whether Kit accepts every block in
   `kitchen-email/references/kit-layout.md` (a row inside a row, borders,
   two photos side by side on a phone), which fallbacks were needed, and
   whether the preview page shows photos once the site's image address is
   on the allowed list. Then `/kitchen email tip approve`.

Each finding becomes an issue and drives a 0.5.x revision.

## Keeping this repo current

The canonical copies live in the project's `.claude/skills/`. **Pull before
you sync:** run `git pull` here and bring any newer skill files into the
project copy first, or the sync will overwrite them. Then run
`./sync-from-project.sh` (it copies the seven skills and excludes every
`data/` folder), review `git status`, and commit.

## Roadmap

See [CHANGELOG.md](CHANGELOG.md) for history and the repo's Issues for open
work (first account analysis, Graph API token, caption-voice profile, video
pins, an analytics source per platform, counting purchases in Google
Analytics through a thank-you page).
