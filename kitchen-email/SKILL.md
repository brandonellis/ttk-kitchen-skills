---
name: kitchen-email
description: Draft The Toddler Kitchen's weekly Sunday email in Kit (ConvertKit) - one featured recipe (the newest post), a short seasonal roundup of up to nine more in two or three groups, one dietitian tip written through a responsive feeding lens, a 3x5 Dinner Prep Method sale box near Black Friday, New Year or back to school, and a 3x5 P.S. on every email, in the TTK brand colours and skimmable on a phone. Every curated tip carries a source check and waits for Ali's approval. Saves an unsent Kit draft and a preview page, never sends. Use whenever Ali or Brandon asks for the weekly email, the newsletter, the Sunday email, a Kit broadcast, "this week's email", which recipes to feature in an email, or a Black Friday / sale email for the 3x5 method, even if Kit isn't named.
argument-hint: "[<send date YYYY-MM-DD> · sale \"<discount, code, end date>\" · recipes <url-or-slug,...> · tip \"<topic>\" · tip approve · tip decline · tips · help] - no args drafts for the coming Sunday"
disable-model-invocation: false
---

# /kitchen-email - the weekly Sunday email

Part of the `/kitchen` suite. It writes The Toddler Kitchen's weekly Sunday
email: one featured recipe, a short seasonal roundup, one dietitian tip and
a P.S. for the 3x5 Dinner Prep Method, in the brand's colours. It should
give a lot without feeling like a lot, read like Ali and never like a list
of links, and be easy to skim on a phone. The result is an **unsent draft
broadcast in Kit** and a preview page. Ali rewrites the intro, checks the
tip, picks the audience and schedules it herself.

Three rules sit above everything else:

- **Never send, never schedule.** The skill creates a Kit draft and stops.
  An email that reaches thousands of inboxes can't be taken back, so the
  person who clicks Send is always Ali.
- **Nothing invented.** Every recipe is a real, live post. Every blurb fact
  and every note comes from that post. Every sale detail comes from Ali. A
  visible `[CONFIRM]` is better than a plausible guess.
- **The tip speaks as a pediatric dietitian, through a responsive feeding
  lens.** The parent decides what is offered, when and where; the child
  decides whether to eat and how much. Its substance comes from established
  pediatric feeding guidance and from Ali's posts
  (`references/tip-lens.md`), never from judgment alone. Every statement
  is listed with the passage it rests on, and a tip that is not her own
  writing waits for her approval, once per write-up.

## Finding shared files

Shared files live in sibling skill folders, and a relative path does not
always resolve from this skill's own folder. For every file in another
skill's folder: work out this skill's own folder first (from the base
directory the host gives when the skill loads, or by locating this
`SKILL.md`), build the absolute path from it, and if that fails, search the
skills install location for the file by its relative path, for example
`kitchen-hooks/references/hook-writing-floor.md`. **If the writing floor or
the voice profile cannot be loaded either way, stop and say exactly:
"Cannot load <path>; stopping before writing any copy."**

## Modes (from args)

| Args | What it does |
|---|---|
| *(none)* | Drafts for the coming Sunday. If today is Sunday, the send date is next Sunday unless Ali says "today". |
| `<YYYY-MM-DD>` | Drafts for that send date. Seasonality and sale windows follow this date. |
| `sale "<details>"` | Forces the sale box with Ali's details (discount, code, end date), even outside a window. |
| `recipes <url,...>` | Ali picked the recipes. The first is the featured recipe; the rest go into the roundup, which is topped up from the site if she gave fewer than six. |
| `tip "<topic>"` | Ali named the tip's topic. The tip is still written through the lens and from the sources in `references/tip-lens.md`. |
| `tip approve [<topic>]` | Ali approves the tip that is waiting (the newest, or the one on `<topic>`). Records her final wording, the date and the check. See "The tip bank". |
| `tip decline [<topic>] ["<why>"]` | Ali turns the waiting tip down. Recorded, and never offered again as written. |
| `tips` | Lists the tip bank: each write-up, its status and when it was last used. |
| `help` | Print this table and stop. Unknown args: print it and ask. |

Args combine, e.g. `/kitchen-email 2026-11-29 sale "25% off with code BF25, ends Dec 1"`.

## Phase 1 - ground the run

1. **Send date and season.** `date +%F` for today, then work out the send
   Sunday. Load `references/email-template.md` (the email's shape, the rules
   for each section and Ali's measured email voice) and
   `references/seasonal-calendar.md` (what fits this month, and whether the
   send date is in a sale window).
2. **3x5 facts.** Load `references/3x5-method.md`, then re-read the live
   sales page it links. If the price or contents changed, use the live page
   and flag it in the handback.
3. **Design.** Load `references/kit-layout.md`: the palette, the sizes, and
   the Kit block for each part of the email. Load `references/tip-lens.md`:
   the responsive feeding lens and the sources a tip may rest on.
4. **Voice.** Load the shared writing floor
   (`../kitchen-hooks/references/hook-writing-floor.md`) and the blog voice
   profile (`../kitchen-hooks/references/ttk-voice.md`). The blog voice is
   the baseline. The email voice section of the template adjusts it for
   email.
5. **Kit history.** With the Kit connector:
   - `list_broadcasts` (about 15). Read the links in every **completed**
     broadcast from the last 8 weeks and in every **unsent draft** from the
     last 3 weeks. Those recipes are off the list for this email, and their
     P.S. lines are the angles not to repeat.
   - Read the newest completed one in full with `include: ["content_tree"]`.
     It supplies the frame (header, card, bio, footer) and a voice check. If
     its habits differ from the template file's email voice section, the
     newer email wins.
   - **An unsent draft for this same send date?** Tell Ali and ask once
     whether to build on it or start fresh. She may already have this
     Sunday half-written.
   - **Kit not connected?** Say so in one line, carry on, and deliver the
     email as the preview page plus text in the chat. Skip the repeat check
     and say it was skipped.
6. **Sale check.** If the send date is in a sale window, or Ali passed
   `sale`, the email gets the sale box. In a window with no `sale` details,
   ask Ali once (one question with a "no discount, just feature it" option).
   If no one answers, write the box without discount claims.

## Phase 2 - pick the featured recipe, the roundup and the tip

Read the rules for each in `references/email-template.md` ("Section rules")
before choosing. Candidates come from the live site:

- **The newest posts, with their dates.** With the app password in
  `~/.config/ttk/` (same access as `kitchen-post`):
  `curl -u "$(cat ~/.config/ttk/wp-user):$(tr -d ' ' < ~/.config/ttk/wp-app-password)" "$(cat ~/.config/ttk/wp-url)/wp-json/wp/v2/posts?orderby=date&order=desc&per_page=10&_fields=id,slug,title,link,date"`.
  Without it (the usual case in Cowork): the site's feed,
  `https://thetoddlerkitchen.com/feed/`, lists the newest posts and the day
  each was published. The public wp-json endpoint blocks web fetching, so
  don't rely on it.
- **Seasonal recipes.** With the app password, the same call with
  `search=<ingredient>` for 3-5 seasonal ingredients or holidays from the
  calendar. Without it: the recipe hub
  (`https://thetoddlerkitchen.com/recipes-for-babies-and-toddlers/`), the
  category pages it links, and the site's own search
  (`https://thetoddlerkitchen.com/?s=<term>`).
- **What readers are choosing.** When `kitchen-analytics` has saved a week
  file (`../kitchen-analytics/data/week-site-general-*.json`, the newest), a
  page it marks `spiking` is a strong pick for the roundup, or for the
  featured recipe when there is no new post, as long as it fits the season.
  Say so in the handback.

Then choose, in this order:

1. **The featured recipe**: Ali's pick if she gave one; else the newest
   post from the last 14 days that is not off the list; else the best
   seasonal fit. Note whether it is new, because the label depends on it.
2. **The roundup**: two or three groups of three for the season, mixed meal
   types, none of them the featured recipe or off the list. Other new
   posts from the last 14 days belong here. Two groups in a sale week.
3. **The tip**: one idea tied to the featured recipe or the season, or
   Ali's topic, chosen with `references/tip-lens.md`.
   - **The bank first.** An approved write-up on this topic that has not
     been in an email for 26 weeks is used as it stands, with no new
     approval. A declined one is never used.
   - **Her own posts next** (the site's search, the categories): open them.
     Where she has covered the topic, her wording wins and the tip is "her
     own writing".
   - **Otherwise curate it** from the sources in the lens file. Open each
     page this run and build the check as you write: one row per statement,
     with the passage that supports it. A statement with no passage is cut.
     If the topic cannot be supported, change the topic.

**Open every chosen post** before writing about it. That confirms the link
works and gives you the facts (time, freezer notes, what kids can do,
iron), the lists to draw the featured recipe's three items from, and the
featured image (`og:image`). A recipe you haven't opened doesn't go in the
email.

## Phase 3 - write the email

Follow `references/email-template.md`: 3 subject options, preview text,
greeting, the marked intro draft, the featured recipe, the sale box (if
any), the seasonal favourites, the marked tip draft, the sign-off, the P.S.
box. Notes on the parts that take judgment:

- **The intro is a starting point.** Ali rewrites it, so keep it to two or
  three sentences, clearly marked, and never invent stories about her
  family. It previews; the sections below must not repeat it.
- **The featured blurb sells the usefulness, not just the food.** Answer
  "why would a tired parent click this on Sunday": it freezes, it's one
  pan, little hands can manage it, it covers lunchboxes all week.
- **Group headings help a parent choose.** By time, by moment of the day,
  by who can help. The notes do the selling in 3-8 words each.
- **The tip is one idea.** If it needs a fourth bullet, it is two tips.
- **The P.S. rotates.** It's a 3x5 call to action every week, so vary the
  angle (the 5pm scramble, one meal for everyone, short bursts instead of a
  prep marathon, the season) and don't repeat one from the last few emails.
- **3x5 claims stay inside the sales page.** Relief and time, yes.
  Promises that kids will eat, picky eating "fixed", "risk-free": never.
  The product file lists what's off-limits and why.

## Phase 4 - check, preview, then save the draft

Run this checklist once on the finished email. Fix what fails, re-check
once, then stop:

- **Writing-floor gates**: save the email text to a file and run the four
  grep gates from the writing floor (food negativity, parent shaming,
  clinical overreach, hype), pointed at that file instead of `hooks.md`.
  All return 0, or each hit has a written reason. The tip gets a second
  read against the clinical-overreach gate by eye.
- **Voice**: Canadian spellings (flavour, favourite, colour), spaced hyphens
  and no em dashes (`grep -c "$(printf '\342\200\224')" <file>` returns 0),
  and emoji only where the template allows: the start of the subject and
  the start of the two fun headings.
- **Links**: every recipe URL was opened this run, and the P.S. links to the
  live 3x5 sales page. Links are plain, with no tracking tags added by
  hand: Kit tags every email link itself when its setting is on
  (`../kitchen-analytics/references/tracking.md`, "The link standard").
- **Once each**: no recipe appears twice, and none is off the list.
- **Season**: the featured recipe and each group have a one-line reason
  they fit this send date, and nothing is on the calendar's "hold back"
  list for this month.
- **The tip**: it reads through the responsive feeding lens (nothing on
  the "never" list in `tip-lens.md`). Its check is complete: every
  statement has a row with its source, link, supporting passage, the page's
  date and today's date. Then read each statement against its passage once
  more, as a sceptic: does the passage say this, and no more? Cut or soften
  anything that goes further than its source.
- **Sale**: no discount, code or deadline unless Ali supplied it.
- **Hierarchy**: one large image (the featured recipe's), one teal button,
  one pink button (two in a sale week), and no other buttons.
- **Brand**: every colour in the tree is from the palette in
  `kit-layout.md`, no white text sits on teal or pink, and the footer with
  the unsubscribe link is intact.
- **Length**: within the budget in the template, part by part.

Then:

1. **Preview.** Write the email's content as JSON in the shape the comment
   at the top of `references/email-preview.html` describes, then fill the
   page with the suite's fill script (found as in "Finding shared files"):

   ```bash
   python3 <kitchen folder>/scripts/fill_page.py <this folder>/references/email-preview.html \
     <email.json> --slot email-data --out <working folder>/sunday-email-preview.html
   ```

   It checks the JSON, writes every `<` as `\u003c` and changes nothing but
   the data slot. With no code tool, copy the file and replace only the
   JSON line in the slot by hand, with the same escape. Links must start
   with `https://`. The design is fixed in that file; never restyle it at
   run time. Publish it
   as a page titled "Sunday email preview", updating this account's
   existing page of that name when there is one. The page shows the three
   subject options, the preview text, the tip check with its status, and
   what to confirm, above the email itself. Photos show when the site's image address is on the allowed
   list (Settings, Capabilities); otherwise each shows as a labelled box,
   and the handback says so. In Claude Code, send the filled file to the
   user instead.
2. **Kit draft.** Build the `content_tree` as `kit-layout.md` describes
   (her latest sent email's header, card, bio and footer around this
   week's blocks), validate it against `get_broadcast_schema` for template
   3823624, and call `create_broadcast` with the subject, preview text,
   `email_template_id` 3823624, the tree and the latest email's `theme`.
   Leave `subscriber_filter` and `public` unset. `create_broadcast` only
   ever makes a draft, so don't call any other tool to "finish" it. If Kit
   rejects a block, use that block's fallback in `kit-layout.md` and say
   which one. If Kit rejects the tree, tell Ali and keep the preview page
   as the deliverable rather than switching silently.

## The tip bank

Every tip is kept as a record, so Ali approves a curated write-up once and
it can be trusted afterwards. The record format, the statuses and the
check are in `references/tip-lens.md` ("The check" and "Approval").

- **Where.** `data/tip-<topic-slug>-<YYYY-MM-DD>-<HHMMSS>.md`, then a copy in
  the evidence home's `kitchen-email` sub-folder (create-only, as
  `../kitchen-evidence/references/evidence-home.md` describes; not
  reachable: "saved locally only"). A change of status is a new dated file;
  the newest file for a topic is its current state. Pull the newest before
  reading, as that file describes.
- **Statuses.** `waiting for Ali` (curated, not yet approved), `approved by
  Ali on <date>`, `Ali's own writing` (needs no approval), `declined on
  <date>`.
- **In the email.** A waiting tip carries a bold `[TIP DRAFT - Ali to
  approve]` line above it in the Kit draft. An approved tip, or one in her
  own writing, carries no label.
- **`tip approve`.** Find the waiting record. With Kit connected, read the
  tip as it now stands in the draft: if Ali changed the wording there, her
  wording is what gets approved, and the rows of the check that no longer
  match a statement are marked "changed by Ali". Write the new record with
  the status, the date and the final wording, upload it, and say in one
  line what was approved. Never approve on anyone's behalf: the command
  must come from Ali or from Brandon saying she approved it, and the
  record says which.
- **`tip decline`.** Write the record with the status and her reason.
- **Reuse.** An approved write-up is reused unchanged. Any rewording
  beyond the heading makes a new write-up, which waits again.
- **The email record.** Each run also saves
  `data/email-<send date>-<YYYY-MM-DD>-<HHMMSS>.md`: the send date, the
  subject used, the featured recipe, the groups and their links, the tip's
  topic and status, the P.S. angle and the Kit draft link. It lets the
  next run avoid repeats when Kit is not connected, and lets
  `kitchen-analytics` show the email beside the week's numbers.

## Hand back

One short message:

- The Kit draft link (`confirm_url`), or "Kit wasn't connected, so the
  email is in the preview", and the preview page link.
- The send date; the featured recipe and why it leads (new on which day,
  Ali's pick, or the seasonal fit); the groups in one line each.
- The tip: its topic and its status. Waiting: say that it needs Ali's
  approval, that the check is on the preview page, and that
  `/kitchen-email tip approve` records it. Approved earlier: the date. Her
  own writing: the post.
- The 3 subject options, with the one used marked.
- Anything to confirm: sale details, a 3x5 page change, an unsent draft
  that already existed, a skipped repeat check, a block that used its
  fallback, a voice habit that changed.
- A reminder that the intro is hers to rewrite, a waiting tip is hers to
  approve, and Kit only sends when she schedules it.

Before handing back, save the email record and the tip record ("The tip
bank"), then rebuild the home page (`/kitchen home`, in
`../kitchen/SKILL.md`) so the run appears in Recent runs, and end with its
link.
