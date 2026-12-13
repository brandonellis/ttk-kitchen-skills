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

## File names

A table is read from `<name>.csv`. When that file is not there, a dated
copy is read instead: `<name>-<rest>.csv` where `<rest>` starts with a
digit, such as `sales-2026-03-14.csv` (the newest name wins). Every other
file in the folder is ignored and named under `warnings`, so keep working
notes and side tables somewhere else, and give them names that do not start
with a table's name.

## Weeks

A week runs Sunday to Saturday, named by its Sunday (`week_start`,
`YYYY-MM-DD`). Only complete weeks go in. Pull the newest 13 complete weeks
when the source allows it: 8 weeks make the baseline, and 13 show a season.
`month` pulls 56 weeks of the weekly tables, so the last four weeks can sit
beside the same four a year earlier.

The script checks this: a week named by any other day, a table whose newest
week is not the week in play, and a week after `--asof` are each said under
`warnings`. A table that stops before the week in play is left out of that
week's read; it is never shown under the wrong week.

## The tables

| File | Columns | One row is | Comes from |
|---|---|---|---|
| `site-weeks.csv` | `week_start, site_views, homepage_views, sessions` | a week | Google Analytics: views and sessions by week; views of the path `/` |
| `top-pages.csv` | `week_start, path, title, views` | a page in a week | Google Analytics: views by page path and week. **Pull the top 25 pages for every week**, not the top 9: a page that falls out of a short list looks like it vanished. |
| `channels.csv` | `week_start, channel, sessions` | a channel in a week | Google Analytics: sessions by channel group and week. Use the channel names in `sources.md`, with AI assistants as their own row. |
| `social.csv` | `week_start, platform, metric, value` | one number for one platform in a week | Each connected social platform: views, accounts reached, new followers, clicks to the site, and so on (`sources.md`, "Social platforms"). Use the same wording for a metric every week. |
| `subscribers.csv` | `week_start, new_subscribers, unsubscribes, total_subscribers` | a week | Kit growth numbers by week |
| `signup-sources.csv` | `channel, started, confirmed` | a source of sign-ups over the window | Kit sign-up attribution, counted per source. `started` is everyone who filled in a form; `confirmed` is those who clicked the confirmation email. Count both over the same window. |
| `forms.csv` | `form, started, confirmed` | a Kit form or landing page over the window | Kit, per form |
| `page-signups.csv` | `path, signups` | a page over the window | Kit sign-up attribution (the referring page), or Google Analytics form-submit events by page. The address can be written as Kit gives it: the script strips the scheme, host, query and fragment before matching it to a page. |
| `emails.csv` | `sent, subject, recipients, opens, clicks, unsubscribes` | one email sent | Kit broadcast numbers, newest 8 |
| `sales.csv` | `week_start, sales, revenue` | a week | Kit purchases of the product, by week. A week with no sale is a row with 0, not a missing row. |
| `ads.csv` | `week_start, ad_revenue, sessions` | a week that has an amount | The week's total, when Ali gives it in chat (the ad network has no connection), plus every earlier week's `ad_revenue` copied from the newest week file's `home.weeks[]`, so the history carries forward. A week with no amount has no row. |
| `funnel.csv` | `stage, count` | one step toward a sale, in order | see `tracking.md`. A step that is not measured keeps its row with an empty count. |

Some columns can be left out: `homepage_views` and `sessions` in
`site-weeks`; `title` in `top-pages`; `unsubscribes` and
`total_subscribers` in `subscribers`; `confirmed` in `signup-sources` and
`forms`; `subject`, `opens`, `clicks` and `unsubscribes` in `emails`;
`revenue` in `sales`; `sessions` in `ads`. A table without one of them
leaves that part of the snapshot out and says so under `warnings`. It is
never read as zero. Every other column must be there, or the script stops
and names it.

The window for `signup-sources`, `forms` and `page-signups` is the same 13
weeks as the weekly tables whenever the source allows. Say the window in the
brief. When Kit only offers its own fixed window (for example "last 90
days"), use it and name it, and pass `--signup-weeks <N>` to the script
when that is not 13 weeks: the page views are then summed over the same
number of weeks, and the snapshot says which in `pages_window`.

## What the script accepts, and what stops it

- **Headers** are matched loosely (case, spaces and common variants such as
  `Views` or `Page path`). On a header it cannot place, the script exits
  with the headers it found: fix the header, do not guess a column.
- **Dates**: `2026-03-08`, `20260308`, `Mar 8, 2026`, `8 Mar 2026`,
  `2026/03/08`, `03/08/2026`, and a date-time such as
  `2026-03-08T14:00:00Z`, which keeps the day as written.
- **Numbers**: `3,224`, `45%`, `$79`, `CA$79`, `79 CAD`. Not `1.2k`: write
  the number out.
- **Empty cells** (and `-`, `N/A`) mean "not known". A row with no readable
  week or no readable main number is left out and counted under `warnings`.
- **A table that is there but yields no usable row stops the run** (exit 2,
  with the file and the reason). So does an unreadable count in `funnel`.
  Fix the file, or leave it out when the numbers are not there.

## What the script works out

- **Usual.** The median of the 8 weeks before the newest one. With fewer
  than 4 weeks before it, the read is "too early to tell".
- **The read.** "Above usual" or "below usual" only when the newest week is
  outside the noise band: 15 percent of usual, or twice the square root of
  usual, whichever is larger. Small counts (subscribers, sales) swing a lot
  from luck alone, and this keeps a week of 8 against a usual 7 from being
  called a rise. Everything inside the band is "usual".
- **The percentage.** A change against usual, as a whole percentage. When
  the usual level is under 30 the percentage is left empty and only the
  read is given.
- **Top pages and everything else.** Site views split into the pages in
  `top-pages.csv` and the rest, so a spike on one post is visibly separate
  from the steady base under it.
- **Page states**, from the weeks up to the week in play only:
  - *spiking*: at least twice its usual and 100 views over it. A page first
    listed in the newest two weeks has no usual of its own, so it is
    measured against the usual of the other top pages: large by that rule
    it is spiking, otherwise it is *new*.
  - *cooling*: back under half its peak within four weeks of a spike.
  - *slipping* or *rising*: the last 4 listed weeks at least 20 percent
    under, or 25 percent over, the 4 before. Once the four cooling weeks
    are over, a page is read on this trend again, with the spike and its
    cooling weeks set aside, so the trend is not measured against the
    spike.
  - *steady*: none of the above.
  - A page absent from the newest week but listed in the 4 before goes
    under "no longer in the top pages".
- **Sign-ups per page.** Paths are matched after they are tidied (scheme, host, query and fragment stripped). Each page's
  sign-ups per 1,000 views use the views of the same weeks the sign-ups
  cover (`pages_window`). The site rate it is read against is worked out
  over the pages that appear in both tables, so a landing page outside the
  top pages does not move it; such pages are named under `warnings`.
- **Social platforms and channels.** Each number for the week in play
  against its own 8 weeks before, with the same reads. A platform with
  under 4 earlier weeks reads "too early to tell".
- **Sign-up shares.** Each source and form with its share that confirmed and
  the likely range of that share (a 95 percent Wilson range). Under 30
  sign-ups it reads "too few to call", whatever the percentage says. With
  no `confirmed` column, or totals that cannot be a share, the share is
  left out.
- **Four weeks against the four before**, for views, subscribers, sales,
  revenue and ad revenue, with a noise band of the same kind. With 56 weeks
  of history each also gets `year_ago`, the same four weeks 52 weeks
  earlier.
- **Revenue.** Ad revenue per 1,000 visits over the weeks, among the last
  four, that have an ads row (`ad_weeks` says how many). Total revenue per
  1,000 visits, ad plus product over sessions, for the weeks that have
  both, in `four_weeks`.
- **Flags.** Plain sentences for what stands out. They seed the brief; they
  are not the brief.
- **Warnings.** Plain sentences for everything the script left out. They
  are fixed, or they are said in the brief.

Every threshold is in `rules.json`. The reasons are in `metrics.md`.

## No Python on the host

Work the same numbers out by hand with the same rules, write the same keys
(`snapshot.md`), and mark the snapshot `"computed": "by hand"` and the brief
`computed without script`.
