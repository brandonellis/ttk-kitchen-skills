#!/usr/bin/env python3
"""kitchen-analytics: small derived tables in, the weekly snapshot and the
scored ideas list out.

Standard library only. Every threshold lives in ../references/rules.json.

  analyze.py week  --in <folder of CSVs> --out <snapshot.json> [--asof YYYY-MM-DD]
  analyze.py ideas --in <ideas.csv> --out <ideas.json> [--today YYYY-MM-DD]
                   [--typical-reel N]
  analyze.py --selftest

The CSV shapes are listed in ../references/tables.md. Every file in the
folder is optional: a missing table leaves its part of the snapshot out and
is named under "inputs.missing". Nothing is ever filled in.

Exit codes: 0 done, 2 bad input (the message says which file and why).
"""
import argparse
import csv
import datetime
import json
import math
import os
import sys

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

TABLES = ["site-weeks", "top-pages", "subscribers", "signup-sources", "forms",
          "channels", "social", "sales", "ads", "funnel", "emails", "page-signups"]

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
    "google_trend": ["google_trend", "trend"],
    "seasonal": ["seasonal"],
    "google_peak": ["google_peak", "peak"],
    "shorts_typical_views": ["shorts_typical_views"],
    "long_typical_views": ["long_typical_views"],
    "youtube_typical_views": ["youtube_typical_views"],
    "pinterest": ["pinterest", "pinterest_index"],
    "own_reel": ["instagram_reel", "own_reel", "closest_reel"],
    "own_reel_plays": ["instagram_plays", "own_reel_plays", "reel_plays"],
    "typical_reel_plays": ["typical_reel_plays"],
    "status": ["airtable_status", "status"],
    "own_page": ["own_page", "closest_page"],
    "own_page_views": ["own_page_views"],
    "ties_to": ["ties_to", "ties"],
}


class BadInput(Exception):
    pass


# ---------------------------------------------------------------- helpers

def norm(header):
    return "".join(c if c.isalnum() else "_" for c in str(header).strip().lower()).strip("_")


def num(value):
    """'3,224' -> 3224.0, '45%' -> 45.0, '', 'N/A', '-' -> None."""
    if value is None:
        return None
    s = str(value).strip().replace(",", "").replace("$", "")
    if s.endswith("%"):
        s = s[:-1]
    if s == "" or s.lower() in ("n/a", "na", "-", "none", "null"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def whole(x):
    if x is None:
        return None
    return int(round(x)) if abs(x - round(x)) < 1e-9 else round(x, 2)


def tidy(x):
    """A usual level for display: whole numbers from 10 up, one decimal below."""
    if x is None:
        return None
    return int(round(x)) if abs(x) >= 10 else round(x, 1)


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
    s = str(value or "").strip()
    for fmt in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%Y/%m/%d", "%m/%d/%Y"):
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


def load_rules(path=None):
    if not path:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "..", "references", "rules.json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise BadInput("cannot read the rules file %s: %s" % (path, e))


def read_csv(path, need, want=()):
    """Rows as dicts keyed by our own column names. `need` columns must be
    present; `want` columns are read when present."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            rows = [r for r in reader if any(c.strip() for c in r)]
    except OSError as e:
        raise BadInput("cannot read %s: %s" % (path, e))
    if not rows:
        return []
    headers = [norm(h) for h in rows[0]]
    index = {}
    for key in list(need) + list(want):
        for alias in ALIASES.get(key, [key]):
            if alias in headers and key not in index:
                index[key] = headers.index(alias)
    lost = [k for k in need if k not in index]
    if lost:
        raise BadInput("%s has no column for %s. Headers found: %s"
                       % (os.path.basename(path), ", ".join(lost), ", ".join(rows[0])))
    out = []
    for r in rows[1:]:
        out.append({k: (r[i].strip() if i < len(r) else "") for k, i in index.items()})
    return out


def find_table(folder, name):
    try:
        names = sorted(os.listdir(folder))
    except OSError as e:
        raise BadInput("cannot read the folder %s: %s" % (folder, e))
    for n in names:
        if n.lower().startswith(name) and n.lower().endswith(".csv"):
            return os.path.join(folder, n)
    return None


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
    out["change_pct"] = int(round(diff / usual * 100)) if usual else None
    out["read"] = "usual" if abs(diff) <= band else ("above usual" if diff > 0 else "below usual")
    return out


# ---------------------------------------------------------------- week

def by_week(rows, fields):
    out = {}
    for r in rows:
        d = parse_date(r.get("week_start"))
        if not d:
            continue
        slot = out.setdefault(d, {})
        for f in fields:
            if f in r:
                v = num(r[f])
                if v is not None:
                    slot[f] = slot.get(f, 0) + v
    return out


def page_states(page_rows, weeks, rules):
    pr = rules["pages"]
    series = {}
    titles = {}
    for r in page_rows:
        d = parse_date(r.get("week_start"))
        v = num(r.get("views"))
        if not d or v is None or not r.get("path"):
            continue
        series.setdefault(r["path"], {})[d] = series.get(r["path"], {}).get(d, 0) + v
        if r.get("title"):
            titles[r["path"]] = r["title"]
    if not series or not weeks:
        return [], [], {}
    latest = weeks[-1]
    table_weeks = sorted({d for s in series.values() for d in s})
    listed = {}
    for d in table_weeks:
        listed[d] = sum(s.get(d, 0) for s in series.values())
    pages, dropped = [], []
    lookback = set(weeks[-(pr["dropped_lookback_weeks"] + 1):-1])
    for path, s in series.items():
        dates = sorted(s)
        values = [s[d] for d in dates]
        if latest not in s:
            recent = [d for d in dates if d in lookback]
            if recent:
                dropped.append({"title": titles.get(path, path), "path": path,
                                "last_seen": recent[-1].isoformat(),
                                "last_views": whole(s[recent[-1]])})
            continue
        now = s[latest]
        prior = values[:-1]
        usual = median(prior) if len(prior) >= 3 else None
        peak = max(values)
        peak_date = dates[values.index(peak)]
        state = "steady"
        n = pr["trend_weeks"]
        if len(table_weeks) >= pr["min_weeks_for_new"] and dates[0] in weeks[-pr["new_weeks"]:]:
            state = "new"
        elif usual and now >= pr["spike_ratio"] * usual and now - usual >= pr["spike_min_views"]:
            state = "spiking"
        elif (len(values) >= 4 and peak_date != latest
              and peak >= pr["cooling_peak_ratio"] * median(values)
              and now <= pr["cooling_fall_ratio"] * peak):
            state = "cooling"
        elif len(values) >= 2 * n:
            recent, before = mean(values[-n:]), mean(values[-2 * n:-n])
            if before and recent <= pr["slip_ratio"] * before:
                state = "slipping"
            elif before and recent >= pr["rise_ratio"] * before:
                state = "rising"
        pages.append({"title": titles.get(path, path), "path": path, "views": whole(now),
                      "usual": tidy(usual), "state": state,
                      "weeks_listed": len(values), "peak": whole(peak),
                      "peak_week": peak_date.isoformat()})
    pages.sort(key=lambda p: -p["views"])
    dropped.sort(key=lambda p: p["last_seen"], reverse=True)
    return pages, dropped, listed


def share_table(rows, name_key, rules):
    """Started and confirmed per source or form, each with an honest range."""
    items, started_all, confirmed_all = [], 0, 0
    for r in rows:
        s, c = num(r.get("started")), num(r.get("confirmed"))
        if s is None or not r.get(name_key):
            continue
        c = c or 0
        started_all += s
        confirmed_all += c
        items.append({"name": r[name_key], "started": whole(s), "confirmed": whole(c)})
    for it in items:
        s, c = it["started"], it["confirmed"]
        it["confirm_pct"] = pct(c, s)
        it["share_pct"] = pct(s, started_all)
        rng = wilson(c, s)
        it["confirm_range"] = rng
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
    return items, whole(started_all), whole(confirmed_all)


def build_week(folder, rules, asof=None):
    found, missing, flags = [], [], []
    paths = {}
    for t in TABLES:
        p = find_table(folder, t)
        paths[t] = p
        (found if p else missing).append(t)
    if not found:
        raise BadInput("no tables found in %s. Expected any of: %s"
                       % (folder, ", ".join(t + ".csv" for t in TABLES)))

    site = by_week(read_csv(paths["site-weeks"], ["week_start", "site_views"],
                            ["homepage_views", "sessions"]),
                   ["site_views", "homepage_views", "sessions"]) if paths["site-weeks"] else {}
    subs = by_week(read_csv(paths["subscribers"], ["week_start", "new_subscribers"],
                            ["unsubscribes", "total_subscribers"]),
                   ["new_subscribers", "unsubscribes", "total_subscribers"]) if paths["subscribers"] else {}
    sales = by_week(read_csv(paths["sales"], ["week_start", "sales"], ["revenue"]),
                    ["sales", "revenue"]) if paths["sales"] else {}
    ads = by_week(read_csv(paths["ads"], ["week_start", "ad_revenue"], ["sessions"]),
                  ["ad_revenue", "sessions"]) if paths["ads"] else {}

    weeks = sorted(set(site) | set(subs) | set(sales) | set(ads))
    if asof:
        weeks = [w for w in weeks if w + datetime.timedelta(days=6) <= asof]
    home = {}
    out = {"kind": "week", "schema": 1, "computed": "script",
           "inputs": {"found": found, "missing": missing},
           "rules": {k: rules[k] for k in ("baseline_weeks", "min_baseline_weeks", "noise_pct", "min_starts")},
           "home": home, "four_weeks": {}, "flags": flags}

    page_rows = read_csv(paths["top-pages"], ["week_start", "path", "views"], ["title"]) if paths["top-pages"] else []
    if not weeks and page_rows:
        weeks = sorted({parse_date(r["week_start"]) for r in page_rows if parse_date(r["week_start"])})
    if weeks:
        latest = weeks[-1]
        home["as_of"] = (latest + datetime.timedelta(days=6)).isoformat()
        home["week_label"] = week_label(latest)
        out["as_of"] = home["as_of"]

    pages, dropped, listed = page_states(page_rows, weeks, rules)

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
            row["unsubs"] = whole(u.get("unsubscribes", 0))
            if "total_subscribers" in u:
                row["total_subs"] = whole(u["total_subscribers"])
            if row.get("views"):
                row["signups_per_1000"] = round(u["new_subscribers"] / s["site_views"] * 1000, 2)
        if w in sales:
            row["sales"] = whole(sales[w].get("sales", 0))
            if "revenue" in sales[w]:
                row["revenue"] = whole(sales[w]["revenue"])
        if w in ads:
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
            t["change_pct"] = int(round((rates[-1] - usual) / usual * 100)) if usual else None
            t["read"] = "usual" if abs(diff) <= band else ("above usual" if diff > 0 else "below usual")
        tiles.append(t)

    totals = [v for v in col("total_subs") if v is not None]
    if totals:
        t = {"key": "list_size", "label": "List size", "value": totals[-1], "grade": "Measured",
             "usual": None, "change_pct": None, "read": ""}
        if len(totals) >= 5 and totals[-5]:
            t["change_pct"] = round((totals[-1] - totals[-5]) / totals[-5] * 100, 1)
            t["note"] = "Change over four weeks."
        tiles.append(t)

    # ---- four weeks against the four before
    four = out["four_weeks"]
    for key in ("views", "rest_views", "new_subs", "unsubs", "sales", "revenue", "ad_revenue"):
        vals = [v for v in col(key)]
        if len(vals) >= 8 and all(v is not None for v in vals[-8:]):
            last, before = sum(vals[-4:]), sum(vals[-8:-4])
            band = max(before * rules["noise_pct"] / 100.0, 2 * math.sqrt(max(last + before, 1)))
            four[key] = {"last_4": whole(last), "before_4": whole(before),
                         "change_pct": int(round((last - before) / before * 100)) if before else None,
                         "read": "no clear change" if abs(last - before) <= band
                                 else ("up" if last > before else "down")}
    if len(series) >= 8 and all(r.get("views") and r.get("new_subs") is not None for r in series[-8:]):
        a = sum(r["new_subs"] for r in series[-4:]) / sum(r["views"] for r in series[-4:]) * 1000
        b = sum(r["new_subs"] for r in series[-8:-4]) / sum(r["views"] for r in series[-8:-4]) * 1000
        four["signups_per_1000"] = {"last_4": round(a, 2), "before_4": round(b, 2),
                                    "change_pct": int(round((a - b) / b * 100)) if b else None}
        if b and a <= 0.7 * b:
            flags.append("Sign-ups per 1,000 views fell from %.2f to %.2f between the two four-week blocks: "
                         "fewer visitors are joining the list, apart from any change in traffic." % (b, a))

    # ---- pages
    if pages:
        signup_rows = read_csv(paths["page-signups"], ["path", "signups"]) if paths["page-signups"] else []
        per_page = {r["path"]: num(r["signups"]) for r in signup_rows if num(r["signups"]) is not None}
        if per_page:
            window = {}
            for r in page_rows:
                v = num(r.get("views"))
                if v is not None and parse_date(r.get("week_start")) in weeks:
                    window[r["path"]] = window.get(r["path"], 0) + v
            site_rate = None
            if sum(window.values()):
                site_rate = sum(per_page.values()) / sum(window.values()) * 1000
            busy = median([p["views"] for p in pages])
            for p in pages:
                n = per_page.get(p["path"])
                v = window.get(p["path"])
                if n is None or not v:
                    continue
                p["signups"] = whole(n)
                p["signups_per_1000"] = round(n / v * 1000, 2)
                if n < rules["min_signups_per_page"]:
                    p["signup_read"] = "too few to call"
                elif site_rate and p["signups_per_1000"] >= 1.5 * site_rate:
                    p["signup_read"] = "signs people up well"
                elif site_rate and p["signups_per_1000"] <= 0.5 * site_rate and p["views"] >= busy:
                    p["signup_read"] = "busy page, few sign-ups"
                else:
                    p["signup_read"] = "about the site rate"
                # a busy page with no sign-ups at all is the clearest case
            for p in pages:
                if p["path"] not in per_page and p["views"] >= busy and site_rate:
                    p["signup_read"] = "busy page, no sign-ups recorded"
        home["pages"] = pages
        if dropped:
            home["dropped"] = dropped
        top = pages[0]
        if series and series[-1].get("views"):
            share = pct(top["views"], series[-1]["views"])
            home["top_page_share_pct"] = share
            if share and share >= 25:
                flags.append("%s made %s%% of the week's views. A site that leans on one page moves with that page."
                             % (top["title"], whole(share)))
        for p in pages:
            if p["state"] == "spiking":
                flags.append("%s is spiking: %s views against a usual %s. Spikes fade within weeks, so the sign-up "
                             "form and the links on that page matter now." % (p["title"], p["views"], p["usual"]))
            elif p["state"] == "slipping":
                flags.append("%s is slipping: its last four weeks sit at least 20%% under the four before, with no "
                             "spike to explain it. A candidate for a refresh." % p["title"])

    # ---- channels
    if paths["channels"]:
        rows = read_csv(paths["channels"], ["week_start", "channel", "sessions"])
        chan = {}
        for r in rows:
            d, v = parse_date(r["week_start"]), num(r["sessions"])
            if d and v is not None and r["channel"]:
                chan.setdefault(r["channel"], {})[d] = chan.get(r["channel"], {}).get(d, 0) + v
        cweeks = sorted({d for c in chan.values() for d in c})
        if asof:
            cweeks = [w for w in cweeks if w + datetime.timedelta(days=6) <= asof]
        if cweeks:
            last = cweeks[-1]
            total = sum(c.get(last, 0) for c in chan.values())
            items = []
            for name, c in chan.items():
                vals = [c.get(w, 0) for w in cweeks]
                r = read_count(vals[-1], vals[:-1], rules)
                items.append({"name": name, "visits": r["value"], "share_pct": pct(vals[-1], total),
                              "usual": r["usual"], "change_pct": r["change_pct"], "read": r["read"]})
            items.sort(key=lambda i: -(i["visits"] or 0))
            home["channels"] = items
            for it in items:
                if it["read"] == "below usual" and (it["share_pct"] or 0) >= 10:
                    flags.append("%s visits are below usual: %s against a usual %s."
                                 % (it["name"], it["visits"], it["usual"]))

    # ---- social platforms
    if paths["social"]:
        rows = read_csv(paths["social"], ["week_start", "platform", "metric", "value"])
        soc, order = {}, []
        for r in rows:
            d, v = parse_date(r["week_start"]), num(r["value"])
            if d and v is not None and r["platform"] and r["metric"]:
                key = (r["platform"], r["metric"])
                if key not in soc:
                    order.append(key)
                soc.setdefault(key, {})[d] = soc.get(key, {}).get(d, 0) + v
        sweeks = sorted({d for one in soc.values() for d in one})
        if asof:
            sweeks = [w for w in sweeks if w + datetime.timedelta(days=6) <= asof]
        if sweeks:
            last = sweeks[-1]
            platforms = {}
            for plat, metric in order:
                one = soc[(plat, metric)]
                if last not in one:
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
                home["social"] = [{"platform": name, "state": "connected", "metrics": m}
                                  for name, m in platforms.items()]

    # ---- sign-ups
    lst = {}
    if totals:
        lst["total"] = totals[-1]
    if series and series[-1].get("new_subs") is not None:
        lst["new"] = series[-1]["new_subs"]
        lst["unsubs"] = series[-1].get("unsubs")
    for table, key, name_key in (("signup-sources", "by_source", "channel"), ("forms", "by_form", "form")):
        if not paths[table]:
            continue
        items, started, confirmed = share_table(read_csv(paths[table], [name_key, "started"], ["confirmed"]),
                                                name_key, rules)
        if not items:
            continue
        lst[key] = items
        if key == "by_source":
            lst["started"], lst["confirmed"] = started, confirmed
            lst["confirm_pct"] = pct(confirmed, started)
            lst["confirm_range"] = wilson(confirmed, started)
            unknown = sum(i["started"] for i in items
                          if any(w in i["name"].lower() for w in rules["unattributed_names"]))
            lst["unattributed_pct"] = pct(unknown, started)
            t = {"key": "confirm_pct", "label": "Sign-ups that confirm", "value": lst["confirm_pct"],
                 "unit": "%", "usual": None, "change_pct": None, "grade": "Measured",
                 "read": "", "note": "Likely range %s%% to %s%%." % tuple(lst["confirm_range"])}
            tiles.append(t)
            if lst["confirm_pct"] is not None and lst["confirm_pct"] < 70 and started >= rules["min_starts"]:
                flags.append("%s%% of sign-ups confirm (likely range %s%% to %s%%). The rest asked for the "
                             "download and never joined the list." % ((whole(lst["confirm_pct"]),) + tuple(lst["confirm_range"])))
            if lst["unattributed_pct"] and lst["unattributed_pct"] >= 25:
                flags.append("%s%% of sign-ups have no source recorded, so where they came from is unknown."
                             % whole(lst["unattributed_pct"]))
    if lst:
        home["list"] = lst

    # ---- emails
    if paths["emails"]:
        rows = read_csv(paths["emails"], ["sent", "recipients"], ["subject", "opens", "clicks", "unsubscribes"])
        emails = []
        for r in rows:
            n = num(r["recipients"])
            d = parse_date(r["sent"])
            if not n or not d:
                continue
            emails.append({"sent": d.isoformat(), "subject": r.get("subject", ""),
                           "recipients": whole(n), "open_pct": pct(num(r.get("opens")), n),
                           "click_pct": pct(num(r.get("clicks")), n),
                           "clicks": whole(num(r.get("clicks"))),
                           "unsubs": whole(num(r.get("unsubscribes")))})
        emails.sort(key=lambda e: e["sent"], reverse=True)
        if emails:
            home.setdefault("list", {})["emails"] = emails[:8]
            usual_click = median([e["click_pct"] for e in emails[1:9]])
            if usual_click is not None and emails[0]["click_pct"] is not None:
                home["list"]["usual_click_pct"] = round(usual_click, 1)

    # ---- sales, ads and the funnel
    sl = {}
    if sales and len(series) >= 1:
        last4 = series[-4:]
        n = sum(r.get("sales") or 0 for r in last4)
        rev = sum(r.get("revenue") or 0 for r in last4)
        views4 = sum(r.get("views") or 0 for r in last4)
        sl["weeks_counted"] = len(last4)
        sl["sales"] = whole(n)
        sl["revenue"] = whole(rev)
        if views4:
            sl["revenue_per_1000_views"] = round(rev / views4 * 1000, 2)
        tiles.append({"key": "sales", "label": "Product sales, last %d weeks" % len(last4),
                      "value": whole(n), "usual": None, "change_pct": None, "read": "", "grade": "Measured"})
    if ads:
        last4w = weeks[-4:]
        rev = sum(ads.get(w, {}).get("ad_revenue", 0) for w in last4w)
        sess = sum(ads.get(w, {}).get("sessions", 0) or site.get(w, {}).get("sessions", 0) for w in last4w)
        sl["ad_revenue"] = whole(rev)
        if sess:
            sl["session_rpm"] = round(rev / sess * 1000, 2)
    if paths["funnel"]:
        rows = read_csv(paths["funnel"], ["stage"], ["count"])
        stages, prev = [], None
        for r in rows:
            if not r["stage"]:
                continue
            c = num(r.get("count"))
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
        if stages:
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


def next_peak(peak, today):
    """The next time last year's peak day comes round, on or after today."""
    for year in (today.year, today.year + 1):
        try:
            d = peak.replace(year=year)
        except ValueError:          # 29 February
            d = peak.replace(year=year, day=28)
        if d >= today:
            return d
    return None


def fmt_int(n):
    return "{:,}".format(int(round(n)))


def score_ideas(path, rules, today, typical_reel=None):
    ir = rules["ideas"]
    w = ir["weights"]
    rows = read_csv(path, ["idea"], [
        "search_term", "google_interest", "google_trend", "seasonal", "google_peak",
        "shorts_typical_views", "long_typical_views", "youtube_typical_views", "pinterest",
        "own_reel", "own_reel_plays", "typical_reel_plays", "status",
        "own_page", "own_page_views", "ties_to"])
    if not rows:
        raise BadInput("%s has no ideas in it." % os.path.basename(path))
    items = []
    for r in rows:
        if not r.get("idea"):
            continue
        why, signals = [], []
        made_text = " ".join([r.get("status", ""), r.get("own_reel", "")]).lower()
        made = any(word in made_text for word in ir["made_words"])

        # search demand
        g = num(r.get("google_interest"))
        trend = (r.get("google_trend") or "").strip().lower()
        g_share = step(g, ir["google_steps"])
        if g_share:
            g_share = max(0.0, min(1.0, g_share + ir["google_trend_adjust"].get(trend, 0)))
        if g is None:
            why.append("No Google reading.")
        elif g_share == 0:
            why.append("Too few Google searches to measure.")
        else:
            words = {"rising": "rising", "falling": "cooling off from their peak", "steady": "steady"}
            why.append("Google searches are %s." % words.get(trend, "measurable"))
        signals.append({"name": "Google", "value": ("%s, index %s" % (trend or "no trend", whole(g))) if g is not None else "no reading"})

        # Pinterest
        p = num(r.get("pinterest"))
        p_share = step(p, ir["pinterest_steps"])
        why.append("Pinterest index %s." % whole(p) if p is not None else "Pinterest: too few searches to track.")
        signals.append({"name": "Pinterest", "value": str(whole(p)) if p is not None else "too few to track"})

        # video appetite
        shorts, long_ = num(r.get("shorts_typical_views")), num(r.get("long_typical_views"))
        any_video = num(r.get("youtube_typical_views"))
        best = max([v for v in (shorts, long_, any_video) if v is not None] or [0]) or None
        v_share = step(best, ir["video_steps"])
        fmt = ""
        if shorts is not None and long_ is not None:
            fmt = "Shorts" if shorts >= long_ else "Long video"
            why.append("On YouTube, %s do better (a typical Short gets %s views, a typical long video %s)."
                       % ("Shorts" if fmt == "Shorts" else "long videos", fmt_int(shorts), fmt_int(long_)))
        elif best:
            why.append("A typical YouTube video on it gets %s views." % fmt_int(best))
        signals.append({"name": "YouTube", "value": fmt_int(best) + " typical views" if best else "no reading"})

        # own proof
        plays = num(r.get("own_reel_plays"))
        typical = num(r.get("typical_reel_plays")) or typical_reel
        own = 0.0
        if plays is not None and typical:
            ratio = plays / typical
            own += step(ratio, ir["own_reel_steps"])
            name = (r.get("own_reel") or "a similar reel").split("(")[0].strip()
            why.append("Your closest reel, %s, got %s plays (%.1fx your typical reel)."
                       % (name, fmt_int(plays), ratio))
            signals.append({"name": "Own reel", "value": "%.1fx typical" % ratio})
        elif plays is not None:
            why.append("Your closest reel got %s plays; no typical figure was given to compare it with." % fmt_int(plays))
        else:
            why.append("No similar reel yet on your Instagram.")
        page_views = num(r.get("own_page_views"))
        if page_views:
            own += ir["own_page_share"]
            why.append("Your page %s already draws %s views a week."
                       % (r.get("own_page") or "on the same theme", fmt_int(page_views)))
            signals.append({"name": "Own page", "value": fmt_int(page_views) + " views a week"})
        own = min(own, 1.0)

        # business value
        ties = [t.strip().lower() for t in (r.get("ties_to") or "").replace("+", ",").split(",") if t.strip()]
        value = min(1.0, ir["value_per_tie"] * len(ties))
        if ties:
            why.append("Ties to: %s." % ", ".join(ties))

        score = (w["google"] * g_share + w["pinterest"] * p_share + w["video"] * v_share
                 + w["own"] * own + w["value"] * value)
        score = int(round(score))

        # season
        publish_by = None
        seasonal = (r.get("seasonal") or "").strip().lower() in ("yes", "y", "true", "1")
        peak = parse_date(r.get("google_peak"))
        verdict = "Strong bet" if score >= ir["strong_score"] else "Worth testing" if score >= ir["test_score"] else "Low demand"
        if seasonal and peak:
            upcoming = next_peak(peak, today)
            by = upcoming - datetime.timedelta(days=ir["lead_days"])
            publish_by = by.isoformat()
            days_to_peak = (upcoming - today).days
            when = "%s %d" % (MONTHS[peak.month - 1], peak.day)
            worth = score >= ir["seasonal_min_score"]
            if days_to_peak < ir["late_days"]:
                if worth:
                    verdict = "Late this season"
                why.insert(0, "Seasonal: searches peaked around %s last year, %d days from now. That is too close "
                              "for a new post to be found in search this year. A reel or an email is still on time, "
                              "and a post published now is in place for next year." % (when, days_to_peak))
            elif today > by:
                if worth:
                    verdict = "Make now"
                why.insert(0, "Seasonal: searches peaked around %s last year, %d days from now. That is inside the "
                              "%d-day lead time, so every week counts." % (when, days_to_peak, ir["lead_days"]))
            elif (by - today).days <= ir["make_now_days"]:
                if worth:
                    verdict = "Make now"
                why.insert(0, "Seasonal: searches peaked around %s last year. Publish by %s to be found in time."
                           % (when, publish_by))
            else:
                if days_to_peak > 300 and worth:
                    verdict = "Next season"
                why.insert(0, "Seasonal: searches peak around %s. Publish by %s." % (when, publish_by))
        if made:
            verdict = "Already made"
            why.insert(0, "This looks like something already posted. Check before making it again.")

        items.append({"idea": r["idea"], "search_term": r.get("search_term", ""), "verdict": verdict,
                      "score": score, "why": " ".join(why), "publish_by": publish_by, "format": fmt,
                      "seasonal": seasonal, "signals": signals,
                      "parts": {"google": round(w["google"] * g_share, 1),
                                "pinterest": round(w["pinterest"] * p_share, 1),
                                "video": round(w["video"] * v_share, 1),
                                "own": round(w["own"] * own, 1),
                                "value": round(w["value"] * value, 1)}})
    order = {"Make now": 0, "Strong bet": 1, "Worth testing": 2, "Late this season": 3,
             "Next season": 4, "Low demand": 5, "Already made": 6}
    items.sort(key=lambda i: (order[i["verdict"]], -i["score"], i["idea"].lower()))
    for n, it in enumerate(items, 1):
        it["rank"] = n
    return {"kind": "ideas", "schema": 1, "computed": "script", "scored": today.isoformat(),
            "weights": w, "home": {"scored": today.isoformat(), "items": items}}


# ---------------------------------------------------------------- selftest

def selftest():
    import tempfile
    rules = load_rules()
    assert num("3,224") == 3224 and num("N/A") is None and num("45%") == 45
    assert median([5, 1, 3]) == 3 and median([1, 2, 3, 4]) == 2.5
    assert wilson(14, 36) == [25, 55], wilson(14, 36)
    assert week_label(datetime.date(2026, 9, 27)) == "Sep 27 to Oct 3"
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
        with open(os.path.join(d, "ideas.csv"), "w", encoding="utf-8") as f:
            f.write("idea,google_interest,google_trend,pinterest,shorts_typical_views,long_typical_views\n")
            f.write("Test fritters,45,Steady,30,40000,120000\n")
        res = score_ideas(os.path.join(d, "ideas.csv"), rules, datetime.date(2026, 6, 1))
        it = res["home"]["items"][0]
        assert it["score"] == 60 and it["verdict"] == "Strong bet" and it["format"] == "Long video", it
    print("selftest OK")


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="kitchen-analytics: weekly snapshot and ideas score")
    ap.add_argument("mode", nargs="?", choices=["week", "ideas"])
    ap.add_argument("--in", dest="src")
    ap.add_argument("--out")
    ap.add_argument("--asof", help="last day of the newest complete week, YYYY-MM-DD")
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
        if a.mode == "week":
            asof = parse_date(a.asof) if a.asof else None
            if a.asof and not asof:
                raise BadInput("--asof must look like 2026-11-21")
            result = build_week(a.src, rules, asof)
        else:
            today = parse_date(a.today) if a.today else datetime.date.today()
            if not today:
                raise BadInput("--today must look like 2026-11-29")
            result = score_ideas(a.src, rules, today, a.typical_reel)
        text = json.dumps(result, indent=1, ensure_ascii=False)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(text + "\n")
            print("wrote %s" % a.out)
        else:
            print(text)
        return 0
    except BadInput as e:
        print("analyze.py: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
