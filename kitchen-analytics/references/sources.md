# Sources - where each number comes from

Loaded by `kitchen-analytics` in every mode.

**The numbers come from the platforms connected on Ali's account**: the
same connections that fed the analytics dashboard this skill grew out of.
Google Analytics for the site, Kit for the list and sales, the social
platforms for reach and for what people watch, and the table Ali keeps her
ideas in. The skill reads them through whatever connector the chat has
switched on, and names no single vendor: "the connected platform" means the
tool that is there.

Three rules follow from that:

- **A connected platform is the source, every time.** Its numbers are
  graded Measured (own accounts) or Public (anyone's content), and listed
  as "connected".
- **Never ask Ali to export, download or screenshot anything.** When a
  platform is not connected in this chat, say so, list it as "missing" with
  what it would add, and build the review from the rest. `/kitchen setup`
  shows what is switched on. If Ali offers a number herself, use it and
  list its source as "supplied" (`snapshot.md`).
- **One number has no connection anywhere: ad revenue.** The ad network
  offers no connector and no public reporting (checked 2026-11-29). Ask
  once for the week's total and move on if there is no answer. Each amount
  she gives is carried forward from one week file to the next (`tables.md`,
  `ads.csv`), so she is never asked for the same week twice.

Everything here is **read-only**. Some connectors also carry tools that
write (Kit and the ideas table both do). This skill never calls one. If a
read seems to need a write tool, stop and say so.

Facts about named tools below were checked on 2026-11-29 and carry their
source. When the live tool disagrees, the live tool wins and the handback
says so.

## Site traffic (Google Analytics)

Through the connected Google Analytics tool, by week, for the newest 13
complete weeks:

- views and sessions for the site, and views of the home page (path `/`);
- views by page path and page title, top 25 a week;
- sessions by channel group (below);
- sessions by `utm_source`, `utm_medium`, `utm_campaign` and `utm_content`
  (the tagged links in `tracking.md`);
- key events by name, when any exist (`tracking.md` lists the ones to look
  for).

Limits to say out loud when they apply:

- Today and yesterday are still settling. Use complete weeks only.
- A report can be thresholded, sampled, or have small rows folded into
  "(other)". The tool says so in its reply; repeat it in the brief.
- Analytics counts only visitors who accepted analytics cookies where a
  consent banner asks. Site totals are a floor, not a census.

### Channel names

Use Google Analytics' default channel group, with two changes.

**AI assistants are their own row.** Google added an "AI Assistant" channel
in May 2026, but it splits one referrer across three channels and misses
some assistants (Search Engine Journal, 2026-07-15). So build the row from
the session source: every source that names an assistant (chatgpt.com,
openai.com, perplexity, gemini.google.com, copilot.microsoft.com,
claude.ai, and the like) goes under "AI assistants", whatever its medium.

**Pinterest is its own row**, apart from other social, because it is a
search engine for this audience: every session whose source is `pinterest`
in any letter case, whatever its medium.

Rows to expect: Organic search, Pinterest, Organic social, Email, Direct,
Referral, AI assistants, Other.

Two limits worth one line in any brief that discusses search:

- Clicks from Google's AI Overviews and AI Mode are counted inside Organic
  search. Nothing separates them in Google Analytics.
- Visits from apps and in-app browsers often arrive with no source and are
  counted as Direct. A rise in Direct after a reel is usually that reel.

## Search queries (Search Console)

Through the connected Search Console tool: clicks, impressions, click rate
and average position by query and by page, for the newest 28 days against
the 28 days before, and against the same 28 days a year ago when the
history exists. Used by `pages` and `month`.

Compare clicks only when one side of a comparison falls between 13 May
2025 and 27 April 2026: impressions, click rate and position were logged
wrongly for those dates (`metrics.md`, "Reading rules").

Limits: the newest two or three days are incomplete; rare queries are
withheld, so query rows never add up to the page total; the report of
impressions inside Google's AI answers (in Search Console since June 2026)
shows impressions only, not clicks
(developers.google.com/search/blog/2026/06/gen-ai-performance-reports).

## The email list and sales (Kit)

Through the Kit connector on Ali's account. The read tools this skill uses,
by the names in Kit's tools article (help.kit.com, article 15072804):

| Need | Tool | Note |
|---|---|---|
| New subscribers, unsubscribes and list size by week | `get_growth_stats` | One call per week range. Times are in the account's sending time zone, not UTC. |
| Where sign-ups came from | `filter_subscribers` or `list_subscribers` with attribution included | Each subscriber carries a referrer, the five UTM fields and a source type and name. **Count them per source in the session and keep only the counts.** |
| Sign-ups per form | `list_subscribers_for_form`, `list_landing_pages` | Counts only. |
| Emails sent | `list_broadcasts`, `get_stats_for_a_list_of_broadcasts`, `get_link_clicks_for_a_broadcast` | Recipients, opens, clicks, unsubscribes, and which links were clicked. |
| Sales | `list_products`, `list_purchases` | The count and amount of each sale. A purchase carries no source (`tracking.md`). |

Three facts that shape what the numbers mean:

- **Attribution is recorded only when someone signs up on a Kit form or
  landing page.** Subscribers added through the API, an import or the
  Creator Network have none (help.kit.com, checked 2026-11-29). So a large
  "no source recorded" row usually means another tool is collecting the
  email and passing it to Kit: a recipe-saving or pop-up plugin, a
  comment-to-message tool, a quiz. `tracking` works out which.
- **`started` and `confirmed` differ** because the list uses a confirmation
  email. Confirmed is the list; started is the interest.
- **Opens are inflated.** Apple Mail opens most email on its own, so the
  open rate reads high for everyone. Read clicks.

## Social platforms

Through each platform connected on the account. This skill reads the
**account's week**: how far the content travelled and whether the audience
grew. Which single reel or pin worked, and why, stays with
`kitchen-evidence` (`../../kitchen-evidence/references/platforms/`); read
its newest results brief and snapshot before pulling anything twice.

By week, for the newest 13 complete weeks, as far back as each platform
gives:

| Platform | Numbers for the week | The week's top piece | Limits |
|---|---|---|---|
| Instagram | Views, accounts reached, new followers, pieces posted | The reel or post with the most views | Since April 2025 the count is "views"; older "plays" and "impressions" are not the same number. Follows and link taps are reported for the account, not per reel. |
| Pinterest | Impressions, clicks to the site (outbound clicks), saves, pins posted | The pin with the most clicks to the site | Pinterest keeps 90 days of history. |
| YouTube | Views, new subscribers, videos posted, with Shorts and long videos apart | The video with the most views | Only when the account has a channel. |
| TikTok | Views, new followers, videos posted | The video with the most views | Only when connected. |

They go in `social.csv` (`tables.md`), one row per platform, number and
week. A platform that is not connected is added to the saved file as
`"state": "missing"` with a one-line note; it is never shown as zeros.

Two numbers join the platforms to the site, and they are this skill's own:

- **Visits that arrived from each platform**, from Google Analytics. Reach
  that sends no visits is still worth having; it is a different result.
- **Sign-ups each platform produced**, from Kit's attribution, including
  the comment-to-message tool counted under its own name.

## The ideas list

Through the connector to the table Ali keeps it in (Airtable; its own
connector reads bases, tables and records). Read only the idea name, its
status and the date added. With no connection, `ideas` scores a list given
in the chat.

## Demand outside the account (for `ideas`)

Each reading comes from the connected platform when there is one. Only
when there is not, read the platform's public page with the tool ladder in
`../../kitchen-evidence/references/platforms/pinterest.md` ("Tool ladder").
All of these are graded Public.

| Signal | Where | What it is, and is not |
|---|---|---|
| Google search interest | Google Trends | A 0 to 100 index of interest over time, relative to the peak of the terms compared. Not a count of searches. Always compare against one shared anchor term, at most five terms at a time, so readings from different runs line up. |
| Seasonality | The same chart, over 5 years | Whether there is a yearly peak, and when last year's peak fell. |
| Pinterest interest | Pinterest Trends | The same kind of index, on Pinterest. Blank for terms too small to track. |
| Video appetite | YouTube, the top results for the term | Typical views (the median, not the best) of the top Shorts and of the top long videos. Shows which format people watch for this idea. |
| TikTok appetite | TikTok, when connected | The same, for TikTok. Left empty when not connected. |
| Own proof | The Instagram numbers above; the week file's pages | The closest reel's views against the account's typical reel, and any page on the same theme with its weekly views. |

A reading that cannot be taken is reported as "no reading", never
estimated, and never worded as a finding such as "too few searches". An
idea with no reading at all is "Not scored" (`idea-scoring.md`).

## What is not available anywhere, so nobody goes looking

- Which visit led to a given sale (`tracking.md`).
- Follows or link taps caused by one reel.
- Pinterest numbers older than 90 days.
- Clicks from Google's AI answers, apart from other search clicks.
- Ad revenue, except as a total Ali reads off the ad dashboard.
