#!/usr/bin/env python3
"""Tests for mine.py. Run by hand before a release:

    python3 kitchen-evidence/scripts/test_mine.py

Standard library unittest. Every fixture is synthetic (H10).
"""
import csv
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folder (it is synced to the repo)
sys.path.insert(0, str(HERE))
import mine  # noqa: E402

FIX = HERE / "fixtures"
VOCAB = HERE.parent / "references" / "vocabulary.json"
FLOOR = HERE.parent.parent / "kitchen-hooks" / "references" / "hook-writing-floor.md"
GATES = FIX / "gates.txt"


def run_cli(*args):
    return subprocess.run([sys.executable, str(HERE / "mine.py"), *map(str, args)],
                          capture_output=True, text=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.vocab = mine.load_vocab(VOCAB)

    def tearDown(self):
        self.tmp.cleanup()

    def csv_file(self, name, header, rows, encoding="utf-8"):
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(header)
        w.writerows(rows)
        path = self.dir / name
        path.write_bytes(buf.getvalue().encode(encoding))
        return path

    def mine_file(self, path, platform, **kw):
        fields, rows, _ = mine.read_csv(path)
        return mine.mine(fields, rows, platform, self.vocab, **kw)


class ColumnDetection(Base):
    def test_pinterest_fixture(self):
        res = self.mine_file(FIX / "pinterest.csv", "pinterest")
        self.assertEqual(res["hook_column"], "Pin title")
        self.assertEqual(res["metric"]["columns"], ["Outbound clicks"])

    def test_instagram_fixture(self):
        res = self.mine_file(FIX / "instagram.csv", "instagram-reel")
        self.assertEqual(res["hook_column"], "Hook")
        self.assertEqual(res["metric"]["columns"], ["Shares", "Saves", "Follows"])

    def test_messy_headers_fixture(self):
        res = self.mine_file(FIX / "messy-headers.csv", "pinterest")
        self.assertEqual(res["hook_column"], " PIN TITLE ")
        self.assertEqual(res["metric"]["columns"], ["outbound_clicks "])

    def test_header_matching_ignores_case_spacing_punctuation(self):
        """E11: 'Outbound clicks ', 'outbound_clicks' and 'OUTBOUND-CLICKS' are one column."""
        for header in ("Outbound clicks ", "outbound_clicks", "OUTBOUND-CLICKS", " Outbound.Clicks"):
            with self.subTest(header=header):
                path = self.csv_file("h.csv", ["pin_title", header], [["Easy Oat Bars", "12"]])
                res = self.mine_file(path, "pinterest")
                self.assertEqual(res["metric"]["columns"], [header])
                self.assertEqual(res["hook_column"], "pin_title")


class MetricRules(Base):
    PIN_ORDER = ["Outbound clicks", "Saves", "Pin clicks", "Impressions"]

    def test_pinterest_first_present_in_order(self):
        cols = list(self.PIN_ORDER)
        while cols:
            with self.subTest(first=cols[0]):
                path = self.csv_file("p.csv", ["Title", *cols], [["Easy Oat Bars", *["5"] * len(cols)]])
                res = self.mine_file(path, "pinterest")
                self.assertEqual(res["metric"]["columns"], [cols[0]])
                self.assertEqual(res["metric"]["grade"], "Measured")
            cols.pop(0)

    def test_search_position_ascending_and_public(self):
        path = self.csv_file("scan.csv", ["Title", "Search position"],
                             [["Pin C", "3"], ["Pin A", "1"], ["Pin B", "2"]])
        res = self.mine_file(path, "pinterest")
        self.assertEqual(res["metric"]["order"], "asc")
        self.assertEqual(res["metric"]["grade"], "Public")
        self.assertEqual([r["hook"] for r in res["ranked"]], ["Pin A", "Pin B", "Pin C"])

    def test_reel_sums_shares_saves_follows(self):
        res = self.mine_file(FIX / "instagram.csv", "instagram-reel")
        top = res["ranked"][0]
        self.assertEqual(top["hook"], "What a dietitian packs for daycare")
        self.assertEqual(top["metric"], 220 + 610 + 41)
        self.assertEqual(res["metric"]["grade"], "Measured")

    def test_reel_rule_lists_shares_saves_follows_first(self):
        rule = self.vocab["platforms"]["instagram-reel"]["metric_rule"]
        self.assertEqual(rule["kind"], "sum_then_first_present")
        self.assertEqual([c["metric"] for c in rule["sum"]["columns"]], ["shares", "saves", "follows"])
        self.assertEqual([c["metric"] for c in rule["columns"]], ["plays", "views", "reach", "likes"])

    def test_reel_falls_back_to_plays_then_likes(self):
        path = self.csv_file("r.csv", ["Hook", "Plays", "Likes"], [["Banana oat bites", "6.1k", "300"]])
        self.assertEqual(self.mine_file(path, "instagram-reel")["metric"]["columns"], ["Plays"])
        path = self.csv_file("r2.csv", ["Hook", "Likes"], [["Banana oat bites", "300"]])
        res = self.mine_file(path, "instagram-reel")
        self.assertEqual(res["metric"]["columns"], ["Likes"])
        self.assertEqual(res["metric"]["grade"], "Public")

    def test_forced_metric(self):
        res = self.mine_file(FIX / "pinterest.csv", "pinterest", metric_name="impressions")
        self.assertEqual(res["metric"]["columns"], ["Impressions"])
        self.assertEqual(res["ranked"][0]["hook"], "Stop Making This Lunchbox Mistake")


class Parsing(Base):
    def test_suffixes(self):
        self.assertEqual(mine.parse_num("64.8k"), 64_800)
        self.assertEqual(mine.parse_num("3.1M"), 3_100_000)
        self.assertEqual(mine.parse_num("3.2K"), 3_200)
        self.assertEqual(mine.parse_num("1,234"), 1_234)
        self.assertEqual(mine.parse_num("12"), 12)

    def test_cell_without_number_is_skipped(self):
        self.assertIsNone(mine.parse_num("n/a"))
        self.assertIsNone(mine.parse_num(""))
        res = self.mine_file(FIX / "pinterest.csv", "pinterest")
        self.assertEqual(res["rows"]["skipped"], 1)
        self.assertEqual(res["skipped_rows"][0]["line"], 11)

    def test_latin1_fallback(self):
        path = self.csv_file("l.csv", ["Title", "Saves"], [["Crème Brûlée Oats", "40"]], encoding="latin-1")
        fields, rows, enc = mine.read_csv(path)
        self.assertEqual(enc, "latin-1")
        self.assertEqual(rows[0]["Title"], "Crème Brûlée Oats")


class Patterns(Base):
    def test_fear_pattern_goes_to_reengineer(self):
        res = self.mine_file(FIX / "pinterest.csv", "pinterest")
        self.assertIn("warning-fear", res["reengineer"])
        self.assertNotIn("warning-fear", res["buckets"])
        row = next(r for r in res["ranked"] if r["hook"].startswith("Stop Making"))
        self.assertTrue(row["reengineer"])

    def test_curly_apostrophe_hype_goes_to_reengineer(self):
        res = self.mine_file(FIX / "instagram.csv", "instagram-reel")
        self.assertIn("hype", res["reengineer"])

    def test_multi_pattern_hook(self):
        res = self.mine_file(FIX / "pinterest.csv", "pinterest")
        row = next(r for r in res["ranked"] if r["hook"] == "12 Lunchbox Ideas for Toddlers")
        self.assertEqual(row["patterns"], ["listicle", "use-case"])
        self.assertEqual(row["primary"], "listicle")

    def test_every_pinterest_example_hits_its_own_pattern(self):
        plat = self.vocab["platforms"]["pinterest"]
        for pat in plat["patterns"]:
            with self.subTest(pattern=pat["name"]):
                hits = mine.match_patterns(pat["example"], plat, self.vocab)
                self.assertEqual(hits[0][0], pat["name"])

    def test_every_reel_example_hits_its_own_pattern(self):
        plat = self.vocab["platforms"]["instagram-reel"]
        for pat in plat["patterns"]:
            with self.subTest(pattern=pat["name"]):
                hits = mine.match_patterns(pat["example"], plat, self.vocab)
                self.assertIn(pat["name"], [n for n, _ in hits])

    def test_reel_pattern_names_appear_in_floor(self):
        """E4: one list of reel patterns across vocabulary.json and the floor.

        Only the floor's "Patterns that fit this account" section counts, so the
        catch-mechanism bullets (one is also called Curiosity gap) cannot pass it.
        """
        floor = FLOOR.read_text(encoding="utf-8")
        start = floor.index("\n## Patterns that fit this account\n")
        end = floor.find("\n## ", start + 1)
        section = floor[start:end if end != -1 else len(floor)]
        named = {re.sub(r"\s+", "-", m.lower()) for m in re.findall(r"^- \*\*([^*]+)\*\* -", section, re.M)}
        for pat in self.vocab["platforms"]["instagram-reel"]["patterns"]:
            with self.subTest(pattern=pat["name"]):
                self.assertIn(pat["name"], named)


class Reengineer(Base):
    """The re-engineer buckets and the floor's four gates have to agree."""

    def gate_lines(self):
        for line in GATES.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                expect, _, text = line.partition("\t")
                yield expect.strip(), text

    def test_every_gate_line_lands_in_a_reengineer_bucket(self):
        """36 of the 67 must-hit lines used to mine as offerable."""
        checked = 0
        for platform in mine.PLATFORMS:
            plat = self.vocab["platforms"][platform]
            for expect, text in self.gate_lines():
                if expect == "pass":
                    continue
                checked += 1
                with self.subTest(platform=platform, gate=expect, text=text):
                    name, reengineer = mine.match_patterns(text, plat, self.vocab)[0]
                    self.assertTrue(reengineer, f"{text!r} mined as offerable ({name})")
        self.assertEqual(checked, 2 * 67)

    def test_must_pass_gate_lines_stay_offerable(self):
        plat = self.vocab["platforms"]["pinterest"]
        for expect, text in self.gate_lines():
            if expect == "pass":
                with self.subTest(text=text):
                    self.assertFalse(mine.match_patterns(text, plat, self.vocab)[0][1])

    def test_plain_never_and_stop_stay_offerable(self):
        plat = self.vocab["platforms"]["pinterest"]
        for hook in ("These muffins never last the week", "One-Stop Lunchbox Guide",
                     "Before You Start Solids: A Prep List", "Non-stop snack ideas for road trips",
                     "Avoid the morning rush with freezer muffins"):
            with self.subTest(hook=hook):
                hits = mine.match_patterns(hook, plat, self.vocab)
                self.assertFalse(hits[0][1], hits)

    def test_food_negative_and_clinical_hooks_are_named(self):
        plat = self.vocab["platforms"]["pinterest"]
        for hook, bucket in (("Guilt-Free Banana Muffins for Toddlers", "food-negativity"),
                             ("No Junk Food Lunchbox Ideas", "food-negativity"),
                             ("Detox Popsicles for Kids", "clinical-overreach"),
                             ("Superfood Smoothie That Boosts Immunity", "clinical-overreach"),
                             ("Never feed this before one", "warning-fear"),
                             ("Stop Making Two Dinners", "warning-fear")):
            with self.subTest(hook=hook):
                self.assertEqual(mine.match_patterns(hook, plat, self.vocab)[0], (bucket, True))
        names = [p["name"] for p in self.vocab["reengineer"]["patterns"]]
        self.assertEqual(names, ["warning-fear", "you-are-wrong", "secret-gap", "hype", "food-negativity",
                                 "clinical-overreach"])


class Standing(Base):
    def fifty(self):
        return self.csv_file("fifty.csv", ["Title", "Saves"],
                             [[("3-Ingredient Oat Bars %d" if i > 25 else "Easy Oat Bars %d") % i, i]
                              for i in range(1, 51)])

    def test_every_row_stays_and_top_only_limits_top(self):
        """--top 40 used to drop 10 of the 13 bottom-quartile rows from the file."""
        res = self.mine_file(self.fifty(), "pinterest", top=40)
        self.assertEqual((len(res["ranked"]), len(res["top"]), len(res["laggards"])), (50, 40, 12))
        self.assertEqual(res["rows"], {"read": 50, "ranked": 50, "shown": 40, "skipped": 0, "quartile": 12})
        self.assertEqual([r["metric"] for r in res["laggards"]], [float(n) for n in range(12, 0, -1)])
        self.assertEqual(res["top"], res["ranked"][:40])
        self.assertEqual(sum(len(v) for v in res["buckets"].values()), 50)
        self.assertEqual(dict(res["benefit_word_frequency"])["easy"], 25)
        self.assertEqual(self.mine_file(self.fifty(), "pinterest")["top"], res["ranked"])

    def test_each_pattern_reports_its_median_and_quartile_shares(self):
        res = self.mine_file(self.fifty(), "pinterest", top=5)
        got = {p["name"]: p for p in res["patterns"]}
        self.assertEqual([p["name"] for p in res["patterns"]], ["ingredient-count", "keyword-plain"])
        self.assertEqual(got["ingredient-count"], {
            "name": "ingredient-count", "reengineer": False, "n": 25, "median": 38.0,
            "in_top_quartile": 12, "in_bottom_quartile": 0,
            "top_quartile_share_pct": 100.0, "bottom_quartile_share_pct": 0.0})
        self.assertEqual((got["keyword-plain"]["median"], got["keyword-plain"]["bottom_quartile_share_pct"]),
                         (13.0, 100.0))
        proc = run_cli(self.fifty(), "--platform", "pinterest", "--out", self.dir / "o.json")
        self.assertIn("100.0% of the top quartile, 0.0% of the bottom", proc.stdout)

    def test_asc_metric_puts_the_worst_positions_under_laggards(self):
        path = self.csv_file("scan.csv", ["Title", "Search position"], [[f"Pin {n}", n] for n in range(1, 9)])
        res = self.mine_file(path, "pinterest")
        self.assertEqual([r["hook"] for r in res["laggards"]], ["Pin 7", "Pin 8"])

    def test_too_few_rows_for_quartiles(self):
        path = self.csv_file("three.csv", ["Title", "Saves"], [["A pin", 3], ["B pin", 2], ["C pin", 1]])
        res = self.mine_file(path, "pinterest")
        self.assertEqual((res["laggards"], res["patterns"][0]["top_quartile_share_pct"]), ([], None))


class Inputs(Base):
    def test_unit_words_are_not_read_as_millions(self):
        """parse_num("12 min") used to be 12,000,000."""
        for text, value in (("12 min", 12), ("45 minutes", 45), ("3 months", 3), ("5 boards", 5),
                            ("12m", 12_000_000), ("12m views", 12_000_000), ("1.5b", 1_500_000_000)):
            with self.subTest(text=text):
                self.assertEqual(mine.parse_num(text), value)

    def test_line_break_inside_a_quoted_cell_is_kept_as_a_space(self):
        path = self.dir / "ml.csv"
        path.write_text('Caption,Likes\n"Easy muffins\nfor toddlers",10\n"Second hook",5\n', encoding="utf-8")
        res = self.mine_file(path, "instagram-reel")
        self.assertEqual([r["hook"] for r in res["ranked"]], ["Easy muffins for toddlers", "Second hook"])

    def test_snapshot_json_is_mined_like_a_table(self):
        """kitchen-hooks runs mine on the snapshot; a .json path used to exit 3."""
        snap = [{"url": "https://example.com/reel/a1", "date": "2026-11-02", "hook": "What a dietitian packs for daycare",
                 "caption_first_line": "Daycare lunches", "metrics": {"plays": 31000, "saves": 610, "shares": 220},
                 "grades": {"plays": "Public", "saves": "Measured"}, "tags": {"topic": "lunch"}},
                {"url": "https://example.com/reel/a2", "date": "2026-11-09", "hook": "Three lunches from one batch of these",
                 "metrics": {"plays": 22000, "saves": 530, "shares": 140}, "grades": {"plays": "Public"}}]
        path = self.dir / "snapshot-instagram-reel-general-2026-11-29-101010.json"
        path.write_text(json.dumps({"kind": "snapshot", "reels": snap}), encoding="utf-8")
        out = self.dir / "mined.json"
        proc = run_cli(path, "--platform", "instagram-reel", "--out", out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        res = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual((res["hook_column"], res["metric"]["columns"]), ("hook", ["shares", "saves"]))
        self.assertEqual([r["metric"] for r in res["ranked"]], [830.0, 670.0])
        bad = self.dir / "bad.json"
        bad.write_text('{"kind": "snapshot"}', encoding="utf-8")
        proc = run_cli(bad, "--platform", "instagram-reel")
        self.assertEqual(proc.returncode, mine.EXIT_INPUT)
        self.assertIn("not a list of records", proc.stderr)


class HookFlag(Base):
    SCAN = ["Title", "Overlay", "Search position", "Pattern", "Link"]
    ROWS = [["Banana Oat Muffins for Toddlers", "3 ingredients, no added sugar", "2", "direct-value", "https://example.com/a"],
            ["Easy Toddler Lunch Ideas", "Lunches they feed themselves", "1", "use-case", "https://example.com/b"]]

    def test_hook_flag_picks_named_column(self):
        path = self.csv_file("scan-hooks.csv", self.SCAN, self.ROWS)
        res = self.mine_file(path, "pinterest", hook_name="Overlay")
        self.assertEqual(res["hook_column"], "Overlay")
        self.assertEqual([r["hook"] for r in res["ranked"]],
                         ["Lunches they feed themselves", "3 ingredients, no added sugar"])
        res = self.mine_file(path, "pinterest", hook_name=" title ")
        self.assertEqual(res["hook_column"], "Title")
        out = self.dir / "o.json"
        proc = run_cli(path, "--platform", "pinterest", "--hook", "OVERLAY", "--out", out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["hook_column"], "Overlay")

    def test_hook_flag_unknown_column_exits_non_zero(self):
        path = self.csv_file("scan-hooks.csv", self.SCAN, self.ROWS)
        proc = run_cli(path, "--platform", "pinterest", "--hook", "Caption")
        self.assertEqual(proc.returncode, mine.EXIT_INPUT, proc.stdout + proc.stderr)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("--hook names a column that is not in the file", proc.stderr)
        self.assertIn("Headers found: Title, Overlay, Search position, Pattern, Link", proc.stderr)


class Output(Base):
    def test_top_and_output_keys(self):
        out = self.dir / "out.json"
        proc = run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--top", "3", "--out", out)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        res = json.loads(out.read_text(encoding="utf-8"))
        # Changed: --top used to cut "ranked" to 3 rows. Every row now stays in the ranking and
        # the counts; --top only limits what is written under "top".
        self.assertEqual(len(res["top"]), 3)
        self.assertEqual(len(res["ranked"]), 9)
        self.assertEqual(res["rows"]["shown"], 3)
        self.assertEqual(res["rows"]["ranked"], 9)
        for key in ("source", "platform", "hook_column", "metric", "rows", "stats", "patterns", "top",
                    "laggards", "ranked", "buckets", "reengineer", "benefit_word_frequency", "skipped_rows",
                    "encoding"):
            self.assertIn(key, res)
        for key in ("rule", "metric", "columns", "order", "grade"):
            self.assertIn(key, res["metric"])
        for key in ("median", "q1", "q3"):
            self.assertIn(key, res["stats"])
        self.assertIn("lunchbox", dict(res["benefit_word_frequency"]))

    def test_selftest(self):
        proc = run_cli("--selftest")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("selftest OK", proc.stdout)


class Failures(Base):
    def assertFails(self, proc, code, *needles):
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        for n in needles:
            self.assertIn(n, proc.stderr)

    def test_file_missing(self):
        self.assertFails(run_cli(self.dir / "nope.csv", "--platform", "pinterest"),
                         mine.EXIT_INPUT, "file not found")

    def test_file_empty(self):
        path = self.dir / "empty.csv"
        path.write_text("", encoding="utf-8")
        self.assertFails(run_cli(path, "--platform", "pinterest"), mine.EXIT_INPUT, "file is empty")

    def test_header_only(self):
        path = self.csv_file("hdr.csv", ["Title", "Saves"], [])
        self.assertFails(run_cli(path, "--platform", "pinterest"), mine.EXIT_INPUT, "no data rows")

    def test_no_hook_column_lists_headers(self):
        path = self.csv_file("nh.csv", ["Pin id", "Saves"], [["123", "4"]])
        self.assertFails(run_cli(path, "--platform", "pinterest"), mine.EXIT_INPUT,
                         "no hook column", "Headers found: Pin id, Saves")

    def test_no_metric_column(self):
        path = self.csv_file("nm.csv", ["Title", "Date"], [["Easy Oat Bars", "2026-01-01"]])
        self.assertFails(run_cli(path, "--platform", "pinterest"), mine.EXIT_INPUT,
                         "no metric column", "Headers found: Title, Date", "--metric")

    def test_metric_flag_names_absent_column(self):
        self.assertFails(run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--metric", "Watch time"),
                         mine.EXIT_INPUT, "--metric names a column that is not in the file")

    def test_platform_required(self):
        self.assertFails(run_cli(FIX / "pinterest.csv"), mine.EXIT_USAGE, "--platform is required")

    def test_vocabulary_missing(self):
        self.assertFails(run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--vocab", self.dir / "v.json"),
                         mine.EXIT_VOCAB, "vocabulary file not found")

    def test_vocabulary_malformed(self):
        bad = self.dir / "bad.json"
        bad.write_text("{ not json", encoding="utf-8")
        self.assertFails(run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--vocab", bad),
                         mine.EXIT_VOCAB, "not valid JSON")
        bad.write_text(json.dumps({"platforms": {}}), encoding="utf-8")
        self.assertFails(run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--vocab", bad),
                         mine.EXIT_VOCAB, "missing a required key")

    def test_output_not_writable(self):
        out = self.dir / "no-such-folder" / "out.json"
        self.assertFails(run_cli(FIX / "pinterest.csv", "--platform", "pinterest", "--out", out),
                         mine.EXIT_OUTPUT, "output path not writable")


class Fixtures(unittest.TestCase):
    def test_fixtures_are_synthetic(self):
        """H10: no real links in fixtures; reel links point at example.com only."""
        for name in ("pinterest.csv", "instagram.csv", "messy-headers.csv"):
            text = (FIX / name).read_text(encoding="utf-8")
            for url in re.findall(r"https?://[^\s,]+", text):
                with self.subTest(fixture=name, url=url):
                    self.assertTrue(url.startswith("https://example.com/"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
