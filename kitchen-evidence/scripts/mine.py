#!/usr/bin/env python3
"""Rank real hooks from a table, bucket them by pattern, count benefit words.

Adapted from mine_hooks.py in Ootto-AI/claude-content-skills (MIT License,
Copyright (c) 2026 Ootto). See THIRD_PARTY_NOTICES.md at the repo root for
the full notice. What changed: the patterns, the word list and the metric
rules now come from ../references/vocabulary.json, one set per platform; the
metric is picked by rule, not by guessing; fear, shame, hype, food-negative
and clinical patterns go to a re-engineer bucket; headers match ignoring
case, spacing and punctuation; every row stays in the ranking, with the top
rows, the bottom quartile and each pattern's standing written beside it;
failures exit with a clear message.

This is the mechanical half of mining. Writing new hooks from the patterns is
the skill's job (kitchen-evidence/SKILL.md, through the writing floor).

  mine.py <csv or snapshot.json> --platform <pinterest|instagram-reel> [--hook <column>] [--metric <column>] [--top N] [--out <path>]
  mine.py --selftest

Every row is ranked and counted. --top only limits the rows written under
"top". A .json input is a list of records, such as a results snapshot.

Standard library only.
"""
import argparse
import csv
import io
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_VOCAB = HERE.parent / "references" / "vocabulary.json"
PLATFORMS = ("pinterest", "instagram-reel")

EXIT_USAGE = 2      # bad arguments
EXIT_INPUT = 3      # file missing, empty, or columns not found
EXIT_VOCAB = 4      # vocabulary.json missing or malformed
EXIT_OUTPUT = 5     # output path not writable


class MineError(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


# ---------- small helpers ----------

def norm_header(name):
    """'Outbound clicks ', 'outbound_clicks' and 'OUTBOUND-CLICKS' are one column (E11)."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def norm_text(text):
    text = (text or "").replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", text).strip()


def parse_num(value):
    """'64.8k' -> 64800, '3.1M' -> 3100000, '1,234' -> 1234, '12 min' -> 12. No digit -> None (row skipped).

    k, m and b count only when they sit right after the digits and end the
    word, so the m of 'min' or 'months' is never read as millions."""
    s = str(value if value is not None else "").strip().lower().replace(",", "")
    m = re.search(r"(-?\d+(?:\.\d+)?)(?:([kmb])(?![a-z]))?", s)
    if not m:
        return None
    mult = {"k": 1_000, "m": 1_000_000, "b": 1_000_000_000}.get(m.group(2) or "", 1)
    return float(m.group(1)) * mult


def find_column(fields, aliases):
    """First header whose normalised form equals a normalised alias, in alias order."""
    by_norm = {}
    for f in fields:
        by_norm.setdefault(norm_header(f), f)
    for alias in aliases:
        hit = by_norm.get(norm_header(alias))
        if hit is not None:
            return hit
    return None


# ---------- vocabulary ----------

def load_vocab(path):
    path = Path(path)
    if not path.is_file():
        raise MineError(f"vocabulary file not found: {path}", EXIT_VOCAB)
    try:
        vocab = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise MineError(f"vocabulary file is not valid JSON: {path} ({e})", EXIT_VOCAB)
    try:
        for p in PLATFORMS:
            plat = vocab["platforms"][p]
            plat["hook_columns"], plat["patterns"], plat["metric_rule"], plat["fallback_pattern"]
            for pat in plat["patterns"]:
                if pat["regex"]:
                    re.compile(pat["regex"])
        for pat in vocab["reengineer"]["patterns"]:
            re.compile(pat["regex"])
        list(vocab["benefit_words"])
    except (KeyError, TypeError) as e:
        raise MineError(f"vocabulary file is missing a required key: {e} ({path})", EXIT_VOCAB)
    except re.error as e:
        raise MineError(f"vocabulary file has a bad pattern: {e} ({path})", EXIT_VOCAB)
    return vocab


# ---------- reading the table ----------

def read_csv(path):
    path = Path(path)
    if not path.is_file():
        raise MineError(f"file not found: {path}", EXIT_INPUT)
    raw = path.read_bytes()
    if not raw.strip():
        raise MineError(f"file is empty: {path}", EXIT_INPUT)
    try:
        text, encoding = raw.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        text, encoding = raw.decode("latin-1"), "latin-1"
    reader = csv.DictReader(io.StringIO(text, newline=""))   # keeps a line break inside a quoted cell
    fields = [f for f in (reader.fieldnames or []) if f is not None]
    rows = list(reader)
    if not fields:
        raise MineError(f"file is empty: {path}", EXIT_INPUT)
    if not rows:
        raise MineError(f"file has a header row but no data rows: {path}", EXIT_INPUT)
    return fields, rows, encoding


def read_json(path):
    """A list of flat records, such as a results snapshot: each record becomes a
    row. A "metrics" object is opened up (its plays become the plays column);
    any other nested object keeps its own name in front, so a grade never
    passes for a number."""
    path = Path(path)
    if not path.is_file():
        raise MineError(f"file not found: {path}", EXIT_INPUT)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise MineError(f"file is not valid JSON: {path} ({e})", EXIT_INPUT)
    if isinstance(data, dict):
        lists = [v for v in data.values() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v)]
        data = lists[0] if len(lists) == 1 else None
    if not (isinstance(data, list) and data and all(isinstance(x, dict) for x in data)):
        raise MineError(f"file is not a list of records: {path}. A snapshot is a list with one "
                        "record per reel or pin.", EXIT_INPUT)
    fields, rows = [], []
    for rec in data:
        flat = {}
        for key, value in rec.items():
            if isinstance(value, dict):
                for inner, v in value.items():
                    if not isinstance(v, (dict, list)):
                        flat[str(inner) if norm_header(key) == "metrics" else f"{key} {inner}"] = v
            elif not isinstance(value, list):
                flat[str(key)] = value
        rows.append({k: "" if v is None else str(v) for k, v in flat.items()})
        fields += [k for k in flat if k not in fields]
    return fields, rows, "utf-8"


def read_table(path):
    return read_json(path) if str(path).lower().endswith(".json") else read_csv(path)


# ---------- metric rule ----------

def choose_metric(fields, rule, forced=None):
    """Return a dict describing how each row is scored."""
    if forced:
        col = find_column(fields, [forced])
        if col is None:
            raise MineError(
                f"--metric names a column that is not in the file: {forced!r}. "
                f"Headers found: {', '.join(fields)}", EXIT_INPUT)
        order, grade = "desc", "from source rung"
        for c in rule.get("columns", []):
            if norm_header(col) in {norm_header(a) for a in c["aliases"]}:
                order, grade = c["order"], c["grade"]
        return {"rule": "--metric", "metric": col, "columns": [col], "order": order, "grade": grade}

    if rule["kind"] == "sum_then_first_present":
        present = []
        for c in rule["sum"]["columns"]:
            col = find_column(fields, c["aliases"])
            if col:
                present.append(col)
        if present:
            s = rule["sum"]
            return {"rule": "sum", "metric": s["metric"], "columns": present,
                    "order": s["order"], "grade": s["grade"]}
    elif rule["kind"] != "first_present":
        raise MineError(f"vocabulary metric rule kind not known: {rule['kind']}", EXIT_VOCAB)

    for c in rule["columns"]:
        col = find_column(fields, c["aliases"])
        if col:
            return {"rule": "first_present", "metric": c["metric"], "columns": [col],
                    "order": c["order"], "grade": c["grade"]}

    wanted = [c["metric"] for c in rule.get("sum", {}).get("columns", [])] + \
             [c["metric"] for c in rule["columns"]]
    raise MineError(
        f"no metric column found. Looked for: {', '.join(wanted)}. "
        f"Headers found: {', '.join(fields)}. Pass --metric <column> to name one.", EXIT_INPUT)


def score_row(row, metric):
    total, seen = 0.0, False
    for col in metric["columns"]:
        v = parse_num(row.get(col))
        if v is not None:
            total += v
            seen = True
    return total if seen else None


# ---------- patterns and words ----------

def match_patterns(hook, plat, vocab):
    h = norm_text(hook).lower()
    hits = []
    for pat in vocab["reengineer"]["patterns"]:
        if re.search(pat["regex"], h):
            hits.append((pat["name"], True))
    for pat in plat["patterns"]:
        if pat["regex"] and re.search(pat["regex"], h):
            hits.append((pat["name"], False))
    if not any(not r for _, r in hits):
        hits.append((plat["fallback_pattern"], False))
    return hits


def benefit_words(hook, words):
    h = " " + re.sub(r"[-\s]+", " ", norm_text(hook).lower()) + " "
    found = []
    for w in words:
        key = re.sub(r"[-\s]+", " ", w.lower())
        if re.search(r"(?<![a-z])" + re.escape(key) + r"(?![a-z])", h):
            found.append(w)
    return found


def quartiles(values):
    if not values:
        return {"median": None, "q1": None, "q3": None}
    if len(values) == 1:
        return {"median": values[0], "q1": values[0], "q3": values[0]}
    q1, q2, q3 = statistics.quantiles(values, n=4, method="inclusive")
    return {"median": q2, "q1": q1, "q3": q3}


# ---------- the miner ----------

def choose_hook(fields, plat, forced=None):
    """The hook column: the one --hook names (matched like any header), else the platform's list."""
    if forced:
        col = find_column(fields, [forced])
        if col is None:
            raise MineError(
                f"--hook names a column that is not in the file: {forced!r}. "
                f"Headers found: {', '.join(fields)}", EXIT_INPUT)
        return col
    return find_column(fields, plat["hook_columns"])


def mine(fields, rows, platform, vocab, metric_name=None, top=None, source="", hook_name=None):
    plat = vocab["platforms"][platform]
    hook_col = choose_hook(fields, plat, hook_name)
    if hook_col is None:
        raise MineError(
            f"no hook column found. Looked for: {', '.join(plat['hook_columns'])}. "
            f"Headers found: {', '.join(fields)}", EXIT_INPUT)
    metric = choose_metric(fields, plat["metric_rule"], metric_name)

    scored, skipped = [], []
    for i, row in enumerate(rows, start=2):  # line 1 is the header
        hook = norm_text(row.get(hook_col))
        if not hook:
            skipped.append({"line": i, "reason": "no hook text"})
            continue
        value = score_row(row, metric)
        if value is None:
            skipped.append({"line": i, "reason": f"no number in {', '.join(metric['columns'])}"})
            continue
        hits = match_patterns(hook, plat, vocab)
        primary = hits[0]
        scored.append({
            "hook": hook,
            "metric": value,
            "patterns": [n for n, _ in hits],
            "primary": primary[0],
            "reengineer": primary[1],
            "benefit_words": benefit_words(hook, vocab["benefit_words"]),
            "words": len(hook.split()),
            "line": i,
        })

    if not scored:
        raise MineError("no usable rows: every row was skipped. "
                        f"Skipped: {len(skipped)}", EXIT_INPUT)

    reverse = metric["order"] == "desc"
    scored.sort(key=lambda d: d["metric"], reverse=reverse)
    for rank, d in enumerate(scored, 1):
        d["rank"] = rank
    stats = quartiles(sorted(d["metric"] for d in scored))

    # Every row stays in the ranking and the counts. --top only limits "top".
    quarter = len(scored) // 4
    winners, laggards = scored[:quarter], scored[len(scored) - quarter:] if quarter else []
    shown = scored[:top] if top else scored

    buckets, reengineer = defaultdict(list), defaultdict(list)
    for d in scored:
        (reengineer if d["reengineer"] else buckets)[d["primary"]].append(d["rank"])
    words = Counter(w for d in scored for w in d["benefit_words"])

    patterns = []
    for name in list(buckets) + list(reengineer):
        own = [d for d in scored if d["primary"] == name]
        in_top = sum(1 for d in winners if d["primary"] == name)
        in_bottom = sum(1 for d in laggards if d["primary"] == name)
        patterns.append({
            "name": name,
            "reengineer": name in reengineer,
            "n": len(own),
            "median": statistics.median(d["metric"] for d in own),
            "in_top_quartile": in_top,
            "in_bottom_quartile": in_bottom,
            "top_quartile_share_pct": round(in_top / quarter * 100, 1) if quarter else None,
            "bottom_quartile_share_pct": round(in_bottom / quarter * 100, 1) if quarter else None,
        })
    # best standing first: most of the top quartile, then the better median, then the more examples
    patterns.sort(key=lambda p: (-(p["top_quartile_share_pct"] or 0),
                                 -p["median"] if reverse else p["median"], -p["n"], p["name"]))

    return {
        "source": source,
        "platform": platform,
        "hook_column": hook_col,
        "metric": metric,
        "rows": {"read": len(rows), "ranked": len(scored), "shown": len(shown), "skipped": len(skipped),
                 "quartile": quarter},
        "stats": stats,
        "patterns": patterns,
        "top": shown,
        "laggards": laggards,
        "ranked": scored,
        "buckets": dict(sorted(buckets.items(), key=lambda kv: -len(kv[1]))),
        "reengineer": dict(sorted(reengineer.items(), key=lambda kv: -len(kv[1]))),
        "benefit_word_frequency": words.most_common(20),
        "skipped_rows": skipped,
    }


def report(res):
    m = res["metric"]
    lines = [
        f"platform      : {res['platform']}",
        f"hook column   : {res['hook_column']}",
        f"metric        : {m['metric']} ({', '.join(m['columns'])}; {m['order']}; grade {m['grade']})",
        f"rows          : {res['rows']['read']} read, {res['rows']['ranked']} ranked, "
        f"{res['rows']['skipped']} skipped, {res['rows']['shown']} written under top, "
        f"{len(res['laggards'])} under laggards",
        f"median        : {res['stats']['median']}  (q1 {res['stats']['q1']}, q3 {res['stats']['q3']})",
        "",
        f"patterns (offerable), best standing first; a quartile is {res['rows']['quartile']} rows:",
    ]
    by_rank = {d["rank"]: d for d in res["ranked"]}

    def line(p):
        share = ("too few rows for quartiles" if p["top_quartile_share_pct"] is None else
                 f"{p['top_quartile_share_pct']}% of the top quartile, {p['bottom_quartile_share_pct']}% of the bottom")
        first = by_rank[(res["reengineer"] if p["reengineer"] else res["buckets"])[p["name"]][0]]
        return f"  {p['name']:20s} n {p['n']:3d}   median {p['median']}   {share}   e.g. {first['hook'][:60]!r}"

    lines += [line(p) for p in res["patterns"] if not p["reengineer"]]
    if res["reengineer"]:
        lines.append("re-engineer (logged, never a skeleton):")
        lines += [line(p) for p in res["patterns"] if p["reengineer"]]
    words = ", ".join(f"{w} ({n})" for w, n in res["benefit_word_frequency"][:12]) or "none"
    lines.append(f"benefit words : {words}")
    return "\n".join(lines)


# ---------- self-test (used by /kitchen setup check 8) ----------

def selftest(vocab_path=DEFAULT_VOCAB):
    vocab = load_vocab(vocab_path)
    fields = ["Pin Title ", "Impressions", "Saves", "outbound_clicks"]
    rows = [
        {"Pin Title ": "3-Ingredient Banana Pancakes", "Impressions": "12.5k", "Saves": "410", "outbound_clicks": "96"},
        {"Pin Title ": "12 Lunchbox Ideas for Toddlers", "Impressions": "8,200", "Saves": "300", "outbound_clicks": "140"},
        {"Pin Title ": "Stop Making This Breakfast Mistake", "Impressions": "1.1M", "Saves": "20", "outbound_clicks": "12"},
        {"Pin Title ": "Healthy Banana Muffins for Toddlers", "Impressions": "900", "Saves": "45", "outbound_clicks": "n/a"},
    ]
    res = mine(fields, rows, "pinterest", vocab)
    assert res["hook_column"] == "Pin Title ", res["hook_column"]
    assert res["metric"]["columns"] == ["outbound_clicks"], res["metric"]
    assert res["rows"]["skipped"] == 1, res["rows"]
    assert res["ranked"][0]["hook"] == "12 Lunchbox Ideas for Toddlers"
    assert "warning-fear" in res["reengineer"], res["reengineer"]
    assert parse_num("64.8k") == 64_800 and parse_num("3.1M") == 3_100_000 and parse_num("n/a") is None
    assert parse_num("12 min") == 12 and len(res["ranked"]) == 3 and res["top"] == res["ranked"]
    hits = match_patterns("These muffins never last the week", vocab["platforms"]["pinterest"], vocab)
    assert not hits[0][1], hits
    print("selftest OK")
    return 0


# ---------- command line ----------

def main(argv=None):
    ap = argparse.ArgumentParser(prog="mine.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--platform", choices=PLATFORMS)
    ap.add_argument("--hook", help="the hook column by name, for example Title or Overlay")
    ap.add_argument("--metric")
    ap.add_argument("--top", type=int)
    ap.add_argument("--out")
    ap.add_argument("--vocab", default=str(DEFAULT_VOCAB), help=argparse.SUPPRESS)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)

    try:
        if args.selftest:
            return selftest(args.vocab)
        if not args.csv:
            ap.print_usage(sys.stderr)
            print("mine.py: error: a CSV or snapshot path is required", file=sys.stderr)
            return EXIT_USAGE
        if not args.platform:
            print("mine.py: error: --platform is required (pinterest or instagram-reel)", file=sys.stderr)
            return EXIT_USAGE
        if args.top is not None and args.top < 1:
            print("mine.py: error: --top must be 1 or more", file=sys.stderr)
            return EXIT_USAGE

        vocab = load_vocab(args.vocab)
        fields, rows, encoding = read_table(args.csv)
        res = mine(fields, rows, args.platform, vocab, args.metric, args.top, source=str(args.csv),
                   hook_name=args.hook)
        res["encoding"] = encoding

        out = Path(args.out) if args.out else Path(args.csv).with_suffix(".mined.json")
        try:
            out.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        except OSError as e:
            raise MineError(f"output path not writable: {out} ({e.strerror})", EXIT_OUTPUT)
        print(report(res))
        print(f"\nwritten: {out}")
        return 0
    except MineError as e:
        print(f"mine.py: error: {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main())
