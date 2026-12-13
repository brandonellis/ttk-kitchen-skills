# Metrics - what each number means, what is usual, and what to do about it

Loaded by `kitchen-analytics` in every mode that writes a brief. Outside
figures were checked on 2026-11-29 and carry their source and how far to
trust it. Every threshold lives in `rules.json`, and only there; when a
number here and a number there disagree, `rules.json` is what the script
uses, so change both together.

## Three goals, three lead numbers

The site earns in two ways: ads on every visit, and one product sold to
people who mostly arrive through the email list. So the path is:

```
visits  ->  sign-ups  ->  confirmed subscribers  ->  sales page  ->  sales
   \________________ ad revenue on every visit ________________/
```

| Goal | Lead number | Why this one |
|---|---|---|
| More people reading | Site views, read as "top pages" and "everything else" | The base under the spikes is what lasts. |
| A bigger audience we can reach again | New confirmed subscribers a week, and sign-ups per 1,000 views | The list is the only audience the site owns. The rate shows whether visits turn into list. |
| More sales | Sales over four weeks, with the path to them | Too few sales a week to read one week alone. |

One joining number for the monthly review: **total revenue per 1,000
visits** (ads plus product). It rises when any step of the path improves.
No published source agrees on a single lead number for a site like this;
this choice is ours. The script writes it as
`four_weeks.revenue_per_1000_visits`: ad revenue plus product revenue, over
sessions, times 1,000, counting only the weeks that have both an ad amount
and a product revenue figure, for the last four weeks and the four before.
It says how many weeks it counted and shows the ad part and the product
part apart. With ad revenue for one week only, it is a one-week number and
is read as one.

## The account is its own baseline

Every number is read against the site's own recent weeks first. Outside
benchmarks come second, as context, with their weakness stated. A benchmark
never grades the site, and a number inside its usual range needs no
explanation: "nothing unusual this week" is a complete finding.

## The numbers

| Number | How it is worked out | Read against | Outside figure, and how far to trust it |
|---|---|---|---|
| Site views | Views in the week | The median of the 8 weeks before | None that fits a small recipe site. |
| Views outside the top pages | Site views less the pages in the top-pages table | The same | None. This is the site's steady base. |
| Share from the top page | The top page's views over site views | 25 percent or more is flagged | None. A site that leans on one page moves with that page. |
| Visits by channel | Sessions by channel group, AI assistants apart | Each channel's own 8 weeks | AI assistants send about 1 percent of visits or less across sites (several studies, 2025 to 2026; none on recipe sites). |
| Social reach, by platform | Views or impressions, accounts reached and new followers for the week, from each connected platform | That platform's own 8 weeks before | None that transfers between accounts. Reach is how far the content travelled; visits and sign-ups from the platform are what it brought home. |
| New subscribers | Kit, by week | The 8 weeks before, with the small-count rule | None. |
| Sign-ups per 1,000 views | New subscribers over site views, times 1,000 | The 8 weeks before | Weak. Vendors report per form display, not per visit: pop-ups about 2 to 5 percent of displays, forms set in the page about 1.3 percent (Omnisend and others, 2025). A site-wide rate is lower than either. |
| Sign-ups that confirm | Confirmed over started, with its likely range | The rest of the sources or forms | Weak. No published benchmark; forum-level sources say 65 to 90 percent. |
| No source recorded | Sign-ups with no source over all sign-ups | A quarter or more is flagged | None. It is a tracking gap, not a result. |
| Email click rate | Clicks over recipients, per email | The median of the 8 emails before | Fair. Bloggers' newsletters averaged 3.0 percent clicks and 0.16 percent unsubscribes, December 2024 to November 2025 (MailerLite, mailerlite.com/blog/compare-your-email-performance-metrics-industry-benchmarks). |
| Email open rate | Shown, never judged | - | Inflated for everyone: Apple Mail opens most mail by itself (Litmus, litmus.com/email-client-market-share). |
| Sales and revenue | Kit purchases, summed over 4 weeks (`sales.sales`, `sales.revenue`) | The 4 weeks before (`four_weeks.sales`, `four_weeks.revenue`) | None worth quoting. The "1 to 3 percent of cold visitors, 3 to 8 percent of subscribers" ranges that circulate have no dataset behind them. |
| Product revenue per 1,000 views | Product revenue over site views for the last 4 weeks, times 1,000 (`sales.revenue_per_1000_views`) | Shown, not judged | None. |
| Ad revenue per 1,000 visits (session RPM) | Ad revenue over sessions, times 1,000, over the weeks among the last four that have an ad amount (`sales.session_rpm`; `sales.ad_weeks` says how many weeks) | The same weeks last year, when the history exists (`four_weeks.ad_revenue.year_ago`) | Weak. Ad networks publish no averages. Firm: this number drops 40 to 60 percent every January and July and peaks from late November into December (Mediavine help centre), so never judge it month over month. |
| Total revenue per 1,000 visits | Ad revenue plus product revenue, over sessions, times 1,000, for the weeks that have both (`four_weeks.revenue_per_1000_visits`) | Four weeks against the four before | None. |

## Reading rules

- **Usual is a median, and the band around it is wide on purpose.** A week
  is "above" or "below usual" only outside the noise band: 15 percent of
  usual, or twice the square root of usual, whichever is larger. A count of
  about 10 a week moves by 60 percent from luck alone, and a count of 100
  by 20 percent. The trailing median and the 15 percent are our choice: no
  source prescribes a baseline for a business this size. The idea is the
  process-behaviour chart: explain signals, leave the wobble alone.
- **Small counts are read as four-week sums**, never as one week against the
  last. **No percentage on a small usual:** when the usual level is under
  30, the script gives the read and leaves the percentage empty, because
  "down 60 percent" on a usual of 20 is twelve people and mostly luck.
- **Every share comes with its range.** 14 of 36 is "39 percent, likely
  between 25 and 55", which cannot rank one form above another. Under 30
  sign-ups a source or form reads "too few to call", by rule and not by
  mood.
- **Seasonal things are read against last year**: ad revenue, seasonal
  posts, Pinterest. The script does this for the weekly numbers when the
  tables hold 56 weeks: each `four_weeks` entry gains `year_ago`, the same
  four weeks 52 weeks earlier. With less history there is no `year_ago`,
  and the brief says so. **For search against last year, compare clicks
  only.** Search Console logged impressions wrongly from 13 May 2025 to
  27 April 2026, which also throws off click rate and average position for
  that period; clicks were not affected (Google, "Data anomalies in Search
  Console", support.google.com/webmasters/answer/6211453, read 2026-12-13).
  Until May 2027 any year-ago window touches those dates. Impressions and
  position are safe to compare between two periods that both fall after
  27 April 2026.
- **No test without the traffic for it.** On a site of this size only large
  differences can be confirmed: a form change that lifts sign-ups from 2 to
  3 percent of visitors needs about 3,100 views on each version. Smaller
  lifts cannot be shown in any reasonable time, so say "we changed it; it
  cannot be proved either way" and move on.
- **Unknown stays unknown.** When the cause of a change is not in the data,
  the brief says "we do not know yet" and what would tell us. An invented
  reason is worse than none.

## From a finding to a decision

A brief ends in at most three decisions. Each names what to do, the number
behind it with its grade, the kitchen command that does it, and the number
expected to move. Use these pairings; they are where the research and the
suite meet.

| When the numbers show | Propose | Because |
|---|---|---|
| A page **spiking** (at least twice its usual and 100 views over it; for a page first listed in the newest two weeks, twice the usual of the other top pages) | This week: put the best-fitting sign-up form in the first third of that page, link it to two related recipes, feature it in Sunday's email, and make pins for it (`/kitchen pins <post-url>`). | A spike fades fast. A reel collects most of its views in about three days; a pin peaks in its third or fourth week and then trails. What a spike leaves behind is subscribers. |
| A page **cooling** (under half its peak, within four weeks of the spike) | Nothing. Compare it with its level before the spike, not with the spike. | It is returning to usual. After four weeks the page is read on its trend again, with the spike set aside. |
| A reel or pin **far above the account's usual** | Within the week: check that its link is tagged and its post carries a sign-up form, then make the follow-up while people are looking (`/kitchen instagram shoot <media>` or `/kitchen pins <post-url>`), and hand the piece to `/kitchen teardown` so the pattern is kept. | Reach is rented. The follow-up and the sign-up are what stay. |
| A platform's reach up, **visits from it flat** | Check the link: the bio link, the comment automation's link, the pin's destination. | Reach with no way through to the site cannot show up as visits or sign-ups. |
| A platform **not connected** | Say what it would add, once, and leave it. `/kitchen setup` shows how to switch it on. | A missing platform is a gap in the picture, not a zero. |
| A page **slipping**, confirmed by a second sign (search clicks down against the same weeks last year; or, comparing the last 28 days with the 28 before, more than five places lost) | Put it on the refresh list for Ali and Brandon, with both signs, and with the searches the page still earns clicks for, so a refresh protects those sections and changes one thing at a time. No command rewrites a live post: `/kitchen post update <slug>` builds an update package only when Brandon asks and a shoot of that recipe exists. For a seasonal post, four to eight weeks before its season. | Published thresholds agree on "down 20 percent or more and not coming back". One sign is a reason to look; two is a reason to act (Animalz, animalz.co/blog/content-refresh). |
| Search **impressions steady, clicks falling, position steady** | Leave the post. Note it. | The results page changed, most often an AI answer above it. The click rate on a first-place result is 58 percent lower where an AI Overview shows (Ahrefs, ahrefs.com/blog/ai-overviews-reduce-clicks-update, 2026-02-04). |
| A **steady top page** | Do not touch the recipe. Add or move a sign-up form at most. | Operators agree: leave what ranks alone. |
| **Busy page, few sign-ups** | Move the best-fitting free download's form into the first third of the page, and link to a page that signs people up well. | The visits are already there. |
| A page that **signs people up well** with few views | Send it visits: pins, links from busy pages, a slot in the email. | The offer works; it needs readers. |
| **Sign-ups per 1,000 views** down over four weeks while views hold | Check which pages lost sign-ups, and whether the forms still load. | The list is leaking at the form, not at the door. |
| **Confirm share low** (under 65 percent, with 30 or more sign-ups; the script flags it) | Rework the confirmation step: the email says exactly what they get, arrives at once, and the page after sign-up says to check the inbox. Find what the "no source" route does differently. | Half-confirmed sign-ups are people who wanted the download and never joined. The tactics have no measured lift behind them; grade this Inferred. |
| **No source** on a quarter or more of sign-ups | `/kitchen analytics tracking`, then the fix it names. | Nobody can back the best source until it has a name. |
| **Organic search** below usual | `/kitchen analytics pages`: clicks by page against last year. | Find the pages before guessing the cause. |
| **Pinterest** below usual | `/kitchen pins next`. | Fresh pins are what Pinterest distributes. Seasonal pins go up four to six weeks ahead (Pinterest Creators, 2025-08-27). |
| **Email** click rate under its usual (the script writes a usual only with four or more earlier emails; with fewer, say "too early to tell") | Read which links were clicked; lead the next email with that kind of recipe. | Clicks are the honest email number. |
| **Sales-page visits** low | More doors to the sales page: the email's P.S., a line on dinner recipes. | No visits, no sales, whatever the page says. |
| Sales-page visits steady, **sales absent** | With under 30 visits a week, say "too few to call". Over more, look at the page and the buy button, then `tracking`. | The path past the sales page is the least measured part. |
| An idea with a **publish-by date** inside three weeks | Make it now: `/kitchen full <photos>`. | Search and Pinterest both need lead time. |
| **Nothing outside usual** | Say so. One small upkeep task at most. | A review that always finds a crisis stops being read. |

Never propose a change to a recipe's ingredients or to nutrition wording on
the strength of traffic. That is Alison's call as the dietitian.

## The monthly review adds

`month` runs the script on 56 weeks of the weekly tables and saves a month
file. From its `four_weeks`:

- Views, sign-ups, sales, revenue and ad revenue for the last four weeks
  against the four before and against the same four weeks a year earlier
  (`year_ago`, `year_ago_change_pct`), when the history exists. These are
  four-week blocks, not calendar months; say "the four weeks to <date>".
- Total revenue per 1,000 visits (`revenue_per_1000_visits`), with ads and
  product shown apart and the number of weeks counted.

From the connected tools and the suite's own files, quoted with their
windows and not worked out by the script:

- The refresh list: slipping pages with their second sign.
- Search queries in reach: positions 11 to 30 with real impressions, where
  a better title or a refresh can win the click.
- The next 8 to 12 weeks of the seasonal calendar
  (`../../kitchen-email/references/seasonal-calendar.md`), against what is
  already published.
- Last month's decisions: done or not, and whether the number moved.
