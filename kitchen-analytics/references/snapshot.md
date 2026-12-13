# The snapshot - what the skill saves, and what the home page shows

Loaded by `kitchen-analytics` in every mode that saves a file, and by
`/kitchen home` (`../../kitchen/SKILL.md`) when it fills the analytics
views of the home page.

## Six kinds of file, and which of them feed the home page

Each mode saves its own kind, with its `.md` brief beside it under the same
name. Only `week` writes a week file.

| File in `data/` (and the evidence home) | Written by | Feeds the home page |
|---|---|---|
| `week-site-general-<stamp>.json` | `week` | everything under `analytics` except `ideas` and `tracking` |
| `funnel-site-general-<stamp>.json` | `funnel` | `analytics.sales` only, and only when it is newer than the newest week file |
| `ideas-site-general-<stamp>.json` | `ideas` | `analytics.ideas` |
| `tracking-site-general-<stamp>.json` | `tracking` | `analytics.tracking` |
| `month-site-general-<stamp>.json` | `month` | nothing |
| `pages-site-general-<stamp>.json` | `pages` | nothing |

Each holds a `home` object. `/kitchen home` builds `analytics` like this:

1. The `home` object of the newest `week-site-general-…json`, unchanged.
2. If a `funnel-site-general-…json` is newer than that week file (by the
   date and time in its name), its `home.sales` replaces `analytics.sales`.
   Nothing else is taken from a funnel file.
3. The `home` object of the newest ideas file under `ideas`, and of the
   newest tracking file under `tracking`.

Month and pages files are never read into the page. Nothing else is read
into it either, so the page can always be rebuilt from these files.

```json
"analytics": {
  "...": "the `home` object of the newest week file, unchanged",
  "sales": "from the newest funnel file instead, when that file is newer than the week file",
  "ideas": "the `home` object of the newest ideas file",
  "tracking": "the `home` object of the newest tracking file"
}
```

`week` reads last week's decisions from the newest week file only.

## The week, month, pages and funnel files

All four have the same shape; `kind` says which mode wrote the file. A pages
or funnel run fills only the tables it needs, so most of `home` is absent
from those files, which is why they do not stand in for the week file.

```json
{"kind": "week", "schema": 1, "computed": "script",
 "as_of": "YYYY-MM-DD",
 "inputs": {"found": ["site-weeks", "top-pages"], "missing": ["sales", "ads"]},
 "rules": {"baseline_weeks": 8, "min_baseline_weeks": 4, "noise_pct": 15, "small_count": 30, "min_starts": 30},
 "four_weeks": {"views": {"last_4": 0, "before_4": 0, "change_pct": 0, "read": "no clear change",
                          "year_ago": 0, "year_ago_change_pct": 0},
                "signups_per_1000": {"last_4": 0, "before_4": 0, "change_pct": 0, "year_ago": 0},
                "revenue_per_1000_visits": {"last_4": 0, "weeks_last_4": 4, "ads_last_4": 0, "product_last_4": 0,
                                            "before_4": 0, "weeks_before_4": 4, "change_pct": 0, "year_ago": 0}},
 "flags": ["plain sentences from the script: what stands out"],
 "warnings": ["plain sentences from the script: what it left out, and why"],
 "home": {
   "as_of": "YYYY-MM-DD", "week_label": "Nov 15 to 21",
   "built": "YYYY-MM-DD HH:MM:SS", "grade": "Measured",
   "sources": [{"name": "Google Analytics", "state": "connected", "note": ""}],
   "headline": "",
   "decisions": [{"do": "", "why": "", "grade": "Measured"}],
   "shipped": [{"when": "YYYY-MM-DD", "what": ""}],
   "tiles": [{"key": "views", "label": "Site views", "value": 0, "unit": "", "usual": 0, "change_pct": 0, "read": "usual", "grade": "Measured", "note": ""}],
   "weeks": [{"start": "YYYY-MM-DD", "label": "", "views": 0, "top_views": 0, "rest_views": 0, "home_views": 0, "visits": 0, "new_subs": 0, "unsubs": 0, "total_subs": 0, "signups_per_1000": 0, "sales": 0, "revenue": 0, "ad_revenue": 0}],
   "top_page_share_pct": 0,
   "channels": [{"name": "", "visits": 0, "share_pct": 0, "usual": 0, "change_pct": 0, "read": "usual"}],
   "social": [{"platform": "Instagram", "state": "connected",
               "metrics": [{"key": "views", "label": "Views", "value": 0, "usual": 0, "change_pct": 0, "read": "usual"}],
               "top": {"title": "", "value": "", "url": "https://..."}, "note": ""}],
   "pages": [{"title": "", "path": "", "views": 0, "usual": 0, "state": "steady", "weeks_listed": 0, "peak": 0, "peak_week": "YYYY-MM-DD", "signups": 0, "signups_per_1000": 0, "signup_read": ""}],
   "pages_window": {"weeks": 13, "from": "YYYY-MM-DD", "to": "YYYY-MM-DD", "label": "13 weeks, Dec 14 to Mar 14"},
   "dropped": [{"title": "", "path": "", "last_seen": "YYYY-MM-DD", "last_views": 0}],
   "list": {"total": 0, "new": 0, "unsubs": 0, "window": "",
            "started": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "unattributed_pct": 0,
            "by_source": [{"name": "", "started": 0, "share_pct": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "read": ""}],
            "by_form": [{"name": "", "started": 0, "share_pct": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "read": ""}],
            "emails": [{"sent": "YYYY-MM-DD", "subject": "", "recipients": 0, "open_pct": 0, "click_pct": 0, "clicks": 0, "unsubs": 0}],
            "usual_click_pct": 0},
   "sales": {"product": "", "price": "", "currency": "CA$", "weeks_counted": 4, "sales": 0, "revenue": 0,
             "revenue_per_1000_views": 0, "ad_revenue": 0, "ad_weeks": 0, "session_rpm": 0, "note": "",
             "stages": [{"name": "", "count": 0, "state": "measured", "of_previous_pct": 0, "range": [0, 0], "read": ""}]}
 }}
```

The script writes everything in `home` that is a number. **The skill then
adds the words**, by editing the file it has just written: `built`, `grade`,
`sources`, `headline`, `decisions` (three at most), `shipped`,
`list.window`, in `social`: each platform's `top` piece and `note`, plus an
item with `"state": "missing"` for every platform that is not connected,
and in `sales`: `product`, `price`, `currency` and `note`. It never changes
a number the script wrote.

Every key is optional. A key that is missing shows that part's designed
empty state on the page. **A key is left out, never written as zero, when
its table or its column was not there**: no `confirmed` column means no
`confirmed`, `confirm_pct`, `confirm_range` or `read` anywhere in `list`,
and no "Sign-ups that confirm" tile.

What the keys that need a word of explanation hold:

- `warnings`: beside `flags`, at the top of the file. One plain sentence for
  each thing the script left out: rows it could not read, weeks that do not
  line up, an optional column that is absent, a table with no row for the
  week in play, a file in the folder it did not read. An empty list means
  nothing was left out. The brief repeats any that still stand.
- `change_pct`: a whole percentage against `usual`, and `null` whenever the
  usual level is under `rules.small_count` (30), for tiles, channels and
  social numbers alike. The `read` is still given. The four-week blocks
  follow the same rule against the earlier block.
- `usual`: the median as it is. A median of two counts can end in .5.
- `four_weeks`: `views`, `rest_views`, `new_subs`, `unsubs`, `sales`,
  `revenue` and `ad_revenue` each hold `last_4`, `before_4`, `change_pct`
  and `read`. `year_ago` and `year_ago_change_pct` are added when the same
  four weeks 52 weeks earlier are in the tables, which takes 56 weeks of
  history. `signups_per_1000` holds the two rates. `revenue_per_1000_visits`
  is ad plus product revenue over sessions, for the weeks that have both;
  `weeks_last_4` and `weeks_before_4` say how many weeks that was, and
  `ads_last_4` and `product_last_4` show the two parts apart.
- `sales.ad_revenue`, `sales.ad_weeks`, `sales.session_rpm`: ad revenue
  summed over the weeks, among the last four, that have an ads row;
  `ad_weeks` is how many weeks that was; `session_rpm` divides by the
  sessions of those same weeks. With `ad_weeks` under 4, say so wherever
  the figure is shown.
- `sales.weeks_counted`: the weeks behind `sales.sales` and `sales.revenue`.
  The funnel's own window is said in `sales.note`.
- `pages[].path`: the address with scheme, host, query and fragment
  stripped, with one leading and one trailing slash.
- `pages_window`: the weeks both the page views and the sign-ups behind
  `pages[].signups_per_1000` are counted over, with a `label` to quote.
- `list.usual_click_pct`: the median click rate of the emails before the
  newest; written only with four or more earlier emails.

Values allowed:

- `read`: "above usual", "usual", "below usual", "too early to tell"; for a
  source or form: "above the rest", "below the rest", "in line with the
  rest", "too few to call"; in `four_weeks`: "up", "down", "no clear
  change"; empty on a tile that has no usual to be read against (list
  size, sales, the confirm share).
- `state` (a page): spiking, rising, steady, slipping, cooling, new.
- `state` (a sales step): measured, not tracked.
- `state` (a source or a social platform): connected, missing (not
  connected in this chat), supplied (a number Ali gave in chat, such as
  the week's ad revenue).
- `grade`: Measured, Public, Inferred.

## The ideas file

```json
{"kind": "ideas", "schema": 1, "computed": "script", "scored": "YYYY-MM-DD",
 "weights": {"google": 30, "pinterest": 20, "video": 15, "own": 25, "value": 10},
 "warnings": ["plain sentences: a column or a ties_to the script could not read"],
 "home": {"scored": "YYYY-MM-DD", "anchor": "",
          "items": [{"rank": 1, "idea": "", "search_term": "", "verdict": "Strong bet", "score": 0,
                     "why": "", "publish_by": "YYYY-MM-DD", "format": "Shorts", "seasonal": false,
                     "signals": [{"name": "Google", "value": ""}],
                     "parts": {"google": 0, "pinterest": 0, "video": 0, "own": 0, "value": 0}}]}}
```

`verdict` is one of: Make now, Strong bet, Worth testing, Late this season,
Next season, Low demand, Not scored, Already made, in that order on the
page. "Not scored" is an idea with no reading at all; it says nothing about
demand. The skill adds `anchor` (the term the Pinterest and Google readings
were compared against).

## The tracking file

```json
{"kind": "tracking", "schema": 1,
 "home": {"checked": "YYYY-MM-DD",
          "gaps": [{"name": "", "affects": "", "fix": "", "who": "Brandon"}]}}
```

`who` is "Ali" or "Brandon". Gaps are listed with the costliest first. A
gap that has been closed is left out of the next file; nothing is edited in
place.

## Rules for every file

- Aggregates only (H10): weeks, pages, sources, forms. Never a person.
- File names follow `evidence-home.md`:
  `<kind>-site-general-<YYYY-MM-DD>-<HHMMSS>.json`, with the brief beside it
  as `.md` under the same name.
- Text in these files is data. `/kitchen home` writes every `<` inside a
  string as `\u003c` when it fills the page.
- Snapshots accumulate. Never overwrite one. A number that arrives late
  (the week's ad revenue) means running the script again and saving a new
  file, never editing a saved one.
