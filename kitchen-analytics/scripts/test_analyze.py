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
sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folder (it is synced to the repo)
sys.path.insert(0, HERE)
import analyze  # noqa: E402

WEEK = os.path.join(HERE, "fixtures", "week")
IDEAS = os.path.join(HERE, "fixtures", "ideas.csv")
RULES = analyze.load_rules()


def by(items, key, value):
    return [i for i in items if i[key] == value][0]


def fixture(name):
    with open(os.path.join(WEEK, name), encoding="utf-8") as f:
        return f.read()


def week_start(i):
    """The Sunday i weeks after the first fixture week."""
    return (datetime.date(2026, 1, 4) + datetime.timedelta(weeks=i)).isoformat()


IDEA_HEADER = ("idea,search_term,google_interest,google_trend,seasonal,google_peak,shorts_typical_views,"
               "long_typical_views,pinterest,instagram_reel,instagram_plays,typical_reel_plays,status,"
               "own_page,own_page_views,ties_to\n")


class Folder(unittest.TestCase):
    """Builds a tables folder from fixture copies and inline files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def folder(self, files=None, copy=()):
        d = tempfile.mkdtemp(dir=self.tmp.name)
        for name in copy:
            shutil.copy(os.path.join(WEEK, name), d)
        for name, text in (files or {}).items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
        return d

    def build(self, files=None, copy=(), **kw):
        return analyze.build_week(self.folder(files, copy), RULES, **kw)

    def ideas(self, rows, today=datetime.date(2026, 12, 13), header=IDEA_HEADER, **kw):
        path = os.path.join(self.folder({"ideas.csv": header + rows}), "ideas.csv")
        return analyze.score_ideas(path, RULES, today, **kw)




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
        # Changed: "cooling" now holds for four weeks after the peak (rules.json, pages.cooling_weeks).
        # The fixture's newest week is the fifth, so the page is read on its trend again, with the
        # spike set aside; one week earlier it is still cooling.
        self.assertEqual(by(pages, "path", "/spike-bars/")["state"], "steady")
        before = analyze.build_week(WEEK, RULES, asof=datetime.date(2026, 3, 7))
        self.assertEqual(by(before["home"]["pages"], "path", "/spike-bars/")["state"], "cooling")
        self.assertEqual(by(pages, "path", "/lunch-ideas/")["state"], "slipping")
        self.assertEqual(by(pages, "path", "/new-soup/")["state"], "new")
        self.assertEqual([p["path"] for p in pages][0], "/muffins/")
        self.assertEqual(self.home["dropped"][0]["path"], "/gone-page/")

    def test_a_spike_is_called_while_it_happens(self):
        snap = analyze.build_week(WEEK, RULES, asof=datetime.date(2026, 2, 7))
        self.assertEqual(snap["home"]["week_label"], "Feb 1 to 7")
        bars = by(snap["home"]["pages"], "path", "/spike-bars/")
        self.assertEqual(bars["state"], "spiking")
        # Added: the usual comes only from the weeks before the one in play (it read 250 while
        # later weeks leaked in), and the page is listed for 5 weeks, not 10.
        self.assertEqual(bars["usual"], 202.5)
        self.assertEqual(bars["weeks_listed"], 5)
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
        # Changed: a usual click rate now needs min_baseline_weeks earlier emails, like every other
        # usual. The fixture has two, so none is written (it used to read 3.6 from those two).
        self.assertNotIn("usual_click_pct", self.home["list"])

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
            # Changed: the file was "site-weeks-export.csv". A table is now read from <name>.csv or
            # from <name>-<digit...>.csv only, so a sibling file cannot stand in for a table.
            with open(os.path.join(d, "site-weeks-2026-01-10.csv"), "w", encoding="utf-8") as f:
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


class Reads(unittest.TestCase):
    def test_no_percentage_on_a_small_usual(self):
        """Decision 3: under small_count the read stays and the percentage goes."""
        small = analyze.read_count(8, [20, 22, 19, 21, 40, 30, 12, 10], RULES)
        self.assertEqual((small["usual"], small["change_pct"], small["read"]), (20.5, None, "below usual"))
        big = analyze.read_count(300, [500, 510, 490, 505], RULES)
        self.assertEqual((big["change_pct"], big["read"]), (-40, "below usual"))
        self.assertEqual(RULES["small_count"], 30)

    def test_dates_and_amounts_in_more_shapes(self):
        day = datetime.date(2026, 3, 8)
        for text in ("20260308", "2026-03-08T14:00:00Z", "2026-03-08T14:00:00.000-07:00", "2026-03-08 09:15"):
            self.assertEqual(analyze.parse_date(text), day, text)
        self.assertIsNone(analyze.parse_date("2026030"))
        for text, value in (("CA$79", 79), ("CA$ 1,079.50", 1079.5), ("$79", 79), ("79 CAD", 79), ("-$5", -5)):
            self.assertEqual(analyze.num(text), value, text)
        self.assertIsNone(analyze.num("1.2k"))

    def test_paths_are_normalized(self):
        for text in ("https://www.example.com/muffins/?utm_source=pinterest#top", "/muffins", "muffins/",
                     "www.example.com/muffins"):
            self.assertEqual(analyze.norm_path(text), "/muffins/", text)
        self.assertEqual(analyze.norm_path("https://www.example.com"), "/")
        self.assertEqual(analyze.norm_path("/a/b"), "/a/b/")


class Tables(Folder):
    def test_exact_name_wins_and_siblings_are_named(self):
        """Defect 5: funnel-sources.csv used to be read as the funnel."""
        snap = self.build({"funnel-sources.csv": "stage,count\nPinterest,120\nEmail,80\n",
                           "sales-page-sources.csv": "source,sessions\npinterest,120\n"},
                          copy=["funnel.csv", "site-weeks.csv", "sales.csv"])
        self.assertEqual([s["name"] for s in snap["home"]["sales"]["stages"]][0], "Site visits")
        self.assertEqual(snap["home"]["sales"]["sales"], 3)
        for name in ("funnel-sources.csv", "sales-page-sources.csv"):
            self.assertTrue(any(w.startswith(name + " was not read") for w in snap["warnings"]), name)

    def test_dated_copy_is_read_when_the_plain_name_is_missing(self):
        snap = self.build({"sales-2026-03-14.csv": fixture("sales.csv")}, copy=["site-weeks.csv"])
        self.assertIn("sales", snap["inputs"]["found"])
        self.assertEqual(snap["warnings"], [])

    def test_missing_optional_column_is_left_out_not_zero(self):
        """Defect 3: no confirmed column used to read as 0% confirmed."""
        snap = self.build({"signup-sources.csv": "channel,started\nNo source recorded,120\nPinterest,50\n"},
                          copy=["site-weeks.csv"])
        lst = snap["home"]["list"]
        self.assertEqual(lst["started"], 170)
        for key in ("confirmed", "confirm_pct", "confirm_range"):
            self.assertNotIn(key, lst)
            self.assertNotIn(key, lst["by_source"][0])
        self.assertEqual(lst["unattributed_pct"], 70.6)
        self.assertFalse(any(t["key"] == "confirm_pct" for t in snap["home"]["tiles"]))
        self.assertFalse(any("confirm" in f for f in snap["flags"]))
        self.assertTrue(any("no column for confirmed" in w for w in snap["warnings"]))
        subs = self.build({"subscribers.csv": "week_start,new_subscribers\n%s,8\n" % week_start(9)},
                          copy=["site-weeks.csv"])
        self.assertNotIn("unsubs", subs["home"]["weeks"][-1])
        self.assertNotIn("unsubs", subs["home"]["list"])

    def test_header_that_fits_no_column_stops_the_run(self):
        for files, needle in (
                ({"signup-sources.csv": "channel,started,Confirmed subscribers\nA,120,90\n"}, "Confirmed subscribers"),
                ({"funnel.csv": "stage,visitors\nSite visits,16000\n"}, "count"),
                ({"sales.csv": "week_start,sales,notes\n%s,1,x\n" % week_start(9)}, "notes")):
            with self.assertRaises(analyze.BadInput) as ctx:
                self.build(files, copy=["site-weeks.csv"])
            self.assertIn(needle, str(ctx.exception))

    def test_found_table_with_no_usable_rows_stops_the_run(self):
        """Defect 4: GA's 20260308 dates used to give an empty snapshot and exit 0."""
        for files in ({"site-weeks.csv": "week_start,site_views\nlast week,5000\n"},
                      {"site-weeks.csv": "week_start,site_views\n"},
                      {"ads.csv": "week_start,ad_revenue,sessions\n%s,,3200\n" % week_start(9)},
                      {"emails.csv": "sent,recipients\nsoon,640\n"}):
            with self.assertRaises(analyze.BadInput) as ctx:
                self.build(files, copy=[] if "site-weeks.csv" in files else ["site-weeks.csv"])
            self.assertIn("none of its rows could be used", str(ctx.exception))

    def test_more_date_and_amount_shapes_are_read(self):
        rows = "".join("%s,5000\n" % (datetime.date(2026, 1, 4) + datetime.timedelta(weeks=i)).strftime("%Y%m%d")
                       for i in range(6))
        snap = self.build({"site-weeks.csv": "week_start,site_views\n" + rows,
                           "emails.csv": "published_at,subject,recipients,clicks\n2026-02-08T14:00:00Z,Soup,640,32\n",
                           "sales.csv": "week_start,sales,revenue\n%s,1,CA$79\n%s,1,CA$79.00\n"
                                        % (week_start(4), week_start(5))})
        self.assertEqual(len(snap["home"]["weeks"]), 6)
        self.assertEqual(snap["home"]["list"]["emails"][0]["sent"], "2026-02-08")
        self.assertEqual(snap["home"]["sales"]["revenue"], 158)

    def test_dropped_rows_are_said(self):
        snap = self.build({"site-weeks.csv": fixture("site-weeks.csv") + "soon,100,1,1\n"})
        self.assertEqual(snap["home"]["weeks"][-1]["views"], 4000)
        self.assertTrue(any("1 row of 11 left out (1 with no readable week_start)" in w for w in snap["warnings"]))

    def test_fixture_week_has_no_warnings(self):
        self.assertEqual(analyze.build_week(WEEK, RULES, signup_weeks=10)["warnings"], [])


class Money(Folder):
    def test_ad_revenue_counts_only_weeks_with_a_row(self):
        """Defect 1: one week of ad revenue over four weeks of sessions read 4.55, not 22.50."""
        snap = self.build({"ads.csv": "week_start,ad_revenue,sessions\n%s,72,\n" % week_start(9)},
                          copy=["site-weeks.csv"])
        sales = snap["home"]["sales"]
        self.assertEqual((sales["ad_revenue"], sales["ad_weeks"], sales["session_rpm"]), (72, 1, 22.5))
        three = self.build({"ads.csv": "week_start,ad_revenue\n%s,100\n%s,90\n%s,72\n"
                                       % (week_start(6), week_start(8), week_start(9))}, copy=["site-weeks.csv"])
        sales = three["home"]["sales"]
        self.assertEqual((sales["ad_revenue"], sales["ad_weeks"]), (262, 3))
        self.assertEqual(sales["session_rpm"], round(262 / (4480 + 4000 + 3200) * 1000, 2))

    def test_ads_row_with_an_empty_amount_is_left_out(self):
        """Defect 2: this row used to raise KeyError."""
        snap = self.build({"ads.csv": "week_start,ad_revenue,sessions\n%s,90,4000\n%s,,3200\n"
                                      % (week_start(8), week_start(9))}, copy=["site-weeks.csv"])
        self.assertEqual(snap["home"]["sales"]["ad_weeks"], 1)
        self.assertNotIn("ad_revenue", snap["home"]["weeks"][-1])
        self.assertTrue(any("1 row of 2 left out (1 with no readable ad_revenue)" in w for w in snap["warnings"]))

    def test_sign_up_totals_that_cannot_be_a_share(self):
        """Defect 2: started 0, or fewer started than confirmed, used to raise TypeError."""
        for rows in ("A,0,0\n", "Instagram comments,0,40\nBlog,30,20\n"):
            snap = self.build({"signup-sources.csv": "channel,started,confirmed\n" + rows}, copy=["site-weeks.csv"])
            lst = snap["home"]["list"]
            self.assertNotIn("confirm_pct", lst)
            self.assertFalse(any(t["key"] == "confirm_pct" for t in snap["home"]["tiles"]))
            self.assertTrue(any("cannot be a share" in w for w in snap["warnings"]))
            self.assertTrue(all(i["read"] == "too few to call" for i in lst["by_source"]))

    def test_confirm_flag_uses_the_rule(self):
        """Defect 20: the script flagged under 70 while metrics.md says 65."""
        self.assertEqual(RULES["confirm_flag_pct"], 65)
        for confirmed, flagged in ((68, False), (60, True)):
            snap = self.build({"signup-sources.csv": "channel,started,confirmed\nBlog,100,%d\n" % confirmed},
                              copy=["site-weeks.csv"])
            self.assertEqual(any("of sign-ups confirm" in f for f in snap["flags"]), flagged, confirmed)

    def test_thresholds_come_from_the_rules_file(self):
        rules = json.loads(json.dumps(RULES))
        asof = datetime.date(2026, 2, 7)
        self.assertTrue(any("of the week's views" in f for f in analyze.build_week(WEEK, rules, asof)["flags"]))
        rules["top_page_share_flag_pct"] = 50
        self.assertFalse(any("of the week's views" in f for f in analyze.build_week(WEEK, rules, asof)["flags"]))
        rules["pages"]["spike_ratio"] = 30
        self.assertFalse(any("spiking" in f for f in analyze.build_week(WEEK, rules, asof)["flags"]))
        del rules["small_count"]
        path = os.path.join(self.folder(), "rules.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(rules, f)
        with self.assertRaises(analyze.BadInput) as ctx:
            analyze.load_rules(path)
        self.assertIn("small_count", str(ctx.exception))

    def test_usual_click_rate_needs_enough_earlier_emails(self):
        rows = "".join("%s,Email %d,600,%d\n" % (week_start(9 - i), i, c) for i, c in enumerate([30, 12, 18, 24, 6]))
        snap = self.build({"emails.csv": "sent,subject,recipients,clicks\n" + rows}, copy=["site-weeks.csv"])
        self.assertEqual(snap["home"]["list"]["usual_click_pct"], 2.5)    # median of 2, 3, 4 and 1 percent

    def test_month_sets_four_weeks_beside_a_year_earlier(self):
        """Defect 19: nothing computed last year's four weeks or total revenue per 1,000 visits."""
        site = "week_start,site_views,sessions\n" + "".join(
            "%s,%d,%d\n" % (week_start(i), 4000 if i < 8 else 5000, 3200 if i < 8 else 4000) for i in range(56))
        sales = "week_start,sales,revenue\n" + "".join("%s,1,79\n" % week_start(i) for i in range(48, 56))
        ads = "week_start,ad_revenue\n" + "".join("%s,%d\n" % (week_start(i), 80) for i in (48, 49, 50, 51, 53, 55))
        snap = self.build({"site-weeks.csv": site, "sales.csv": sales, "ads.csv": ads}, kind="month")
        self.assertEqual(snap["kind"], "month")
        views = snap["four_weeks"]["views"]
        self.assertEqual((views["last_4"], views["before_4"], views["year_ago"]), (20000, 20000, 16000))
        self.assertEqual(views["year_ago_change_pct"], 25)
        per = snap["four_weeks"]["revenue_per_1000_visits"]
        # last four weeks: two have both ad and product revenue, (80 + 79) x 2 over 2 x 4,000 sessions
        self.assertEqual((per["last_4"], per["weeks_last_4"], per["ads_last_4"], per["product_last_4"]),
                         (39.75, 2, 20.0, 19.75))
        self.assertEqual((per["before_4"], per["weeks_before_4"], per["change_pct"]), (39.75, 4, 0))
        self.assertNotIn("year_ago", snap["four_weeks"]["sales"])       # no sales history a year back
        short = analyze.build_week(WEEK, RULES)
        self.assertNotIn("year_ago", short["four_weeks"]["views"])


class Pages(Folder):
    def test_asof_applies_to_the_page_table(self):
        """Defect 6: a partial newer week made steady /muffins/ read "slipping"."""
        partial = ("%s,/muffins/,Test Muffins,90\n%s,/lunch-ideas/,Lunch Ideas,50\n" % (week_start(10), week_start(10)))
        snap = self.build({"top-pages.csv": fixture("top-pages.csv") + partial,
                           "site-weeks.csv": fixture("site-weeks.csv") + "%s,600,200,480\n" % week_start(10)},
                          asof=datetime.date(2026, 3, 14))
        muffins = by(snap["home"]["pages"], "path", "/muffins/")
        self.assertEqual((muffins["views"], muffins["usual"], muffins["state"], muffins["weeks_listed"]),
                         (590, 600, "steady", 10))
        self.assertFalse(any("Test Muffins is slipping" in f for f in snap["flags"]))
        self.assertTrue(any("1 week after 2026-03-14 left out" in w for w in snap["warnings"]))

    def test_a_large_first_listed_page_is_spiking(self):
        """Defect 11: an old post arriving in the top pages with 5,000 views read "new", with no flag."""
        big = self.build({"top-pages.csv": fixture("top-pages.csv") + "%s,/old-post/,Old Post,5000\n" % week_start(9),
                          "site-weeks.csv": fixture("site-weeks.csv").replace("%s,4000," % week_start(9),
                                                                              "%s,9000," % week_start(9))})
        old = by(big["home"]["pages"], "path", "/old-post/")
        self.assertEqual((old["state"], old["usual"]), ("spiking", None))
        self.assertTrue(any(f.startswith("Old Post is spiking in its first weeks") for f in big["flags"]))
        self.assertEqual(by(big["home"]["pages"], "path", "/new-soup/")["state"], "new")

    def test_cooling_ends_and_a_later_slip_is_called(self):
        """Defect 11: any spike in the window used to hold "cooling" and hide a real slip."""
        views = [400, 410, 390, 400, 3000, 900, 500, 420, 400, 300, 290, 280, 270]
        rows = "".join("%s,/old/,Old,%d\n" % (week_start(i), v) for i, v in enumerate(views))
        site = "week_start,site_views\n" + "".join("%s,9000\n" % week_start(i) for i in range(13))
        files = {"top-pages.csv": "week_start,path,title,views\n" + rows, "site-weeks.csv": site}
        states = {}
        for week in (4, 5, 6, 8, 9, 12):
            asof = datetime.date.fromisoformat(week_start(week)) + datetime.timedelta(days=6)
            snap = self.build(files, asof=asof)
            states[week] = snap["home"]["pages"][0]["state"]
        # week 5 is still more than twice the usual, so it is still spiking; cooling runs to week 8
        self.assertEqual(states, {4: "spiking", 5: "spiking", 6: "cooling", 8: "cooling", 9: "steady",
                                  12: "slipping"})
        self.assertTrue(any("Old is slipping" in f for f in snap["flags"]))

    def test_sign_ups_match_pages_whatever_the_address_looks_like(self):
        """Defect 7b: Kit's full referrer addresses matched no page."""
        snap = self.build({"page-signups.csv": "path,signups\nhttps://www.example.com/muffins/?utm_source=pinterest,20\n"
                                               "https://www.example.com/muffins,10\n/lunch-ideas,12\n"},
                          copy=["site-weeks.csv", "top-pages.csv"])
        muffins = by(snap["home"]["pages"], "path", "/muffins/")
        self.assertEqual((muffins["signups"], muffins["signups_per_1000"]), (30, 4.98))

    def test_site_rate_uses_the_same_pages_on_both_sides(self):
        """Defect 7a: a landing page outside the top pages flipped /muffins/ to "busy page, few sign-ups"."""
        snap = self.build({"page-signups.csv": fixture("page-signups.csv") + "/free-meal-plan/,400\n"},
                          copy=["site-weeks.csv", "top-pages.csv"])
        self.assertEqual(by(snap["home"]["pages"], "path", "/muffins/")["signup_read"], "signs people up well")
        self.assertTrue(any("/free-meal-plan/" in w for w in snap["warnings"]))

    def test_sign_up_window_is_the_same_weeks_on_both_sides(self):
        """Defect 7c: twice the weeks of views over the same sign-ups halved the rate (4.98 to 2.49)."""
        lines = fixture("top-pages.csv").splitlines()
        earlier = ["%s,%s" % ((datetime.date.fromisoformat(l.split(",")[0]) - datetime.timedelta(weeks=10)).isoformat(),
                              l.split(",", 1)[1]) for l in lines[1:]]
        files = {"top-pages.csv": "\n".join([lines[0]] + earlier + lines[1:]) + "\n"}
        copy = ["site-weeks.csv", "page-signups.csv"]
        ten = self.build(files, copy=copy, signup_weeks=10)
        self.assertEqual(by(ten["home"]["pages"], "path", "/muffins/")["signups_per_1000"], 4.98)
        self.assertEqual(ten["home"]["pages_window"],
                         {"weeks": 10, "from": "2026-01-04", "to": "2026-03-14", "label": "10 weeks, Jan 4 to Mar 14"})
        default = self.build(files, copy=copy)
        self.assertEqual(default["home"]["pages_window"]["weeks"], RULES["signup_window_weeks"])
        short = self.build(copy=copy + ["top-pages.csv"])
        self.assertEqual(short["home"]["pages_window"]["weeks"], 10)
        self.assertTrue(any("Page views cover 10 weeks" in w for w in short["warnings"]))


class Alignment(Folder):
    def test_a_table_behind_the_week_in_play_is_left_out(self):
        """Defect 12: last week's channels were shown under this week's label."""
        behind = "".join(l for l in fixture("channels.csv").splitlines(True) if not l.startswith(week_start(9)))
        snap = self.build({"channels.csv": behind,
                           "social.csv": "week_start,platform,metric,value\n%s,Instagram,Views,30000\n" % week_start(8)},
                          copy=["site-weeks.csv"])
        self.assertEqual(snap["home"]["week_label"], "Mar 8 to 14")
        self.assertNotIn("channels", snap["home"])
        self.assertNotIn("social", snap["home"])
        for name in ("channels.csv", "social.csv"):
            self.assertTrue(any(w.startswith(name + " has no rows for the week in play") for w in snap["warnings"]))

    def test_weeks_not_named_by_a_sunday_are_said(self):
        """Defect 12: Monday-start Kit weeks gave 19 rows and no subscriber tiles, silently."""
        lines = fixture("subscribers.csv").splitlines()
        monday = [lines[0]] + ["%s,%s" % ((datetime.date.fromisoformat(l.split(",")[0]) + datetime.timedelta(days=1)).isoformat(),
                                          l.split(",", 1)[1]) for l in lines[1:]]
        snap = self.build({"subscribers.csv": "\n".join(monday) + "\n"}, copy=["site-weeks.csv"],
                          asof=datetime.date(2026, 3, 14))
        said = " ".join(snap["warnings"])
        self.assertIn("subscribers.csv: 10 weeks are not named by a Sunday (for example 2026-01-05, a Monday)", said)
        self.assertIn("subscribers.csv has no row for the week in play (Mar 8 to 14)", said)


class IdeaRules(Folder):
    def items(self, rows, **kw):
        res = self.ideas(rows, **kw)
        return {i["idea"]: i for i in res["home"]["items"]}, res

    def test_already_made_needs_whole_words_in_the_status(self):
        """Defect 8: "Not posted yet" and a closest reel called "Olive oil muffins" read Already made."""
        row = "%s,x,45,Steady,No,,,,30,%s,9000,6000,%s,,,\n"
        cases = [("Olive", "Olive oil muffins", "Idea", False), ("Liver", "Iron-rich liver bites", "Idea", False),
                 ("Reel note", "Banana bites (posted 2026-03-02)", "Idea", False),
                 ("Not posted", "", "Not posted yet", False), ("Unpublished", "", "Unpublished draft", False),
                 ("Not done", "", "Not done", False), ("To publish", "", "To be published", False),
                 ("Posted", "", "Posted", True), ("Twin", "", "already posted 2026-03-02", True),
                 ("Live", "", "Live", True)]
        got, _ = self.items("".join(row % (name, reel, status) for name, reel, status, _ in cases))
        for name, _, _, made in cases:
            self.assertEqual(got[name]["verdict"] == "Already made", made, name)

    def test_ties_count_freebie_and_product_only(self):
        """Defect 8: "both" scored 5 and "none" scored 5."""
        row = "%s,x,,,,,,,,,,,Idea,,,%s\n"
        cases = [("a", "both", 10.0), ("b", "none", 0.0), ("c", "freebie and product", 10.0),
                 ("d", "freebie; product", 10.0), ("e", '"freebie, product"', 10.0), ("f", "freebie", 5.0),
                 ("g", "Product", 5.0), ("h", "maybe", 0.0), ("i", "", 0.0)]
        got, res = self.items("".join(row % (name, ties) for name, ties, _ in cases))
        for name, _, value in cases:
            self.assertEqual(got[name]["parts"]["value"], value, name)
        self.assertEqual(len([w for w in res["warnings"] if "ties_to was not read" in w]), 1)   # "maybe"

    def test_an_idea_with_no_reading_is_not_scored(self):
        """Defect 9: empty cells read "Low demand", "too few searches" and "No similar reel yet"."""
        got, res = self.items("Blank,,,,,,,,,,,,,,,\n"
                              "Quiet,x,0.5,Steady,No,,,,,,,,Idea,,,\n"
                              "Looked,x,,,,,,,,none,,,Idea,,,\n"
                              "Out,x,,,,,,,,,,,Published,,,\n"
                              "Dec,x,45,Steady,Yes,December,,,30,,,,Idea,,,\n")
        blank = got["Blank"]
        self.assertEqual((blank["verdict"], blank["score"]), ("Not scored", 0))
        self.assertNotIn("too few", blank["why"].lower())
        self.assertNotIn("No similar reel", blank["why"])
        self.assertEqual([s["value"] for s in blank["signals"]], ["no reading"] * 3)
        quiet = got["Quiet"]
        self.assertEqual(quiet["verdict"], "Low demand")
        for said in ("No Pinterest reading.", "No YouTube reading.", "No reading for a similar reel."):
            self.assertIn(said, quiet["why"])
        self.assertEqual(got["Looked"]["verdict"], "Low demand")
        self.assertIn("No similar reel on your Instagram yet.", got["Looked"]["why"])
        self.assertEqual([i["idea"] for i in res["home"]["items"]], ["Dec", "Quiet", "Looked", "Blank", "Out"])
        self.assertIn("the peak date could not be read ('December')", got["Dec"]["why"])
        self.assertIsNone(got["Dec"]["publish_by"])

    def test_readings_are_stepped_against_the_anchor(self):
        """Defect 10: two ideas at half their anchor scored 24 and 18."""
        header = "idea,google_interest,google_anchor,google_trend,pinterest,pinterest_anchor\n"
        got, _ = self.items("One,25,50,Steady,6,12\nTwo,5,10,Steady,30,60\nZero,5,0,Steady,,\n", header=header)
        self.assertEqual(got["One"]["parts"], got["Two"]["parts"])
        self.assertEqual((got["One"]["parts"]["google"], got["One"]["parts"]["pinterest"]), (30.0, 15.0))
        self.assertIn("50% of the anchor", got["One"]["signals"][0]["value"])
        self.assertEqual((got["Zero"]["parts"]["google"], got["Zero"]["verdict"]), (0.0, "Not scored"))
        self.assertIn("No Google reading: the anchor term reads 0 in that chart.", got["Zero"]["why"])
        plain, _ = self.items("Plain,25,Steady,6\n", header="idea,google_interest,google_trend,pinterest\n")
        self.assertEqual((plain["Plain"]["parts"]["google"], plain["Plain"]["parts"]["pinterest"]), (24.0, 5.0))

    def test_a_peak_today_or_yesterday_is_still_this_season(self):
        """Gap 6: the day after the peak flipped to "Next season"."""
        today = datetime.date(2026, 12, 13)
        row = "%s,x,45,Steady,Yes,%s,,,30,,,,Idea,,,\n"
        days = {"today": 0, "yesterday": -1, "two days ago": -2}
        got, _ = self.items("".join(row % (name, (today + datetime.timedelta(days=n - 365)).isoformat())
                                    for name, n in days.items()), today=today)
        self.assertEqual({n: got[n]["verdict"] for n in days},
                         {"today": "Late this season", "yesterday": "Late this season", "two days ago": "Next season"})
        self.assertIn("which is today", got["today"]["why"])
        self.assertIn("which is yesterday", got["yesterday"]["why"])
        self.assertEqual(got["yesterday"]["publish_by"], "2026-10-28")


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, os.path.join(HERE, "analyze.py")] + list(args),
                              capture_output=True, text=True)

    def test_selftest(self):
        r = self.run_cli("--selftest")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.strip(), "selftest OK")

    def test_week_writes_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "week.json")
            r = self.run_cli("week", "--in", WEEK, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, encoding="utf-8") as f:
                snap = json.load(f)
            self.assertEqual(snap["kind"], "week")
            self.assertEqual(snap["computed"], "script")

    def test_each_mode_writes_its_own_kind(self):
        """Defect 13: pages and funnel wrote a "week" file that replaced the weekly snapshot."""
        with tempfile.TemporaryDirectory() as d:
            for mode in ("month", "pages", "funnel"):
                out = os.path.join(d, "%s.json" % mode)
                r = self.run_cli(mode, "--in", WEEK, "--out", out, "--asof", "2026-03-14")
                self.assertEqual(r.returncode, 0, r.stderr)
                with open(out, encoding="utf-8") as f:
                    self.assertEqual(json.load(f)["kind"], mode)

    def test_unreadable_table_exits_2_and_warnings_are_printed(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "site-weeks.csv"), "w", encoding="utf-8") as f:
                f.write("week_start,site_views\nsoon,10\n")
            r = self.run_cli("week", "--in", d)
            self.assertEqual(r.returncode, 2)
            self.assertIn("site-weeks.csv was found but none of its rows could be used", r.stderr)
            with open(os.path.join(d, "site-weeks.csv"), "w", encoding="utf-8") as f:
                f.write("week_start,site_views\n2026-03-08,10\n")
            with open(os.path.join(d, "notes.csv"), "w", encoding="utf-8") as f:
                f.write("a,b\n1,2\n")
            r = self.run_cli("week", "--in", d, "--out", os.path.join(d, "out.json"))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("warning: notes.csv was not read", r.stdout)

    def test_bad_folder_exits_2_with_a_message(self):
        r = self.run_cli("week", "--in", os.path.join(HERE, "no-such-folder"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("analyze.py:", r.stderr)

    def test_no_mode_exits_2(self):
        self.assertEqual(self.run_cli().returncode, 2)


if __name__ == "__main__":
    unittest.main()
