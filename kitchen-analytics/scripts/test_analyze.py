#!/usr/bin/env python3
"""Tests for analyze.py. Standard library only; run by hand before a release:

    python3 kitchen-analytics/scripts/test_analyze.py

Every fixture in fixtures/ is synthetic. No real analytics live in the repo.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze  # noqa: E402

WEEK = os.path.join(HERE, "fixtures", "week")
IDEAS = os.path.join(HERE, "fixtures", "ideas.csv")
RULES = analyze.load_rules()


def by(items, key, value):
    return [i for i in items if i[key] == value][0]


class Helpers(unittest.TestCase):
    def test_num_reads_messy_values(self):
        self.assertEqual(analyze.num("3,224"), 3224)
        self.assertEqual(analyze.num("45%"), 45)
        self.assertEqual(analyze.num(" 0.0 "), 0)
        for blank in ("", "N/A", "-", None, "too few"):
            self.assertIsNone(analyze.num(blank))

    def test_wilson_range_is_wide_for_small_counts(self):
        self.assertEqual(analyze.wilson(14, 36), [25, 55])
        self.assertEqual(analyze.wilson(40, 40), [91, 100])
        self.assertIsNone(analyze.wilson(3, 0))
        self.assertIsNone(analyze.wilson(5, 4))

    def test_week_label_uses_words_not_dashes(self):
        self.assertEqual(analyze.week_label(datetime.date(2026, 11, 15)), "Nov 15 to 21")
        self.assertEqual(analyze.week_label(datetime.date(2026, 9, 27)), "Sep 27 to Oct 3")

    def test_small_counts_stay_usual(self):
        self.assertEqual(analyze.read_count(8, [7, 7, 6, 9, 7], RULES)["read"], "usual")
        self.assertEqual(analyze.read_count(2, [7, 7, 6, 9, 7], RULES)["read"], "usual")
        self.assertEqual(analyze.read_count(0, [20, 22, 19, 21], RULES)["read"], "below usual")

    def test_too_few_weeks_is_too_early(self):
        r = analyze.read_count(900, [500, 510, 490], RULES)
        self.assertEqual(r["read"], "too early to tell")
        self.assertIsNone(r["usual"])

    def test_dates_in_both_styles(self):
        self.assertEqual(analyze.parse_date("Dec 7, 2025"), datetime.date(2025, 12, 7))
        self.assertEqual(analyze.parse_date("2026-11-21"), datetime.date(2026, 11, 21))
        self.assertIsNone(analyze.parse_date("-"))

    def test_next_peak_rolls_to_next_year(self):
        today = datetime.date(2026, 11, 29)
        self.assertEqual(analyze.next_peak(datetime.date(2025, 12, 7), today), datetime.date(2026, 12, 7))
        self.assertEqual(analyze.next_peak(datetime.date(2025, 11, 20), today), datetime.date(2027, 11, 20))
        self.assertEqual(analyze.next_peak(datetime.date(2024, 2, 29), datetime.date(2026, 1, 1)),
                         datetime.date(2026, 2, 28))


class Week(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snap = analyze.build_week(WEEK, RULES)
        cls.home = cls.snap["home"]

    def test_all_tables_found(self):
        self.assertEqual(self.snap["inputs"]["missing"], [])
        self.assertEqual(self.home["as_of"], "2026-03-14")
        self.assertEqual(self.home["week_label"], "Mar 8 to 14")

    def test_views_tile_reads_against_the_median(self):
        t = by(self.home["tiles"], "key", "views")
        self.assertEqual(t["value"], 4000)
        self.assertEqual(t["usual"], 5150)
        self.assertEqual(t["change_pct"], -22)
        self.assertEqual(t["read"], "below usual")

    def test_base_views_are_split_from_the_top_pages(self):
        last = self.home["weeks"][-1]
        self.assertEqual(last["top_views"], 590 + 180 + 350 + 300)
        self.assertEqual(last["rest_views"], 4000 - 1420)
        spike = self.home["weeks"][4]
        self.assertEqual(spike["top_views"], 605 + 4200 + 500)

    def test_page_states(self):
        pages = self.home["pages"]
        self.assertEqual(by(pages, "path", "/muffins/")["state"], "steady")
        self.assertEqual(by(pages, "path", "/spike-bars/")["state"], "cooling")
        self.assertEqual(by(pages, "path", "/lunch-ideas/")["state"], "slipping")
        self.assertEqual(by(pages, "path", "/new-soup/")["state"], "new")
        self.assertEqual([p["path"] for p in pages][0], "/muffins/")
        self.assertEqual(self.home["dropped"][0]["path"], "/gone-page/")

    def test_a_spike_is_called_while_it_happens(self):
        snap = analyze.build_week(WEEK, RULES, asof=datetime.date(2026, 2, 7))
        self.assertEqual(snap["home"]["week_label"], "Feb 1 to 7")
        self.assertEqual(by(snap["home"]["pages"], "path", "/spike-bars/")["state"], "spiking")
        self.assertTrue(any("spiking" in f for f in snap["flags"]))
        self.assertEqual(snap["home"]["top_page_share_pct"], 46.7)

    def test_subscribers_and_rate(self):
        t = by(self.home["tiles"], "key", "new_subs")
        self.assertEqual((t["value"], t["usual"], t["read"]), (8, 20, "below usual"))
        self.assertEqual(self.home["weeks"][-1]["signups_per_1000"], 2.0)
        self.assertEqual(by(self.home["tiles"], "key", "list_size")["value"], 682)
        self.assertEqual(self.home["list"]["total"], 682)

    def test_signup_sources_get_honest_reads(self):
        lst = self.home["list"]
        self.assertEqual((lst["started"], lst["confirmed"], lst["confirm_pct"]), (235, 132, 56.2))
        self.assertEqual(lst["unattributed_pct"], 51.1)
        src = lst["by_source"]
        self.assertEqual(by(src, "name", "No source recorded")["read"], "below the rest")
        self.assertEqual(by(src, "name", "Instagram comments")["read"], "above the rest")
        self.assertEqual(by(src, "name", "Blog forms from Pinterest")["read"], "in line with the rest")
        self.assertEqual(by(src, "name", "Blog forms from search")["read"], "too few to call")
        self.assertEqual(by(lst["by_form"], "name", "Lunch Guide")["read"], "too few to call")
        self.assertTrue(any("no source recorded" in f for f in self.snap["flags"]))

    def test_channels(self):
        ch = self.home["channels"]
        self.assertEqual(ch[0]["name"], "Organic search")
        self.assertEqual(ch[0]["read"], "below usual")
        self.assertEqual(by(ch, "name", "AI assistants")["read"], "above usual")
        self.assertEqual(by(ch, "name", "Direct")["read"], "usual")
        self.assertAlmostEqual(sum(c["share_pct"] for c in ch), 100, delta=0.3)

    def test_social_platforms_read_against_their_own_weeks(self):
        social = self.home["social"]
        self.assertEqual([p["platform"] for p in social], ["Instagram", "Pinterest"])
        insta = social[0]["metrics"]
        self.assertEqual(by(insta, "key", "views")["read"], "usual")
        self.assertEqual(by(insta, "key", "views")["usual"], 31500)
        self.assertEqual(by(insta, "key", "new_followers")["read"], "below usual")
        pin = social[1]["metrics"][0]
        self.assertEqual((pin["label"], pin["value"], pin["read"]), ("Clicks to the site", 1300, "too early to tell"))
        self.assertIsNone(pin["usual"])
        self.assertEqual(social[0]["state"], "connected")
        self.assertTrue(any("Instagram new followers is below usual" in f for f in self.snap["flags"]))

    def test_sales_ads_and_funnel(self):
        s = self.home["sales"]
        self.assertEqual((s["sales"], s["revenue"]), (3, 237))
        self.assertEqual(s["ad_revenue"], 356)
        self.assertEqual(s["session_rpm"], round(356 / (19800 * 0.8) * 1000, 2))
        stages = s["stages"]
        self.assertEqual(stages[2]["state"], "not tracked")
        self.assertEqual(stages[1]["of_previous_pct"], 1.5)
        self.assertEqual(stages[3]["of_previous_pct"], 1.2)   # against the last measured step
        self.assertTrue(any("Not tracked yet: Buy button clicks" in f for f in self.snap["flags"]))

    def test_emails_newest_first(self):
        emails = self.home["list"]["emails"]
        self.assertEqual(emails[0]["subject"], "Soup week")
        self.assertEqual(emails[0]["click_pct"], 5.0)
        self.assertEqual(self.home["list"]["usual_click_pct"], 3.6)

    def test_page_signups(self):
        pages = self.home["pages"]
        self.assertEqual(by(pages, "path", "/muffins/")["signup_read"], "signs people up well")
        self.assertEqual(by(pages, "path", "/spike-bars/")["signup_read"], "too few to call")
        self.assertEqual(by(pages, "path", "/new-soup/").get("signup_read"), None)

    def test_four_week_blocks(self):
        four = self.snap["four_weeks"]
        self.assertEqual(four["views"]["last_4"], 19800)
        self.assertEqual(four["views"]["before_4"], 25950)
        self.assertEqual(four["views"]["read"], "down")
        self.assertEqual(four["unsubs"]["read"], "no clear change")

    def test_a_missing_table_is_named_never_filled(self):
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(os.path.join(WEEK, "site-weeks.csv"), os.path.join(d, "site-weeks.csv"))
            snap = analyze.build_week(d, RULES)
            self.assertIn("sales", snap["inputs"]["missing"])
            self.assertNotIn("sales", snap["home"])
            self.assertNotIn("list", snap["home"])
            self.assertNotIn("pages", snap["home"])

    def test_headers_are_matched_loosely(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "site-weeks-export.csv"), "w", encoding="utf-8") as f:
                f.write("﻿Week Start,Week,Site Views\n2026-01-04,Jan 4,\"1,200\"\n")
            snap = analyze.build_week(d, RULES)
            self.assertEqual(snap["home"]["weeks"][0]["views"], 1200)

    def test_bad_input_says_which_column(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "site-weeks.csv"), "w", encoding="utf-8") as f:
                f.write("when,how many\n2026-01-04,10\n")
            with self.assertRaises(analyze.BadInput) as ctx:
                analyze.build_week(d, RULES)
            self.assertIn("week_start", str(ctx.exception))
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(analyze.BadInput):
                analyze.build_week(d, RULES)


class Ideas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = analyze.score_ideas(IDEAS, RULES, datetime.date(2026, 11, 1))
        cls.items = cls.res["home"]["items"]

    def test_scores_and_verdicts(self):
        got = {i["idea"]: (i["score"], i["verdict"]) for i in self.items}
        self.assertEqual(got["Test fritters"], (60, "Strong bet"))
        self.assertEqual(got["Holiday stars"], (46, "Make now"))
        self.assertEqual(got["Own winner"], (61, "Strong bet"))
        self.assertEqual(got["Tiny idea"], (0, "Low demand"))
        self.assertEqual(got["Late star"], (28, "Late this season"))
        self.assertEqual(got["Made already"][1], "Already made")

    def test_order_puts_dated_work_first_and_made_last(self):
        self.assertEqual([i["idea"] for i in self.items],
                         ["Holiday stars", "Own winner", "Test fritters", "Late star", "Tiny idea", "Made already"])
        self.assertEqual([i["rank"] for i in self.items], [1, 2, 3, 4, 5, 6])

    def test_publish_by_is_the_peak_less_the_lead_time(self):
        stars = by(self.items, "idea", "Holiday stars")
        self.assertEqual(stars["publish_by"], "2026-11-05")
        self.assertIn("Publish by 2026-11-05", stars["why"])
        self.assertIsNone(by(self.items, "idea", "Test fritters")["publish_by"])

    def test_parts_add_up_and_are_shown(self):
        own = by(self.items, "idea", "Own winner")
        self.assertEqual(own["parts"], {"google": 18.0, "pinterest": 10.0, "video": 3.0, "own": 25.0, "value": 5.0})
        self.assertIn("5.0x your typical reel", own["why"])
        self.assertEqual(by(self.items, "idea", "Test fritters")["format"], "Long video")

    def test_season_moves_with_the_date(self):
        later = analyze.score_ideas(IDEAS, RULES, datetime.date(2026, 12, 28))["home"]["items"]
        stars = by(later, "idea", "Holiday stars")
        self.assertEqual(stars["verdict"], "Next season")
        self.assertEqual(stars["publish_by"], "2027-11-05")

    def test_typical_reel_can_come_from_the_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "ideas.csv")
            with open(p, "w", encoding="utf-8") as f:
                f.write("idea,instagram_reel,instagram_plays\nReel only,Some Reel,20000\n")
            a = analyze.score_ideas(p, RULES, datetime.date(2026, 6, 1))["home"]["items"][0]
            b = analyze.score_ideas(p, RULES, datetime.date(2026, 6, 1), typical_reel=5000)["home"]["items"][0]
            self.assertEqual(a["score"], 0)
            self.assertEqual(b["score"], 15)


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "analyze.py")] + list(args),
                              capture_output=True, text=True)

    def test_selftest(self):
        r = self.run_cli("--selftest")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "selftest OK")

    def test_week_writes_json_with_no_angle_brackets_left_to_chance(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "week.json")
            r = self.run_cli("week", "--in", WEEK, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, encoding="utf-8") as f:
                snap = json.load(f)
            self.assertEqual(snap["kind"], "week")
            self.assertEqual(snap["computed"], "script")

    def test_bad_folder_exits_2_with_a_message(self):
        r = self.run_cli("week", "--in", os.path.join(HERE, "no-such-folder"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("analyze.py:", r.stderr)

    def test_no_mode_exits_2(self):
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
