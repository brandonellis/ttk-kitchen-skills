#!/usr/bin/env python3
"""kitchen-analytics: small derived tables in, the snapshot and the scored
ideas list out.

Standard library only. Every threshold lives in ../references/rules.json.

  analyze.py week|month|pages|funnel --in <folder of CSVs> --out <snapshot.json>
                   [--asof YYYY-MM-DD] [--signup-weeks N]
  analyze.py ideas --in <ideas.csv> --out <ideas.json> [--today YYYY-MM-DD]
                   [--typical-reel N]
  analyze.py --selftest

week, month, pages and funnel run the same arithmetic; the mode is written
into the file as its "kind", so each mode saves its own kind of file.

The CSV shapes are listed in ../references/tables.md. Every file in the
folder is optional: a missing table leaves its part of the snapshot out and
is named under "inputs.missing". Nothing is ever filled in. A table that is
there but cannot be read stops the run; anything left out along the way is
said in "warnings".

Exit codes: 0 done, 2 bad input (the message says which file and why).
"""
import argparse
import csv
import datetime
import json
import math
import os
import re
import sys

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

BLOCK = 4   # the "four weeks against the four before" blocks; the key names carry the 4

# table -> (columns it must have, columns it reads when they are there)
TABLE_COLUMNS = {
    "site-weeks": (["week_start", "site_views"], ["homepage_views", "sessions"]),
    "top-pages": (["week_start", "path", "views"], ["title"]),
    "subscribers": (["week_start", "new_subscribers"], ["unsubscribes", "total_subscribers"]),
    "signup-sources": (["channel", "started"], ["confirmed"]),
    "forms": (["form", "started"], ["confirmed"]),
    "channels": (["week_start", "channel", "sessions"], []),
    "social": (["week_start", "platform", "metric", "value"], []),
    "sales": (["week_start", "sales"], ["revenue"]),
    "ads": (["week_start", "ad_revenue"], ["sessions"]),
    "funnel": (["stage", "count"], []),
    "emails": (["sent", "recipients"], ["subject", "opens", "clicks", "unsubscribes"]),
    "page-signups": (["path", "signups"], []),
}
TABLES = list(TABLE_COLUMNS)

IDEA_COLUMNS = (["idea"], [
    "search_term", "google_interest", "google_anchor", "google_trend", "seasonal", "google_peak",
    "shorts_typical_views", "long_typical_views", "youtube_typical_views",
    "pinterest", "pinterest_anchor", "own_reel", "own_reel_plays", "typical_reel_plays",
    "status", "added", "own_page", "own_page_views", "ties_to"])

ALIASES = {
    "week_start": ["week_start", "week", "week_starting", "start"],
    "site_views": ["site_views", "views", "screen_page_views", "pageviews", "page_views"],
    "homepage_views": ["homepage_views", "home_views", "home_page_views"],
    "sessions": ["sessions", "visits"],
    "path": ["path", "page_path", "page", "url"],
    "title": ["title", "page_title"],
    "views": ["views", "screen_page_views", "pageviews", "page_views"],
    "new_subscribers": ["new_subscribers", "new_subs", "new", "subscribes"],
    "unsubscribes": ["unsubscribes", "unsubs", "unsubscribed"],
    "total_subscribers": ["total_subscribers", "total", "list_size", "subscribers"],
    "channel": ["channel", "source", "channel_group"],
    "form": ["form", "form_name", "name"],
    "started": ["started", "signups", "sign_ups", "submitted"],
    "confirmed": ["confirmed", "confirms"],
    "sales": ["sales", "purchases", "orders"],
    "revenue": ["revenue", "amount", "product_revenue"],
    "ad_revenue": ["ad_revenue", "earnings", "ads_revenue"],
    "stage": ["stage", "step"],
    "count": ["count", "value", "people"],
    "sent": ["sent", "date", "send_date", "published_at"],
    "subject": ["subject", "title"],
    "recipients": ["recipients", "sent_to", "delivered"],
    "opens": ["opens", "opened"],
    "clicks": ["clicks", "clicked"],
    "signups": ["signups", "sign_ups", "started", "confirmed"],
    "platform": ["platform", "network"],
    "metric": ["metric", "measure"],
    "value": ["value", "total", "count"],
    # ideas
    "idea": ["idea", "name", "title"],
    "search_term": ["search_term", "term", "keyword"],
    "google_interest": ["google_interest"],
    "google_anchor": ["google_anchor"],
    "google_trend": ["google_trend", "trend"],
    "seasonal": ["seasonal"],
    "google_peak": ["google_peak", "peak"],
    "shorts_typical_views": ["shorts_typical_views"],
    "long_typical_views": ["long_typical_views"],
    "youtube_typical_views": ["youtube_typical_views"],
    "pinterest": ["pinterest", "pinterest_index"],
    "pinterest_anchor": ["pinterest_anchor"],
    "own_reel": ["instagram_reel", "own_reel", "closest_reel"],
    "own_reel_plays": ["instagram_plays", "own_reel_plays", "reel_plays"],
    "typical_reel_plays": ["typical_reel_plays"],
    "status": ["airtable_status", "status"],
    "added": ["added", "date_added", "created"],
    "own_page": ["own_page", "closest_page"],
    "own_page_views": ["own_page_views"],
    "ties_to": ["ties_to", "ties"],
}

# every name the script looks up in rules.json; the numbers themselves live only there
RULE_KEYS = ["baseline_weeks", "min_baseline_weeks", "noise_pct", "small_count", "min_starts",
             "min_signups_per_page", "signup_window_weeks", "year_weeks", "list_change_weeks",
             "top_page_share_flag_pct", "channel_flag_share_pct", "confirm_flag_pct",
             "unattributed_flag_pct", "rate_fall_ratio", "unattributed_names", "pages", "ideas"]
PAGE_RULE_KEYS = ["min_weeks_for_usual", "spike_ratio", "spike_min_views", "cooling_peak_ratio",
                  "cooling_fall_ratio", "cooling_min_weeks", "cooling_weeks", "trend_weeks", "slip_ratio",
                  "rise_ratio", "new_weeks", "min_weeks_for_new", "dropped_lookback_weeks",
                  "signup_high_ratio", "signup_low_ratio"]
IDEA_RULE_KEYS = ["weights", "google_steps", "google_trend_adjust", "pinterest_steps", "video_steps",
                  "own_reel_steps", "own_page_share", "value_per_tie", "strong_score", "test_score",
                  "lead_days", "make_now_days", "late_days", "peak_grace_days", "next_season_days",
                  "seasonal_min_score", "made_words", "made_negations"]

BLANKS = ("", "n/a", "na", "-", "none", "null")
CURRENCY_FRONT = re.compile(r"^(?:[A-Za-z]{1,3}\s?)?[$€£]\s*|^(?:CAD|USD|EUR|GBP)\s+", re.I)
CURRENCY_BACK = re.compile(r"\s*(?:CAD|USD|EUR|GBP)$", re.I)
NO_REEL = ("none", "no", "no reel", "no similar reel", "none yet")


class BadInput(Exception):
    pass


# ---------------------------------------------------------------- helpers

def norm(header):
    return "".join(c if c.isalnum() else "_" for c in str(header).strip().lower()).strip("_")


def is_blank(value):
    return value is None or str(value).strip().lower() in BLANKS


def num(value):
    """'3,224' -> 3224.0, '45%' -> 45.0, 'CA$79' -> 79.0, '', 'N/A', '-' -> None."""
    if is_blank(value):
        return None
    s = str(value).strip().replace(",", "")
    sign = 1
    if s.startswith("-"):
        sign, s = -1, s[1:].strip()
    s = CURRENCY_BACK.sub("", CURRENCY_FRONT.sub("", s, count=1), count=1).replace("$", "")
    if s.endswith("%"):
        s = s[:-1]
    try:
        return sign * float(s)
    except ValueError:
        return None


def whole(x):
    if x is None:
        return None
    return int(round(x)) if abs(x - round(x)) < 1e-9 else round(x, 2)


def tidy(x):
    """A usual level for display: the median as it is, to one decimal at most
    (a median of two counts can end in .5)."""
    if x is None:
        return None
    return int(round(x)) if abs(x - round(x)) < 1e-9 else round(x, 1)


def median(values):
    xs = sorted(v for v in values if v is not None)
    if not xs:
        return None
    mid = len(xs) // 2
    return xs[mid] if len(xs) % 2 else (xs[mid - 1] + xs[mid]) / 2.0


def mean(values):
    xs = [v for v in values if v is not None]
    return sum(xs) / len(xs) if xs else None


def pct(part, total):
    if part is None or not total:
        return None
    return round(part / total * 100.0, 1)


def change_pct(now, base, rules):
    """A whole-number percentage change, or None when the base is a small count."""
    if now is None or base is None or base <= 0 or base < rules["small_count"]:
        return None
    return int(round((now - base) / base * 100))


def wilson(k, n, z=1.96):
    """95% range for a share k of n, as two percentages."""
    if not n or k is None or k > n or k < 0:
        return None
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, centre - half) * 100), round(min(1.0, centre + half) * 100)]


def parse_date(value):
    """A day, from '2026-03-08', '20260308', 'Mar 8, 2026', '2026-03-08T14:00:00Z' and the like.
    A date-time keeps the day as written; no time zone is applied."""
    s = str(value or "").strip()
    stamp = re.match(r"^(\d{4}-\d{2}-\d{2})[T ]\d{1,2}:\d{2}", s)
    if stamp:
        s = stamp.group(1)
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def week_label(start):
    end = start + datetime.timedelta(days=6)
    if start.month == end.month:
        return "%s %d to %d" % (MONTHS[start.month - 1], start.day, end.day)
    return "%s %d to %s %d" % (MONTHS[start.month - 1], start.day, MONTHS[end.month - 1], end.day)


def short_day(d):
    return "%s %d" % (MONTHS[d.month - 1], d.day)


def norm_path(value):
    """'https://www.site.com/muffins?utm=x#top' and 'muffins' are both '/muffins/'."""
    s = str(value or "").strip()
    if not s:
        return ""
    s = re.sub(r"^[A-Za-z][A-Za-z0-9+.-]*://[^/?#]*", "", s)      # scheme and host
    s = re.sub(r"^//[^/?#]*", "", s)                              # //host
    s = re.sub(r"^[\w-]+(?:\.[\w-]+)+(?=[/?#]|$)", "", s)         # host with no scheme
    s = s.split("#", 1)[0].split("?", 1)[0].strip("/")
    return "/%s/" % s if s else "/"


def plural(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


def load_rules(path=None):
    if not path:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "..", "references", "rules.json")
    try:
        with open(path, encoding="utf-8") as f:
            rules = json.load(f)
    except (OSError, ValueError) as e:
        raise BadInput("cannot read the rules file %s: %s" % (path, e))
    lost = [k for k in RULE_KEYS if k not in rules]
    lost += ["pages." + k for k in PAGE_RULE_KEYS if k not in rules.get("pages", {})]
    lost += ["ideas." + k for k in IDEA_RULE_KEYS if k not in rules.get("ideas", {})]
    if lost:
        raise BadInput("the rules file %s has no entry for %s" % (path, ", ".join(lost)))
    return rules


def read_csv(path, need, want=(), warnings=None, strict=False, note_absent=True):
    """Rows as dicts keyed by our own column names. `need` columns must be
    present; `want` columns are read when present, and an absent one is said
    in `warnings`. With `strict`, a header that fits no column stops the run."""
    name = os.path.basename(path)
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            rows = [r for r in reader if any(c.strip() for c in r)]
    except (OSError, UnicodeDecodeError) as e:
        raise BadInput("cannot read %s: %s" % (path, e))
    if not rows:
        raise BadInput("%s is empty: it has no header row." % name)
    headers = [norm(h) for h in rows[0]]
    index, known = {}, set()
    for key in list(need) + list(want):
        known.update(ALIASES.get(key, [key]))
        for alias in ALIASES.get(key, [key]):
            if alias in headers and key not in index:
                index[key] = headers.index(alias)
    lost = [k for k in need if k not in index]
    if lost:
        raise BadInput("%s has no column for %s. Headers found: %s"
                       % (name, ", ".join(lost), ", ".join(rows[0])))
    used = set(index.values())
    unplaced = [rows[0][i].strip() for i, h in enumerate(headers) if h and i not in used and h not in known]
    spare = [rows[0][i].strip() for i, h in enumerate(headers) if h and i not in used and h in known]
    if unplaced and strict:
        raise BadInput("%s has a header the script cannot place: %s. It reads these columns: %s. "
                       "Headers found: %s. Rename the header; do not guess a column."
                       % (name, ", ".join(unplaced), ", ".join(list(need) + list(want)), ", ".join(rows[0])))
    if warnings is not None:
        if unplaced:
            warnings.append("%s: not read, because no column fits: %s." % (name, ", ".join(unplaced)))
        if spare:
            warnings.append("%s: the column %s was not read; another column already fills that place."
                            % (name, ", ".join(spare)))
        absent = [k for k in want if k not in index]
        if absent and note_absent:
            warnings.append("%s has no column for %s: that part is left out, not read as zero."
                            % (name, ", ".join(absent)))
    out = []
    for r in rows[1:]:
        out.append({k: (r[i].strip() if i < len(r) else "") for k, i in index.items()})
    return out


def settle(path, total, used, bad, warnings):
    """Stop when a table that was found gave nothing; say what was left out otherwise."""
    name = os.path.basename(path)
    why = "; ".join("%d with %s" % (n, reason) for reason, n in sorted(bad.items())) or "no rows under the header"
    if used == 0:
        raise BadInput("%s was found but none of its rows could be used (%s). "
                       "Fix the file, or leave it out when the numbers are not there." % (name, why))
    if total > used:
        warnings.append("%s: %s of %d left out (%s)." % (name, plural(total - used, "row"), total, why))


def bump(counter, reason):
    counter[reason] = counter.get(reason, 0) + 1


def find_tables(folder):
    """Each table's file: `<name>.csv` first, else `<name>-<digit...>.csv` (a
    dated copy; the newest name wins). Every other file is named as ignored."""
    try:
        names = sorted(n for n in os.listdir(folder) if not n.startswith("."))
    except OSError as e:
        raise BadInput("cannot read the folder %s: %s" % (folder, e))
    paths, taken = {}, set()
    for t in TABLES:
        exact = [n for n in names if n.lower() == t + ".csv"]
        dated = [n for n in names if re.match(r"^%s-\d.*\.csv$" % re.escape(t), n.lower())]
        pick = exact[0] if exact else (dated[-1] if dated else None)
        paths[t] = os.path.join(folder, pick) if pick else None
        if pick:
            taken.add(pick)
    ignored = [n for n in names if n not in taken and os.path.isfile(os.path.join(folder, n))]
    return paths, ignored


def read_count(latest, prior, rules):
    """Compare one week's count with the median of the weeks before it."""
    prior = [p for p in prior if p is not None][-rules["baseline_weeks"]:]
    out = {"value": whole(latest), "usual": None, "change_pct": None, "read": "too early to tell"}
    if latest is None or len(prior) < rules["min_baseline_weeks"]:
        return out
    usual = median(prior)
    band = max(usual * rules["noise_pct"] / 100.0, 2 * math.sqrt(max(usual, 1)))
    diff = latest - usual
    out["usual"] = tidy(usual)
    out["change_pct"] = change_pct(latest, usual, rules)
    out["read"] = "usual" if abs(diff) <= band else ("above usual" if diff > 0 else "below usual")
    return out


# ---------------------------------------------------------------- week

def load_weekly(path, table, warnings):
    """A weekly table as {week_start: {column: number}}. A row needs a readable
    week and a readable number in the table's main column."""
    need, want = TABLE_COLUMNS[table]
    main = need[1]
    rows = read_csv(path, need, want, warnings, strict=True)
    out, bad, cells, used = {}, {}, {}, 0
    for r in rows:
        d = parse_date(r["week_start"])
        if not d:
            bump(bad, "no readable week_start")
            continue
        if num(r[main]) is None:
            bump(bad, "no readable %s" % main)
            continue
        used += 1
        slot = out.setdefault(d, {})
        for f in [main] + [w for w in want if w in r]:
            v = num(r[f])
            if v is not None:
                slot[f] = slot.get(f, 0) + v
            elif not is_blank(r[f]):
                bump(cells, f)
    settle(path, len(rows), used, bad, warnings)
    for f, n in sorted(cells.items()):
        warnings.append("%s: %s in %s could not be read and %s left out."
                        % (os.path.basename(path), plural(n, "value"), f, "was" if n == 1 else "were"))
    return out


def check_sundays(path, dates, warnings):
    off = sorted(d for d in set(dates) if d.weekday() != 6)
    if off:
        warnings.append("%s: %s not named by a Sunday (for example %s, a %s). Weeks run Sunday to "
                        "Saturday, so these rows do not line up with the other tables."
                        % (os.path.basename(path), plural(len(off), "week is", "weeks are"),
                           off[0].isoformat(), DAYS[off[0].weekday()]))


def load_pages(path, warnings):
    rows = read_csv(path, *TABLE_COLUMNS["top-pages"], warnings=warnings, strict=True)
    out, bad = [], {}
    for r in rows:
        d, v, p = parse_date(r["week_start"]), num(r["views"]), norm_path(r["path"])
        if not d:
            bump(bad, "no readable week_start")
        elif not p:
            bump(bad, "no path")
        elif v is None:
            bump(bad, "no readable views")
        else:
            out.append((d, p, r.get("title", ""), v))
    settle(path, len(rows), len(out), bad, warnings)
    return out


def page_states(page_rows, latest, rules, flags):
    """Each page listed in the week in play, with its state. `page_rows` holds
    only weeks up to that week."""
    pr = rules["pages"]
    series, titles = {}, {}
    for d, path, title, v in page_rows:
        series.setdefault(path, {})[d] = series.get(path, {}).get(d, 0) + v
        if title:
            titles[path] = title
    table_weeks = sorted({d for s in series.values() for d in s})
    listed = {d: sum(s.get(d, 0) for s in series.values()) for d in table_weeks}
    if latest not in listed:
        return [], [], listed, table_weeks
    n = pr["trend_weeks"]
    lookback = set([d for d in table_weeks if d < latest][-pr["dropped_lookback_weeks"]:])
    recent_weeks = set(table_weeks[-pr["new_weeks"]:])
    usuals = {}
    for path, s in series.items():
        if latest in s:
            prior = [s[d] for d in sorted(s) if d < latest]
            usuals[path] = median(prior) if len(prior) >= pr["min_weeks_for_usual"] else None
    pages, dropped = [], []
    for path, s in series.items():
        dates = sorted(s)
        values = [s[d] for d in dates]
        title = titles.get(path, path)
        if latest not in s:
            recent = [d for d in dates if d in lookback]
            if recent:
                dropped.append({"title": title, "path": path, "last_seen": recent[-1].isoformat(),
                                "last_views": whole(s[recent[-1]])})
            continue
        now, usual = s[latest], usuals[path]
        peak = max(values)
        peak_date = dates[values.index(peak)]
        state = "steady"
        if len(table_weeks) >= pr["min_weeks_for_new"] and dates[0] in recent_weeks:
            # first listed in the newest weeks: its own history is too short, so a
            # large arrival is measured against what is usual for the other pages
            base = median([u for p, u in usuals.items() if p != path and u])
            if base and now >= pr["spike_ratio"] * base and now - base >= pr["spike_min_views"]:
                state = "spiking"
                flags.append("%s is spiking in its first weeks in the top pages: %s views, against a usual "
                             "%s for the other top pages. Spikes fade within weeks, so the sign-up form and "
                             "the links on that page matter now." % (title, whole(now), tidy(base)))
            else:
                state = "new"
        elif usual and now >= pr["spike_ratio"] * usual and now - usual >= pr["spike_min_views"]:
            state = "spiking"
            flags.append("%s is spiking: %s views against a usual %s. Spikes fade within weeks, so the sign-up "
                         "form and the links on that page matter now." % (title, whole(now), tidy(usual)))
        else:
            had_spike = (len(values) >= pr["cooling_min_weeks"] and peak_date != latest
                         and peak >= pr["cooling_peak_ratio"] * median(values))
            since = (latest - peak_date).days // 7
            if had_spike and since <= pr["cooling_weeks"] and now <= pr["cooling_fall_ratio"] * peak:
                state = "cooling"
            else:
                trend = values
                if had_spike and since > pr["cooling_weeks"]:
                    # the spike and its cooling weeks are set aside, so the trend is
                    # read against the page's level around them, not against the spike
                    end = peak_date + datetime.timedelta(weeks=pr["cooling_weeks"])
                    trend = [s[d] for d in dates if not peak_date <= d <= end]
                if len(trend) >= 2 * n:
                    recent, before = mean(trend[-n:]), mean(trend[-2 * n:-n])
                    if before and recent <= pr["slip_ratio"] * before:
                        state = "slipping"
                        flags.append("%s is slipping: its last four listed weeks sit at least 20%% under the "
                                     "four before, with no spike to explain it. A candidate for a refresh." % title)
                    elif before and recent >= pr["rise_ratio"] * before:
                        state = "rising"
        pages.append({"title": title, "path": path, "views": whole(now), "usual": tidy(usual),
                      "state": state, "weeks_listed": len(values), "peak": whole(peak),
                      "peak_week": peak_date.isoformat()})
    pages.sort(key=lambda p: -p["views"])
    dropped.sort(key=lambda p: p["last_seen"], reverse=True)
    return pages, dropped, listed, table_weeks


def share_table(path, name_key, rules, warnings):
    """Started (and, when the column is there, confirmed) per source or form,
    each share with an honest range."""
    name = os.path.basename(path)
    table = "signup-sources" if name_key == "channel" else "forms"
    rows = read_csv(path, *TABLE_COLUMNS[table], warnings=warnings, strict=True)
    items, bad, no_confirm = [], {}, 0
    has_confirmed = bool(rows) and "confirmed" in rows[0]
    for r in rows:
        s = num(r["started"])
        if not r[name_key]:
            bump(bad, "no name")
            continue
        if s is None:
            bump(bad, "no readable started")
            continue
        c = num(r["confirmed"]) if has_confirmed else None
        if has_confirmed and c is None:
            no_confirm += 1
        items.append({"name": r[name_key], "started": s, "confirmed": c})
    settle(path, len(rows), len(items), bad, warnings)
    if has_confirmed and no_confirm:
        has_confirmed = False
        warnings.append("%s: %s no readable confirmed count, so the share that confirmed is left out for "
                        "this table." % (name, plural(no_confirm, "row has", "rows have")))
    started_all = sum(i["started"] for i in items)
    confirmed_all = sum(i["confirmed"] for i in items) if has_confirmed else None
    for it in items:
        s, c = it["started"], it.pop("confirmed")
        it["started"] = whole(s)
        it["share_pct"] = pct(s, started_all)
        if not has_confirmed:
            continue
        it["confirmed"] = whole(c)
        it["confirm_pct"] = pct(c, s) if c <= s else None
        rng = wilson(c, s)
        it["confirm_range"] = rng
        if c > s:
            warnings.append("%s: %s has more confirmed (%s) than started (%s); its share is left out."
                            % (name, it["name"], whole(c), whole(s)))
        rest_s, rest_c = started_all - s, confirmed_all - c
        rest = (rest_c / rest_s * 100.0) if rest_s else None
        if s < rules["min_starts"] or rng is None or rest is None:
            it["read"] = "too few to call"
        elif rng[1] < rest:
            it["read"] = "below the rest"
        elif rng[0] > rest:
            it["read"] = "above the rest"
        else:
            it["read"] = "in line with the rest"
    items.sort(key=lambda i: -i["started"])
    return items, started_all, confirmed_all


def build_week(folder, rules, asof=None, kind="week", signup_weeks=None):
    flags, warnings = [], []
    paths, ignored = find_tables(folder)
    found = [t for t in TABLES if paths[t]]
    missing = [t for t in TABLES if not paths[t]]
    if not found:
        raise BadInput("no tables found in %s. Expected any of: %s%s"
                       % (folder, ", ".join(t + ".csv" for t in TABLES),
                          (". Not read: " + ", ".join(ignored)) if ignored else ""))
    for n in ignored:
        warnings.append("%s was not read. A table is read from <table>.csv, or from <table>-<date>.csv "
                        "when the plain name is not there." % n)

    site = load_weekly(paths["site-weeks"], "site-weeks", warnings) if paths["site-weeks"] else {}
    subs = load_weekly(paths["subscribers"], "subscribers", warnings) if paths["subscribers"] else {}
    sales = load_weekly(paths["sales"], "sales", warnings) if paths["sales"] else {}
    ads = load_weekly(paths["ads"], "ads", warnings) if paths["ads"] else {}
    for t, data in (("site-weeks", site), ("subscribers", subs), ("sales", sales), ("ads", ads)):
        if paths[t]:
            check_sundays(paths[t], data, warnings)

    weeks = sorted(set(site) | set(subs) | set(sales) | set(ads))
    if asof:
        later = [w for w in weeks if w + datetime.timedelta(days=6) > asof]
        weeks = [w for w in weeks if w + datetime.timedelta(days=6) <= asof]
        if later:
            warnings.append("%s after %s left out as not complete (the newest starts %s)."
                            % (plural(len(later), "week"), asof.isoformat(), later[-1].isoformat()))
    home = {}
    out = {"kind": kind, "schema": 1, "computed": "script",
           "inputs": {"found": found, "missing": missing},
           "rules": {k: rules[k] for k in ("baseline_weeks", "min_baseline_weeks", "noise_pct",
                                           "small_count", "min_starts")},
           "home": home, "four_weeks": {}, "flags": flags, "warnings": warnings}

    page_rows = load_pages(paths["top-pages"], warnings) if paths["top-pages"] else []
    if paths["top-pages"]:
        check_sundays(paths["top-pages"], [r[0] for r in page_rows], warnings)
        if asof:
            page_rows = [r for r in page_rows if r[0] + datetime.timedelta(days=6) <= asof]
    if not weeks and page_rows:
        weeks = sorted({r[0] for r in page_rows})
    latest = weeks[-1] if weeks else None
    if latest:
        home["as_of"] = (latest + datetime.timedelta(days=6)).isoformat()
        home["week_label"] = week_label(latest)
        out["as_of"] = home["as_of"]
        for t, data, what in (("site-weeks", site, "site views"), ("subscribers", subs, "subscribers"),
                              ("sales", sales, "sales")):
            if paths[t] and latest not in data:
                warnings.append("%s has no row for the week in play (%s), so this week's %s are left out. "
                                "A week with none is a row with 0." % (os.path.basename(paths[t]),
                                                                       week_label(latest), what))

    # ---- pages: only weeks up to the week in play count
    page_rows = [r for r in page_rows if latest and r[0] <= latest]
    pages, dropped, listed, page_weeks = page_states(page_rows, latest, rules, flags) if page_rows else ([], [], {}, [])
    if paths["top-pages"] and latest and not pages:
        warnings.append("%s has no rows for the week in play (%s), so the pages are left out."
                        % (os.path.basename(paths["top-pages"]), week_label(latest)))

    def sessions_for(w):
        return ads.get(w, {}).get("sessions") or site.get(w, {}).get("sessions")

    # ---- the weekly series
    series = []
    for w in weeks:
        row = {"start": w.isoformat(), "label": week_label(w)}
        s = site.get(w, {})
        if "site_views" in s:
            row["views"] = whole(s["site_views"])
            if w in listed:
                row["top_views"] = whole(min(listed[w], s["site_views"]))
                row["rest_views"] = whole(max(s["site_views"] - listed[w], 0))
        if "homepage_views" in s:
            row["home_views"] = whole(s["homepage_views"])
        if "sessions" in s:
            row["visits"] = whole(s["sessions"])
        u = subs.get(w, {})
        if "new_subscribers" in u:
            row["new_subs"] = whole(u["new_subscribers"])
            if "unsubscribes" in u:
                row["unsubs"] = whole(u["unsubscribes"])
            if "total_subscribers" in u:
                row["total_subs"] = whole(u["total_subscribers"])
            if row.get("views"):
                row["signups_per_1000"] = round(u["new_subscribers"] / s["site_views"] * 1000, 2)
        if "sales" in sales.get(w, {}):
            row["sales"] = whole(sales[w]["sales"])
            if "revenue" in sales[w]:
                row["revenue"] = whole(sales[w]["revenue"])
        if "ad_revenue" in ads.get(w, {}):
            row["ad_revenue"] = whole(ads[w]["ad_revenue"])
        series.append(row)
    if series:
        home["weeks"] = series

    def col(key):
        return [r.get(key) for r in series]

    # ---- tiles
    tiles = []

    def tile(key, label, values, note=""):
        if not values or values[-1] is None:
            return None
        t = read_count(values[-1], values[:-1], rules)
        t.update({"key": key, "label": label, "grade": "Measured"})
        if note:
            t["note"] = note
        tiles.append(t)
        return t

    tile("views", "Site views", col("views"))
    if any(v is not None for v in col("rest_views")):
        tile("rest_views", "Views outside the top pages", col("rest_views"),
             "Site views minus the pages in the top-pages table. Shows the steady base under any spike.")
    tile("new_subs", "New subscribers", col("new_subs"))

    rates = col("signups_per_1000")
    if rates and rates[-1] is not None:
        prior = [r for r in rates[:-1] if r is not None][-rules["baseline_weeks"]:]
        t = {"key": "signups_per_1000", "label": "Sign-ups per 1,000 views", "value": rates[-1],
             "usual": None, "change_pct": None, "read": "too early to tell", "grade": "Measured"}
        if len(prior) >= rules["min_baseline_weeks"]:
            usual = median(prior)
            expected = usual * series[-1]["views"] / 1000.0
            band = max(expected * rules["noise_pct"] / 100.0, 2 * math.sqrt(max(expected, 1)))
            diff = series[-1]["new_subs"] - expected
            t["usual"] = round(usual, 2)
            # the count behind the rate decides whether a percentage is honest
            if usual and expected >= rules["small_count"]:
                t["change_pct"] = int(round((rates[-1] - usual) / usual * 100))
            t["read"] = "usual" if abs(diff) <= band else ("above usual" if diff > 0 else "below usual")
        tiles.append(t)

    totals = [v for v in col("total_subs") if v is not None]
    if totals:
        t = {"key": "list_size", "label": "List size", "value": totals[-1], "grade": "Measured",
             "usual": None, "change_pct": None, "read": ""}
        back = rules["list_change_weeks"]
        if len(totals) > back and totals[-1 - back]:
            t["change_pct"] = round((totals[-1] - totals[-1 - back]) / totals[-1 - back] * 100, 1)
            t["note"] = "Change over %s." % plural(back, "week")
        tiles.append(t)

    # ---- four weeks against the four before, and against the same four a year earlier
    four = out["four_weeks"]
    by_start = {r["start"]: r for r in series}
    last_rows, before_rows = series[-BLOCK:], series[-2 * BLOCK:-BLOCK]
    year_rows = []
    for r in last_rows:
        back = datetime.date.fromisoformat(r["start"]) - datetime.timedelta(weeks=rules["year_weeks"])
        year_rows.append(by_start.get(back.isoformat()))
    if len(last_rows) < BLOCK or any(r is None for r in year_rows):
        year_rows = None

    def has(rows, *keys):
        return bool(rows) and len(rows) == BLOCK and all(r.get(k) is not None for r in rows for k in keys)

    for key in ("views", "rest_views", "new_subs", "unsubs", "sales", "revenue", "ad_revenue"):
        if has(last_rows, key) and has(before_rows, key):
            last, before = sum(r[key] for r in last_rows), sum(r[key] for r in before_rows)
            band = max(before * rules["noise_pct"] / 100.0, 2 * math.sqrt(max(last + before, 1)))
            four[key] = {"last_4": whole(last), "before_4": whole(before),
                         "change_pct": change_pct(last, before, rules),
                         "read": "no clear change" if abs(last - before) <= band
                                 else ("up" if last > before else "down")}
            if has(year_rows, key):
                ago = sum(r[key] for r in year_rows)
                four[key]["year_ago"] = whole(ago)
                four[key]["year_ago_change_pct"] = change_pct(last, ago, rules)

    def rate(rows):
        views = sum(r["views"] for r in rows)
        return sum(r["new_subs"] for r in rows) / views * 1000 if views else None

    if has(last_rows, "views", "new_subs") and has(before_rows, "views", "new_subs"):
        a, b = rate(last_rows), rate(before_rows)
        if a is not None and b:
            enough = sum(r["new_subs"] for r in before_rows) >= rules["small_count"]
            four["signups_per_1000"] = {"last_4": round(a, 2), "before_4": round(b, 2),
                                        "change_pct": int(round((a - b) / b * 100)) if enough else None}
            if has(year_rows, "views", "new_subs") and rate(year_rows) is not None:
                four["signups_per_1000"]["year_ago"] = round(rate(year_rows), 2)
            if a <= rules["rate_fall_ratio"] * b:
                flags.append("Sign-ups per 1,000 views fell from %.2f to %.2f between the two four-week blocks: "
                             "fewer visitors are joining the list, apart from any change in traffic." % (b, a))

    def revenue_per_visits(rows):
        """Ad plus product revenue per 1,000 visits, over the weeks that have both."""
        use = [(r, sessions_for(datetime.date.fromisoformat(r["start"]))) for r in rows or []
               if r.get("ad_revenue") is not None and r.get("revenue") is not None]
        use = [(r, v) for r, v in use if v]
        visits = sum(v for _, v in use)
        if not visits:
            return None
        ad, product = sum(r["ad_revenue"] for r, _ in use), sum(r["revenue"] for r, _ in use)
        return {"value": round((ad + product) / visits * 1000, 2), "ads": round(ad / visits * 1000, 2),
                "product": round(product / visits * 1000, 2), "weeks": len(use)}

    a, b = revenue_per_visits(last_rows), revenue_per_visits(before_rows)
    if a:
        entry = {"last_4": a["value"], "weeks_last_4": a["weeks"], "ads_last_4": a["ads"],
                 "product_last_4": a["product"], "before_4": None, "weeks_before_4": 0, "change_pct": None}
        if b:
            entry.update({"before_4": b["value"], "weeks_before_4": b["weeks"]})
            if b["value"]:
                entry["change_pct"] = int(round((a["value"] - b["value"]) / b["value"] * 100))
        ago = revenue_per_visits(year_rows)
        if ago:
            entry["year_ago"] = ago["value"]
        four["revenue_per_1000_visits"] = entry

    # ---- pages and the sign-ups each one sends
    if pages:
        if paths["page-signups"]:
            name = os.path.basename(paths["page-signups"])
            rows = read_csv(paths["page-signups"], *TABLE_COLUMNS["page-signups"], warnings=warnings, strict=True)
            per_page, bad, used = {}, {}, 0
            for r in rows:
                p, n = norm_path(r["path"]), num(r["signups"])
                if not p:
                    bump(bad, "no path")
                elif n is None:
                    bump(bad, "no readable signups")
                else:
                    used += 1
                    per_page[p] = per_page.get(p, 0) + n
            settle(paths["page-signups"], len(rows), used, bad, warnings)
            # the same weeks on both sides: views are summed over the sign-up window
            span = min(signup_weeks or rules["signup_window_weeks"], len(page_weeks))
            win_weeks = page_weeks[-span:]
            window = {}
            for d, p, _, v in page_rows:
                if d in win_weeks:
                    window[p] = window.get(p, 0) + v
            win_end = win_weeks[-1] + datetime.timedelta(days=6)
            home["pages_window"] = {"weeks": span, "from": win_weeks[0].isoformat(), "to": win_end.isoformat(),
                                    "label": "%s, %s to %s" % (plural(span, "week"), short_day(win_weeks[0]),
                                                               short_day(win_end))}
            if span < (signup_weeks or rules["signup_window_weeks"]):
                warnings.append("Page views cover %s; %s is read as covering the same weeks (%s to %s). If its "
                                "window is longer, the sign-ups per 1,000 views read high."
                                % (plural(span, "week"), name, win_weeks[0].isoformat(), win_end.isoformat()))
            both = [p for p in per_page if window.get(p)]
            apart = sorted(p for p in per_page if p not in both)
            if apart:
                warnings.append("%s: %s not in the top pages and left out of the page rates (for example %s)."
                                % (name, plural(len(apart), "page is", "pages are"), apart[0]))
            # the same pages on both sides
            site_rate = sum(per_page[p] for p in both) / sum(window[p] for p in both) * 1000 if both else None
            busy = median([p["views"] for p in pages])
            pp = rules["pages"]
            for p in pages:
                n, v = per_page.get(p["path"]), window.get(p["path"])
                if n is None or not v:
                    if site_rate and p["path"] not in per_page and p["views"] >= busy:
                        # a busy page with no sign-ups at all is the clearest case
                        p["signup_read"] = "busy page, no sign-ups recorded"
                    continue
                p["signups"] = whole(n)
                p["signups_per_1000"] = round(n / v * 1000, 2)
                if n < rules["min_signups_per_page"]:
                    p["signup_read"] = "too few to call"
                elif site_rate and p["signups_per_1000"] >= pp["signup_high_ratio"] * site_rate:
                    p["signup_read"] = "signs people up well"
                elif site_rate and p["signups_per_1000"] <= pp["signup_low_ratio"] * site_rate and p["views"] >= busy:
                    p["signup_read"] = "busy page, few sign-ups"
                else:
                    p["signup_read"] = "about the site rate"
        home["pages"] = pages
        if dropped:
            home["dropped"] = dropped
        top = pages[0]
        if series and series[-1].get("views"):
            share = pct(top["views"], series[-1]["views"])
            home["top_page_share_pct"] = share
            if share and share >= rules["top_page_share_flag_pct"]:
                flags.append("%s made %s%% of the week's views. A site that leans on one page moves with that page."
                             % (top["title"], whole(share)))

    elif paths["page-signups"]:
        warnings.append("%s was not used: there are no pages in play to match it to."
                        % os.path.basename(paths["page-signups"]))

    # ---- channels
    if paths["channels"]:
        name = os.path.basename(paths["channels"])
        rows = read_csv(paths["channels"], *TABLE_COLUMNS["channels"], warnings=warnings, strict=True)
        chan, bad, used = {}, {}, 0
        for r in rows:
            d, v = parse_date(r["week_start"]), num(r["sessions"])
            if not d:
                bump(bad, "no readable week_start")
            elif not r["channel"]:
                bump(bad, "no channel name")
            elif v is None:
                bump(bad, "no readable sessions")
            else:
                used += 1
                chan.setdefault(r["channel"], {})[d] = chan.get(r["channel"], {}).get(d, 0) + v
        settle(paths["channels"], len(rows), used, bad, warnings)
        cweeks = sorted({d for c in chan.values() for d in c})
        check_sundays(paths["channels"], cweeks, warnings)
        if asof:
            cweeks = [w for w in cweeks if w + datetime.timedelta(days=6) <= asof]
        last = latest or (cweeks[-1] if cweeks else None)
        if last not in cweeks:
            warnings.append("%s has no rows for the week in play (%s)%s. Channels are left out, not shown under "
                            "the wrong week." % (name, week_label(last) if last else "none",
                                                 ("; its newest week starts %s" % cweeks[-1].isoformat()) if cweeks else ""))
        else:
            cweeks = [w for w in cweeks if w <= last]
            total = sum(c.get(last, 0) for c in chan.values())
            items = []
            for cname, c in chan.items():
                vals = [c.get(w, 0) for w in cweeks]
                r = read_count(vals[-1], vals[:-1], rules)
                items.append({"name": cname, "visits": r["value"], "share_pct": pct(vals[-1], total),
                              "usual": r["usual"], "change_pct": r["change_pct"], "read": r["read"]})
            items.sort(key=lambda i: -(i["visits"] or 0))
            home["channels"] = items
            for it in items:
                if it["read"] == "below usual" and (it["share_pct"] or 0) >= rules["channel_flag_share_pct"]:
                    flags.append("%s visits are below usual: %s against a usual %s."
                                 % (it["name"], it["visits"], it["usual"]))

    # ---- social platforms
    if paths["social"]:
        name = os.path.basename(paths["social"])
        rows = read_csv(paths["social"], *TABLE_COLUMNS["social"], warnings=warnings, strict=True)
        soc, order, bad, used = {}, [], {}, 0
        for r in rows:
            d, v = parse_date(r["week_start"]), num(r["value"])
            if not d:
                bump(bad, "no readable week_start")
            elif not r["platform"] or not r["metric"]:
                bump(bad, "no platform or metric name")
            elif v is None:
                bump(bad, "no readable value")
            else:
                used += 1
                key = (r["platform"], r["metric"])
                if key not in soc:
                    order.append(key)
                soc.setdefault(key, {})[d] = soc.get(key, {}).get(d, 0) + v
        settle(paths["social"], len(rows), used, bad, warnings)
        sweeks = sorted({d for one in soc.values() for d in one})
        check_sundays(paths["social"], sweeks, warnings)
        if asof:
            sweeks = [w for w in sweeks if w + datetime.timedelta(days=6) <= asof]
        last = latest or (sweeks[-1] if sweeks else None)
        if last not in sweeks:
            warnings.append("%s has no rows for the week in play (%s)%s. The social platforms are left out, not "
                            "shown under the wrong week." % (name, week_label(last) if last else "none",
                                                             ("; its newest week starts %s" % sweeks[-1].isoformat()) if sweeks else ""))
        else:
            sweeks = [w for w in sweeks if w <= last]
            platforms = {}
            for plat, metric in order:
                one = soc[(plat, metric)]
                if last not in one:
                    warnings.append("%s: %s %s has no number for the week in play and is left out."
                                    % (name, plat, metric.lower()))
                    continue
                vals = [one.get(w) for w in sweeks]
                r = read_count(vals[-1], vals[:-1], rules)
                platforms.setdefault(plat, []).append(
                    {"key": norm(metric), "label": metric, "value": r["value"], "usual": r["usual"],
                     "change_pct": r["change_pct"], "read": r["read"]})
                if r["read"] in ("above usual", "below usual"):
                    flags.append("%s %s is %s: %s against a usual %s."
                                 % (plat, metric.lower(), r["read"], r["value"], r["usual"]))
            if platforms:
                home["social"] = [{"platform": pname, "state": "connected", "metrics": m}
                                  for pname, m in platforms.items()]

    # ---- sign-ups
    lst = {}
    if totals:
        lst["total"] = totals[-1]
    if series and series[-1].get("new_subs") is not None:
        lst["new"] = series[-1]["new_subs"]
        if series[-1].get("unsubs") is not None:
            lst["unsubs"] = series[-1]["unsubs"]
    for table, key, name_key in (("signup-sources", "by_source", "channel"), ("forms", "by_form", "form")):
        if not paths[table]:
            continue
        items, started, confirmed = share_table(paths[table], name_key, rules, warnings)
        lst[key] = items
        if key != "by_source":
            continue
        lst["started"] = whole(started)
        unknown = sum(i["started"] for i in items
                      if any(w in i["name"].lower() for w in rules["unattributed_names"]))
        lst["unattributed_pct"] = pct(unknown, started)
        if lst["unattributed_pct"] and lst["unattributed_pct"] >= rules["unattributed_flag_pct"]:
            flags.append("%s%% of sign-ups have no source recorded, so where they came from is unknown."
                         % whole(lst["unattributed_pct"]))
        if confirmed is None:
            continue
        lst["confirmed"] = whole(confirmed)
        rng = wilson(confirmed, started)
        if rng is None:
            warnings.append("%s: %s started and %s confirmed in total, which cannot be a share, so the share "
                            "that confirmed is left out. Count both over the same window."
                            % (os.path.basename(paths[table]), whole(started), whole(confirmed)))
            continue
        lst["confirm_pct"] = pct(confirmed, started)
        lst["confirm_range"] = rng
        tiles.append({"key": "confirm_pct", "label": "Sign-ups that confirm", "value": lst["confirm_pct"],
                      "unit": "%", "usual": None, "change_pct": None, "grade": "Measured",
                      "read": "", "note": "Likely range %s%% to %s%%." % tuple(rng)})
        if lst["confirm_pct"] < rules["confirm_flag_pct"] and started >= rules["min_starts"]:
            flags.append("%s%% of sign-ups confirm (likely range %s%% to %s%%). The rest asked for the "
                         "download and never joined the list." % ((whole(lst["confirm_pct"]),) + tuple(rng)))
    if lst:
        home["list"] = lst

    # ---- emails
    if paths["emails"]:
        rows = read_csv(paths["emails"], *TABLE_COLUMNS["emails"], warnings=warnings, strict=True)
        emails, bad = [], {}
        for r in rows:
            n, d = num(r["recipients"]), parse_date(r["sent"])
            if not d:
                bump(bad, "no readable sent date")
                continue
            if not n:
                bump(bad, "no recipients")
                continue
            emails.append({"sent": d.isoformat(), "subject": r.get("subject", ""),
                           "recipients": whole(n), "open_pct": pct(num(r.get("opens")), n),
                           "click_pct": pct(num(r.get("clicks")), n),
                           "clicks": whole(num(r.get("clicks"))),
                           "unsubs": whole(num(r.get("unsubscribes")))})
        settle(paths["emails"], len(rows), len(emails), bad, warnings)
        if asof:
            emails = [e for e in emails if e["sent"] <= asof.isoformat()]
        emails.sort(key=lambda e: e["sent"], reverse=True)
        if emails:
            home.setdefault("list", {})["emails"] = emails[:rules["baseline_weeks"]]
            earlier = [e["click_pct"] for e in emails[1:1 + rules["baseline_weeks"]] if e["click_pct"] is not None]
            # a usual needs enough earlier emails behind it, like every other usual
            if len(earlier) >= rules["min_baseline_weeks"] and emails[0]["click_pct"] is not None:
                home["list"]["usual_click_pct"] = round(median(earlier), 1)

    # ---- sales, ads and the funnel
    sl = {}
    if sales and series:
        last4 = series[-BLOCK:]
        n = sum(r.get("sales") or 0 for r in last4)
        rev = sum(r.get("revenue") or 0 for r in last4)
        views4 = sum(r.get("views") or 0 for r in last4)
        sl["weeks_counted"] = len(last4)
        sl["sales"] = whole(n)
        if any(r.get("revenue") is not None for r in last4):
            sl["revenue"] = whole(rev)
            if views4:
                sl["revenue_per_1000_views"] = round(rev / views4 * 1000, 2)
        tiles.append({"key": "sales", "label": "Product sales, last %s" % plural(len(last4), "week"),
                      "value": whole(n), "usual": None, "change_pct": None, "read": "", "grade": "Measured"})
    if ads:
        # only the weeks that have an ads row count, on both sides of the division
        use = [w for w in weeks[-BLOCK:] if "ad_revenue" in ads.get(w, {})]
        if not use:
            warnings.append("%s has no row in the last four weeks, so ad revenue is left out."
                            % os.path.basename(paths["ads"]))
        else:
            rev = sum(ads[w]["ad_revenue"] for w in use)
            sess = [sessions_for(w) for w in use]
            sl["ad_revenue"] = whole(rev)
            sl["ad_weeks"] = len(use)
            if all(sess):
                sl["session_rpm"] = round(rev / sum(sess) * 1000, 2)
            else:
                warnings.append("No sessions for %s with ad revenue, so ad revenue per 1,000 visits is left out."
                                % plural(len([s for s in sess if not s]), "week"))
    if paths["funnel"]:
        name = os.path.basename(paths["funnel"])
        rows = read_csv(paths["funnel"], *TABLE_COLUMNS["funnel"], warnings=warnings, strict=True)
        stages, prev, bad = [], None, {}
        for r in rows:
            if not r["stage"]:
                bump(bad, "no stage name")
                continue
            c = num(r["count"])
            if c is None and not is_blank(r["count"]):
                raise BadInput("%s: the count for %s could not be read (%r). Leave it empty when the step "
                               "is not measured." % (name, r["stage"], r["count"]))
            st = {"name": r["stage"], "count": whole(c), "state": "measured" if c is not None else "not tracked"}
            if c is not None and prev:
                st["of_previous_pct"] = pct(c, prev)
                if c <= prev:
                    st["range"] = wilson(c, prev)
                    if prev < rules["min_starts"]:
                        st["read"] = "too few to call"
            if c is not None:
                prev = c
            stages.append(st)
        settle(paths["funnel"], len(rows), len(stages), bad, warnings)
        sl["stages"] = stages
        lost = [s["name"] for s in stages if s["state"] == "not tracked"]
        if lost:
            flags.append("Not tracked yet: %s. The path to a sale cannot be read past the last measured step."
                         % ", ".join(lost))
    if sl:
        home["sales"] = sl
    if tiles:
        home["tiles"] = tiles
    return out


# ---------------------------------------------------------------- ideas

def step(value, steps):
    if value is None:
        return 0.0
    for floor, share in steps:
        if value >= floor:
            return share
    return 0.0


def next_peak(peak, today, grace_days=0):
    """The next time last year's peak day comes round. A peak up to
    `grace_days` ago still counts as this season's."""
    floor = today - datetime.timedelta(days=grace_days)
    for year in (floor.year, floor.year + 1):
        try:
            d = peak.replace(year=year)
        except ValueError:          # 29 February
            d = peak.replace(year=year, day=28)
        if d >= floor:
            return d
    return None


def fmt_int(n):
    return "{:,}".format(int(round(n)))


def has_word(word, text):
    return re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(word), text) is not None


def already_made(status, ir):
    """True when the status says, in whole words, that the idea is out: 'Posted',
    'already posted 2026-03-02'. 'Not posted yet' and 'Unpublished' are not."""
    s = (status or "").lower().replace("’", "'")
    for word in ir["made_words"]:
        m = re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(word), s)
        if m and not any(has_word(no, s[:m.start()]) for no in ir["made_negations"]):
            return True
    return False


def against_anchor(value, row, anchor_key):
    """The reading as a percentage of the anchor term in the same chart. With no
    anchor column, the reading is taken as already relative to an anchor of 100.
    Returns (ratio, anchor, problem)."""
    if value is None:
        return None, None, None
    cell = row.get(anchor_key)
    if cell is None or is_blank(cell):
        return value, None, None
    anchor = num(cell)
    if anchor is None or anchor <= 0:
        return None, anchor, "the anchor term reads %s in that chart" % (cell or "nothing")
    return value / anchor * 100.0, anchor, None


def in_days(n):
    if n == 0:
        return "today"
    if n == -1:
        return "yesterday"
    if n < 0:
        return "%d days ago" % -n
    return "1 day from now" if n == 1 else "%d days from now" % n


def score_ideas(path, rules, today, typical_reel=None):
    ir = rules["ideas"]
    w = ir["weights"]
    warnings = []
    rows = read_csv(path, IDEA_COLUMNS[0], IDEA_COLUMNS[1], warnings, note_absent=False)
    if not rows:
        raise BadInput("%s has no ideas in it." % os.path.basename(path))
    items = []
    for r in rows:
        if not r.get("idea"):
            continue
        why, signals = [], []
        made = already_made(r.get("status", ""), ir)

        # search demand, against the anchor term
        g = num(r.get("google_interest"))
        g_ratio, g_anchor, g_problem = against_anchor(g, r, "google_anchor")
        trend = (r.get("google_trend") or "").strip().lower()
        g_share = step(g_ratio, ir["google_steps"])
        if g_share:
            g_share = max(0.0, min(1.0, g_share + ir["google_trend_adjust"].get(trend, 0)))
        if g is None:
            why.append("No Google reading.")
        elif g_problem:
            why.append("No Google reading: %s." % g_problem)
        elif g_share == 0:
            why.append("Too few Google searches to measure.")
        else:
            words = {"rising": "rising", "falling": "cooling off from their peak", "steady": "steady"}
            why.append("Google searches are %s." % words.get(trend, "measurable"))
        if g_ratio is None:
            signals.append({"name": "Google", "value": "no reading"})
        elif g_anchor:
            signals.append({"name": "Google", "value": "%s, %s%% of the anchor" % (trend or "no trend", whole(round(g_ratio, 1)))})
        else:
            signals.append({"name": "Google", "value": "%s, index %s" % (trend or "no trend", whole(g))})

        # Pinterest, against the anchor term
        p = num(r.get("pinterest"))
        p_ratio, _, p_problem = against_anchor(p, r, "pinterest_anchor")
        p_share = step(p_ratio, ir["pinterest_steps"])
        if p is None:
            why.append("No Pinterest reading.")
        elif p_problem:
            why.append("No Pinterest reading: %s." % p_problem)
        elif p_share == 0:
            why.append("Too few Pinterest searches to measure.")
        else:
            why.append("Pinterest searches run at %s%% of the anchor term." % whole(round(p_ratio, 1)))
        signals.append({"name": "Pinterest", "value": ("%s%% of the anchor" % whole(round(p_ratio, 1)))
                        if p_ratio is not None else "no reading"})

        # video appetite
        shorts, long_ = num(r.get("shorts_typical_views")), num(r.get("long_typical_views"))
        any_video = num(r.get("youtube_typical_views"))
        video = [v for v in (shorts, long_, any_video) if v is not None]
        best = max(video) if video else None
        v_share = step(best, ir["video_steps"])
        fmt = ""
        if shorts is not None and long_ is not None:
            fmt = "Shorts" if shorts >= long_ else "Long video"
            why.append("On YouTube, %s do better (a typical Short gets %s views, a typical long video %s)."
                       % ("Shorts" if fmt == "Shorts" else "long videos", fmt_int(shorts), fmt_int(long_)))
        elif best is not None:
            why.append("A typical YouTube video on it gets %s views." % fmt_int(best))
        else:
            why.append("No YouTube reading.")
        signals.append({"name": "YouTube", "value": fmt_int(best) + " typical views" if best is not None else "no reading"})

        # own proof
        plays = num(r.get("own_reel_plays"))
        typical = num(r.get("typical_reel_plays")) or typical_reel
        reel_text = (r.get("own_reel") or "").strip()
        looked_no_reel = plays is None and reel_text.lower() in NO_REEL and reel_text != ""
        own = 0.0
        if plays is not None and typical:
            ratio = plays / typical
            own += step(ratio, ir["own_reel_steps"])
            name = (reel_text or "a similar reel").split("(")[0].strip()
            why.append("Your closest reel, %s, got %s plays (%.1fx your typical reel)."
                       % (name, fmt_int(plays), ratio))
            signals.append({"name": "Own reel", "value": "%.1fx typical" % ratio})
        elif plays is not None:
            why.append("Your closest reel got %s plays; no typical figure was given to compare it with." % fmt_int(plays))
        elif looked_no_reel:
            why.append("No similar reel on your Instagram yet.")
        else:
            why.append("No reading for a similar reel.")
        page_views = num(r.get("own_page_views"))
        if page_views:
            own += ir["own_page_share"]
            why.append("Your page %s already draws %s a week."
                       % (r.get("own_page") or "on the same theme",
                          "1 view" if round(page_views) == 1 else fmt_int(page_views) + " views"))
            signals.append({"name": "Own page", "value": fmt_int(page_views) + " views a week"})
        own = min(own, 1.0)

        # business value: freebie and product each count once, "both" counts twice
        tie_text = (r.get("ties_to") or "").strip()
        tie_words = re.findall(r"[a-z]+", tie_text.lower())
        ties = ["freebie", "product"] if "both" in tie_words else [t for t in ("freebie", "product") if t in tie_words]
        value = min(1.0, ir["value_per_tie"] * len(ties))
        if ties:
            why.append("Ties to: %s." % " and ".join(ties))
        elif tie_text and tie_text.lower() not in BLANKS:
            warnings.append("%s: ties_to was not read (%r). Use freebie, product or both." % (r["idea"], tie_text))

        score = (w["google"] * g_share + w["pinterest"] * p_share + w["video"] * v_share
                 + w["own"] * own + w["value"] * value)
        score = int(round(score))
        read_any = (g_ratio is not None or p_ratio is not None or best is not None or plays is not None
                    or page_views is not None or looked_no_reel)

        # season
        publish_by = None
        seasonal = (r.get("seasonal") or "").strip().lower() in ("yes", "y", "true", "1")
        peak_text = (r.get("google_peak") or "").strip()
        peak = parse_date(peak_text)
        verdict = "Strong bet" if score >= ir["strong_score"] else "Worth testing" if score >= ir["test_score"] else "Low demand"
        if not read_any:
            verdict = "Not scored"
            # keep only what explains the gap or is not a reading; nothing is said about demand
            why = ["Not scored: no reading could be taken for this idea, so nothing is said about its demand."] + \
                  [s for s in why if s.startswith("Ties to") or "anchor term reads" in s]
        if seasonal and not peak:
            why.insert(0, "Seasonal, but the peak date %s, so no publish-by date is set."
                       % ("could not be read (%r)" % peak_text if peak_text else "was not given"))
        if seasonal and peak:
            upcoming = next_peak(peak, today, ir["peak_grace_days"])
            by = upcoming - datetime.timedelta(days=ir["lead_days"])
            publish_by = by.isoformat()
            days_to_peak = (upcoming - today).days
            when = "%s %d" % (MONTHS[peak.month - 1], peak.day)
            worth = score >= ir["seasonal_min_score"]
            if days_to_peak < ir["late_days"]:
                if worth:
                    verdict = "Late this season"
                why.insert(0, "Seasonal: last year's peak was around %s, which is %s. That is too close "
                              "for a new post to be found in search this year. A reel or an email is still on time, "
                              "and a post published now is in place for next year." % (when, in_days(days_to_peak)))
            elif today > by:
                if worth:
                    verdict = "Make now"
                why.insert(0, "Seasonal: last year's peak was around %s, which is %s. That is inside the "
                              "%d-day lead time, so every week counts." % (when, in_days(days_to_peak), ir["lead_days"]))
            elif (by - today).days <= ir["make_now_days"]:
                if worth:
                    verdict = "Make now"
                why.insert(0, "Seasonal: searches peaked around %s last year. Publish by %s to be found in time."
                           % (when, publish_by))
            else:
                if days_to_peak > ir["next_season_days"] and worth:
                    verdict = "Next season"
                why.insert(0, "Seasonal: searches peak around %s. Publish by %s." % (when, publish_by))
        if made:
            verdict = "Already made"
            why.insert(0, "The list marks this as already out. Check before making it again.")

        items.append({"idea": r["idea"], "search_term": r.get("search_term", ""), "verdict": verdict,
                      "score": score, "why": " ".join(why), "publish_by": publish_by, "format": fmt,
                      "seasonal": seasonal, "signals": signals,
                      "parts": {"google": round(w["google"] * g_share, 1),
                                "pinterest": round(w["pinterest"] * p_share, 1),
                                "video": round(w["video"] * v_share, 1),
                                "own": round(w["own"] * own, 1),
                                "value": round(w["value"] * value, 1)}})
    if not items:
        raise BadInput("%s has no ideas in it." % os.path.basename(path))
    order = {"Make now": 0, "Strong bet": 1, "Worth testing": 2, "Late this season": 3,
             "Next season": 4, "Low demand": 5, "Not scored": 6, "Already made": 7}
    items.sort(key=lambda i: (order[i["verdict"]], -i["score"], i["idea"].lower()))
    for n, it in enumerate(items, 1):
        it["rank"] = n
    return {"kind": "ideas", "schema": 1, "computed": "script", "scored": today.isoformat(),
            "weights": w, "warnings": warnings, "home": {"scored": today.isoformat(), "items": items}}


# ---------------------------------------------------------------- selftest

def selftest():
    import tempfile
    rules = load_rules()
    assert num("3,224") == 3224 and num("N/A") is None and num("45%") == 45 and num("CA$79") == 79
    assert median([5, 1, 3]) == 3 and median([1, 2, 3, 4]) == 2.5
    assert wilson(14, 36) == [25, 55], wilson(14, 36)
    assert week_label(datetime.date(2026, 9, 27)) == "Sep 27 to Oct 3"
    assert parse_date("20260308") == parse_date("2026-03-08T14:00:00Z") == datetime.date(2026, 3, 8)
    assert norm_path("https://www.example.com/muffins?utm_source=x") == "/muffins/"
    assert read_count(8, [7, 7, 6, 9, 7], rules)["read"] == "usual"
    assert read_count(3000, [5000, 5200, 4900, 5100], rules)["read"] == "below usual"
    assert read_count(8, [7, 7], rules)["read"] == "too early to tell"
    assert next_peak(datetime.date(2025, 12, 7), datetime.date(2026, 11, 29)) == datetime.date(2026, 12, 7)
    assert next_peak(datetime.date(2025, 11, 20), datetime.date(2026, 11, 29)) == datetime.date(2027, 11, 20)
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "site-weeks.csv"), "w", encoding="utf-8") as f:
            f.write("week_start,site_views\n")
            for i, v in enumerate([1000, 1040, 980, 1010, 1020, 600]):
                f.write("%s,%d\n" % ((datetime.date(2026, 1, 4) + datetime.timedelta(days=7 * i)).isoformat(), v))
        snap = build_week(d, rules)
        t = snap["home"]["tiles"][0]
        assert t["read"] == "below usual" and t["usual"] == 1010, t
        assert "subscribers" in snap["inputs"]["missing"]
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "ideas.csv"), "w", encoding="utf-8") as f:
            f.write("idea,google_interest,google_trend,pinterest,shorts_typical_views,long_typical_views\n")
            f.write("Test fritters,45,Steady,30,40000,120000\n")
        res = score_ideas(os.path.join(d, "ideas.csv"), rules, datetime.date(2026, 6, 1))
        it = res["home"]["items"][0]
        assert it["score"] == 60 and it["verdict"] == "Strong bet" and it["format"] == "Long video", it
    print("selftest OK")


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="kitchen-analytics: the snapshot and the ideas score")
    ap.add_argument("mode", nargs="?", choices=["week", "month", "pages", "funnel", "ideas"])
    ap.add_argument("--in", dest="src")
    ap.add_argument("--out")
    ap.add_argument("--asof", help="last day of the newest complete week, YYYY-MM-DD")
    ap.add_argument("--signup-weeks", type=int,
                    help="how many weeks page-signups covers, when it is not the rules' window")
    ap.add_argument("--today", help="YYYY-MM-DD; defaults to today")
    ap.add_argument("--typical-reel", type=float, help="the account's typical reel plays")
    ap.add_argument("--rules")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.selftest:
            selftest()
            return 0
        if not a.mode or not a.src:
            ap.print_usage(sys.stderr)
            return 2
        rules = load_rules(a.rules)
        if a.mode == "ideas":
            today = parse_date(a.today) if a.today else datetime.date.today()
            if not today:
                raise BadInput("--today must look like 2026-11-29")
            result = score_ideas(a.src, rules, today, a.typical_reel)
        else:
            asof = parse_date(a.asof) if a.asof else None
            if a.asof and not asof:
                raise BadInput("--asof must look like 2026-11-21")
            if a.signup_weeks is not None and a.signup_weeks < 1:
                raise BadInput("--signup-weeks must be 1 or more")
            result = build_week(a.src, rules, asof, kind=a.mode, signup_weeks=a.signup_weeks)
        text = json.dumps(result, indent=1, ensure_ascii=False)
        if a.out:
            try:
                with open(a.out, "w", encoding="utf-8") as f:
                    f.write(text + "\n")
            except OSError as e:
                raise BadInput("cannot write %s: %s" % (a.out, e))
            print("wrote %s" % a.out)
            for line in result.get("warnings", []):
                print("warning: %s" % line)
        else:
            print(text)
        return 0
    except BadInput as e:
        print("analyze.py: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
