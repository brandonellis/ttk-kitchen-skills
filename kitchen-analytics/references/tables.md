# The derived tables - what the script reads

Loaded by `kitchen-analytics` in `week`, `month`, `pages` and `funnel`
modes. Every number the skill reports first lands in one of these small
tables, so the arithmetic is done by `scripts/analyze.py` and can be checked
by hand.

**These tables are derived aggregates, never raw exports (H10).** One row
is a week, a page, a source or a form. No row is a person. Subscriber-level
data (emails, names, one subscriber's referrer) is counted in the session
and never written to any file.

Write the tables as CSV files into a working folder outside the skill (the
session's scratch folder), one file per table, named as below. Pass that
folder to the script. Only the snapshot the script writes is kept in
`data/` and the evidence home.

Every table is filled from a connected platform (`sources.md`). Every
table is optional: one that cannot be filled, because its platform is not
connected in this chat, is left out; the script names it under
`inputs.missing` and leaves its part of the snapshot empty. Never write a
row of guesses to make a table exist.

## Weeks

A week runs Sunday to Saturday, named by its Sunday (`week_start`,
`YYYY-MM-DD`). Only complete weeks go in. Pull the newest 13 complete weeks
when the source allows it: 8 weeks make the baseline, and 13 show a season.

## The tables

| File | Columns | One row is | Comes from |
|---|---|---|---|
| `site-weeks.csv` | `week_start, site_views, homepage_views, sessions` | a week | Google Analytics: views and sessions by week; views of the path `/` |
| `top-pages.csv` | `week_start, path, title, views` | a page in a week | Google Analytics: views by page path and week. **Pull the top 25 pages for every week**, not the top 9: a page that falls out of a short list looks like it vanished. |
| `channels.csv` | `week_start, channel, sessions` | a channel in a week | Google Analytics: sessions by channel group and week. Use the channel names in `sources.md`, with AI assistants as their own row. |
| `social.csv` | `week_start, platform, metric, value` | one number for one platform in a week | Each connected social platform: views, accounts reached, new followers, clicks to the site, and so on (`sources.md`, "Social platforms"). Use the same wording for a metric every week. |
| `subscribers.csv` | `week_start, new_subscribers, unsubscribes, total_subscribers` | a week | Kit growth numbers by week |
| `signup-sources.csv` | `channel, started, confirmed` | a source of sign-ups over the window | Kit sign-up attribution, counted per source. `started` is everyone who filled in a form; `confirmed` is those who clicked the confirmation email. |
| `forms.csv` | `form, started, confirmed` | a Kit form or landing page over the window | Kit, per form |
| `page-signups.csv` | `path, signups` | a page over the window | Kit sign-up attribution (the referring page), or Google Analytics form-submit events by page |
| `emails.csv` | `sent, subject, recipients, opens, clicks, unsubscribes` | one email sent | Kit broadcast numbers, newest 8 |
| `sales.csv` | `week_start, sales, revenue` | a week | Kit purchases of the product, by week |
| `ads.csv` | `week_start, ad_revenue, sessions` | a week | the week's total, when Ali gives it in chat (the ad network has no connection) |
| `funnel.csv` | `stage, count` | one step toward a sale, in order | see `tracking.md`. A step that is not measured keeps its row with an empty count. |

The window for `signup-sources`, `forms` and `page-signups` is the same 13
weeks as the weekly tables whenever the source allows. Say the window in the
brief. When Kit only offers its own fixed window (for example "last 90
days"), use it and name it.

Header names are matched loosely (case, spaces and common variants such as
`Views` or `Page path`). On a header the script cannot place, it exits with
the headers it found: fix the header, do not guess a column.

## What the script works out

- **Usual.** The median of the 8 weeks before the newest one. With fewer
  than 4 weeks before it, the read is "too early to tell".
- **The read.** "Above usual" or "below usual" only when the newest week is
  outside the noise band: 15 percent of usual, or twice the square root of
  usual, whichever is larger. Small counts (subscribers, sales) swing a lot
  from luck alone, and this keeps a week of 8 against a usual 7 from being
  called a rise. Everything inside the band is "usual".
- **Top pages and everything else.** Site views split into the pages in
  `top-pages.csv` and the rest, so a spike on one post is visibly separate
  from the steady base under it.
- **Page states.** Spiking (at least twice its usual and 100 views over it),
  cooling (coming back down after a spike), slipping (the last 4 listed
  weeks at least 20 percent under the 4 before, with no spike to explain
  it), rising, new, steady. A page absent from the newest week but listed in
  the 4 before goes under "no longer in the top pages".
- **Social platforms.** Each platform's numbers for the newest week
  against that platform's own 8 weeks before, with the same reads. A
  platform with under 4 earlier weeks reads "too early to tell".
- **Sign-up shares.** Each source and form with its share that confirmed and
  the likely range of that share (a 95 percent Wilson range). Under 30
  sign-ups it reads "too few to call", whatever the percentage says.
- **Four weeks against the four before**, for views, subscribers and sales,
  with the same noise rule.
- **Flags.** Plain sentences for what stands out. They seed the brief; they
  are not the brief.

Every threshold is in `rules.json`. The reasons are in `metrics.md`.

## No Python on the host

Work the same numbers out by hand with the same rules, write the same keys
(`snapshot.md`), and mark the snapshot `"computed": "by hand"` and the brief
`computed without script`.
