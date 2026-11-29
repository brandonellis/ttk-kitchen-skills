# TTK Kitchen Skills

**After installing, run `/kitchen setup` first.** It checks that all six
skills and their connectors are working, and tells you what to fix.

A suite of [Claude](https://claude.com/claude-code) skills for turning a food
shoot into content for **The Toddler Kitchen** - Instagram reel hooks and a
matching blog post on one reviewable page, the weekly Sunday email,
Pinterest pins built in Canva, and a shared record of what is working - always
in the dietitian's own voice and never negative about food.

Built for one business, but the design ideas (a measured voice profile, a
grep-gated writing floor, provenance grades on every number) transfer to any
content-generation skill.

## The six skills

| Skill | Role |
|---|---|
| **`kitchen`** | Router. `full` runs the hooks-and-post pipeline; `guide` walks it with checkpoints; `update` reworks one piece of a creation that already ran; `setup` checks the install; `home` publishes the kitchen home page; `instagram` / `post` / `email` / `pins` / `evidence` dispatch to the workers. |
| **`kitchen-hooks`** | Instagram reel hooks tailored to real footage (`shoot`), plus `trends` and `refresh`. `analyze` and `study` still work and are handed to `kitchen-evidence`. |
| **`kitchen-post`** | A fresh blog post from the shoot, in the site's measured voice, delivered on the same creation kit. Net-new by default; pivots to a complementary angle when a post on the recipe already exists. |
| **`kitchen-email`** | The weekly Sunday email in Kit: 1-3 seasonal recipes from the site, a starter intro for Ali to rewrite, a 3x5 Dinner Prep Method sale box in sale windows and a 3x5 P.S. every week, in the TTK palette. Saves an **unsent Kit draft** only; Ali schedules it. Runs on its own, not as part of `full`. |
| **`kitchen-pins`** | Three researched Pinterest pins for a live post, built in **Canva** on the Toddler Kitchen brand kit, each with title, description, alt text and a tracked link, on one review page per recipe. Also `next` (what to pin this week), `update` and `posted`. Never posts to Pinterest. Runs on its own, after a post is live. |
| **`kitchen-evidence`** | What is working, graded and cited: `scan` a platform and topic, `mine` a table of real hooks into patterns, `teardown` one reel or pin, and `results` for own numbers. Feeds `kitchen-pins` and `kitchen-hooks`. Read-only on every platform. |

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
  home-page.html                        the designed home page template; style source for the other pages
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
  email-template.md                     email shape + measured email voice
  kit-layout.md                         Kit template, brand palette, block build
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
kitchen-pins/SKILL.md                   Pinterest pins in Canva, next, update, posted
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
Install the Toddler Kitchen skills from https://github.com/brandonellis/ttk-kitchen-skills. Add all six skill folders together, side by side: kitchen, kitchen-hooks, kitchen-post, kitchen-email, kitchen-pins and kitchen-evidence. Do not install them one by one, and do not copy any data folders. When they are in, run /kitchen setup and show me the results table. If you cannot install skills yourself here, tell me exactly where to add them instead.
```

The six skills load shared files from each other's folders, so they always go
in as a set, never one by one. In Claude Code they go in a project's
`.claude/skills/` folder.

`kitchen-post` and the analysis modes look for a local WordPress mirror when
one is available and degrade gracefully when it isn't.

## Connectors and access (setup on a new machine or account)

`/kitchen setup` reports each of these as ready or missing.

**Canva connector - required for finished pins.** `kitchen-pins` builds every
pin in Canva on the Toddler Kitchen brand kit and puts each design's edit
link on the review page. The brand kit needs Canva Pro or above; without it,
pins use the palette written in the Pinterest profile. Without the connector,
pins arrive as copy plus a design brief. For real pin previews on the review
page, add `media.canva.com` and `export-download.canva.com` to the allowed
domains (Settings, Capabilities).

**Google Drive connector - required for the shared evidence folder.** A
private folder named exactly `TTK Kitchen Evidence`, with sub-folders
`kitchen-evidence`, `kitchen-hooks` and `kitchen-pins`, shared with Ali's
and Brandon's accounts only (no link sharing). `/kitchen setup` offers to
create it and asks first. Files there are never edited: every save is a new
dated file. Without Drive, everything still works and is "saved locally
only".

**An analytics source per platform - for own numbers.** Any connector or
token that reads Pinterest, Instagram or Google Analytics numbers on Ali's
account. The skills name no single vendor. Without one, `results` says so and
`pins next` ranks without own numbers.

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
(reach / saves / shares / watch time). The suite works without it, via
user-provided Insights screenshots or a `/browse` read of the public grid.
Setup and endpoints in `kitchen-hooks/references/instagram-data.md`
(`~/.config/ttk/ig-token`, `ig-user-id`, `app-id`, `app-secret`).

**Kit connector - required for `kitchen-email` drafts.** The claude.ai Kit
(ConvertKit) connector, connected via OAuth. The skill uses `list_broadcasts`,
`get_broadcast`, `get_broadcast_schema` and `create_broadcast`, which only
ever creates drafts. Without it, the email is delivered as an HTML preview
and text instead.

**Web research - for scans.** gstack `/browse` in Claude Code, or the host's
browser tool in Cowork or claude.ai, then web search. Without either, scans
fall back to links and screenshots you supply.

**Python 3 - for mining.** `kitchen-evidence/scripts/mine.py` uses the
standard library only. Without Python, `mine` ranks by hand and says so.

Credentials live **outside this repo** in `~/.config/ttk/` (never committed).
No analytics, brand kit id or Drive id is ever written into this repo.

## One-time setup

1. **Local step, on a host that ran `kitchen-hooks` before 0.3.0.** Copy
   `kitchen-hooks/data/swipe.md` and `kitchen-hooks/data/inspiration/` into
   `kitchen-evidence/data/`. Keep the originals.
2. **The evidence home.** Create the `TTK Kitchen Evidence` folder (or let
   `/kitchen setup` offer to), share it with the two accounts only, and
   upload copies of the local `data/` files under dated names. The steps are
   in `kitchen-evidence/references/evidence-home.md`, "One-time setup".

## Tests (run by hand before a release)

```
python3 kitchen-evidence/scripts/test_mine.py
python3 kitchen-evidence/scripts/test_gates.py
```

`test_gates.py` runs the writing floor's four `grep -ciE` gates on a fixture
with one line for every term they match; any change to a gate pattern must
keep it green.

## Troubleshooting

| Message | What it means | Fix |
|---|---|---|
| "Cannot load `<path>`; stopping before writing any copy." (the path is the writing floor, the voice profile, a platform profile or `vocabulary.json`) | The skill could not find a shared file, by its own folder or by searching the install, so it stopped before writing anything. | Install all six folders together as siblings; run `/kitchen setup` to see which attempt failed. |
| "That isn't a Toddler Kitchen post address" | `kitchen-pins` only accepts `https://thetoddlerkitchen.com/…` or `https://www.thetoddlerkitchen.com/…`. | Paste the post's own address. |
| "Two records name two different review pages" | Pins records for one recipe point at two pages. | Answer which page is the real one; the skill does nothing until then. |
| "The brand kit needs Canva Pro" | `list-brand-kits` was missing or refused. | Upgrade the Canva account, or accept pins in the profile's palette. |
| "Evidence saved locally only" | Drive was not connected, the folder was not found, or the write was refused. | Connect Drive or create the folder; the next connected run offers to upload what was missed. |
| "Two folders named TTK Kitchen Evidence" | Drive search found two folders. | Keep one, rename or remove the other. |
| `mine.py: error: no metric column found … Headers found: …` | The table has no column the platform's metric rule knows. | Say which column to rank on; the skill re-runs with `--metric "<column>"`. |
| `mine.py: error: no hook column found …` | No title, hook or overlay column. | Rename the column, or export with titles included. |
| "No own-numbers source connected" | `results` found no analytics source. | Connect one per platform; `/kitchen setup` lists what was found. |

## First live run checklist

In the host where Ali works, after installing the six folders:

1. `/kitchen help` lists `pins`, `evidence`, `setup` and `home`.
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

Each finding becomes an issue and drives a 0.3.x revision.

## Keeping this repo current

The canonical copies live in the project's `.claude/skills/`. **Pull before
you sync:** run `git pull` here and bring any newer skill files into the
project copy first, or the sync will overwrite them. Then run
`./sync-from-project.sh` (it copies the six skills and excludes every
`data/` folder), review `git status`, and commit.

## Roadmap

See [CHANGELOG.md](CHANGELOG.md) for history and the repo's Issues for open
work (first account analysis, Graph API token, caption-voice profile, video
pins, an analytics source per platform).
