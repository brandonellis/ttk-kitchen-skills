# The snapshot - what the skill saves, and what the home page shows

Loaded by `kitchen-analytics` in every mode that saves a file, and by
`/kitchen home` (`../../kitchen/SKILL.md`) when it fills the analytics
views of the home page.

## Three files feed the home page

| File in `data/` (and the evidence home) | Written by | Fills |
|---|---|---|
| `week-site-general-<stamp>.json` | `week` (also `month`, `pages`, `funnel`) | everything under `analytics` except `ideas` and `tracking` |
| `ideas-site-general-<stamp>.json` | `ideas` | `analytics.ideas` |
| `tracking-site-general-<stamp>.json` | `tracking` | `analytics.tracking` |

Each holds a `home` object. `/kitchen home` takes the newest file of each
kind and places its `home` object as shown below. Nothing else is read into
the page, so the page can always be rebuilt from these files.

```json
"analytics": {
  "...": "the `home` object of the newest week file, unchanged",
  "ideas": "the `home` object of the newest ideas file",
  "tracking": "the `home` object of the newest tracking file"
}
```

## The week file

```json
{"kind": "week", "schema": 1, "computed": "script",
 "as_of": "YYYY-MM-DD",
 "inputs": {"found": ["site-weeks", "top-pages"], "missing": ["sales", "ads"]},
 "rules": {"baseline_weeks": 8, "min_baseline_weeks": 4, "noise_pct": 15, "min_starts": 30},
 "four_weeks": {"views": {"last_4": 0, "before_4": 0, "change_pct": 0, "read": "no clear change"}},
 "flags": ["plain sentences from the script"],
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
   "dropped": [{"title": "", "path": "", "last_seen": "YYYY-MM-DD", "last_views": 0}],
   "list": {"total": 0, "new": 0, "unsubs": 0, "window": "",
            "started": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "unattributed_pct": 0,
            "by_source": [{"name": "", "started": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "share_pct": 0, "read": ""}],
            "by_form": [{"name": "", "started": 0, "confirmed": 0, "confirm_pct": 0, "confirm_range": [0, 0], "share_pct": 0, "read": ""}],
            "emails": [{"sent": "YYYY-MM-DD", "subject": "", "recipients": 0, "open_pct": 0, "click_pct": 0, "clicks": 0, "unsubs": 0}],
            "usual_click_pct": 0},
   "sales": {"product": "", "price": "", "currency": "CA$", "weeks_counted": 4, "sales": 0, "revenue": 0,
             "revenue_per_1000_views": 0, "ad_revenue": 0, "session_rpm": 0, "note": "",
             "stages": [{"name": "", "count": 0, "state": "measured", "of_previous_pct": 0, "range": [0, 0], "read": ""}]}
 }}
```

The script writes everything in `home` that is a number. **The skill then
adds the words**, by editing the file it has just written: `built`, `grade`,
`sources`, `headline`, `decisions` (three at most), `shipped`,
`list.window`, in `social`: each platform's `top` piece and `note`, plus an
item with `"state": "missing"` for every platform that is not connected,
and in `sales`: `product`, `price`, `currency` and `note`.

Every key is optional. A key that is missing shows that part's designed
empty state on the page. Values allowed:

- `read`: "above usual", "usual", "below usual", "too early to tell"; for a
  source or form: "above the rest", "below the rest", "in line with the
  rest", "too few to call".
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
 "home": {"scored": "YYYY-MM-DD", "anchor": "",
          "items": [{"rank": 1, "idea": "", "search_term": "", "verdict": "Strong bet", "score": 0,
                     "why": "", "publish_by": "YYYY-MM-DD", "format": "Shorts", "seasonal": false,
                     "signals": [{"name": "Google", "value": ""}],
                     "parts": {"google": 0, "pinterest": 0, "video": 0, "own": 0, "value": 0}}]}}
```

`verdict` is one of: Make now, Strong bet, Worth testing, Late this season,
Next season, Low demand, Already made. The skill adds `anchor` (the term the
Pinterest and Google readings were compared against).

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
  string as `<` when it fills the page.
- Snapshots accumulate. Never overwrite one.
