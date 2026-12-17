#!/usr/bin/env python3
"""Tests for tools/extract and tools/hotspots. Run: python3 -I test/test_tools.py"""
import contextlib, csv, datetime, importlib.machinery, importlib.util, io, os, sys, tempfile, unittest, zipfile

sys.dont_write_bytecode = True  # loading tools/extract would otherwise leave tools/__pycache__

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, os.path.join(ROOT, "tools", name))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


extract, hotspots = load("extract"), load("hotspots")
HEAD = ",".join(extract.HEADER) + "\r\n"


def new_stats():
    return {"rows": 0, "kept": 0, "malformed": 0, "malformed_dead": 0, "bad_date": 0, "unknown_types": {}}


def run(mod, *args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mod.main([mod.__name__, *args])
    return code, out.getvalue(), err.getvalue()


class Extract(unittest.TestCase):
    def rows(self, body):
        stats = new_stats()
        return list(extract.rows_from(HEAD + body, stats)), stats

    def test_three_names_one_kind(self):
        rows, stats = self.rows(
            "2013-05-01 08:00:00.0000000,Closed,M4L,,,Ward A,CADAVER WILDLIFE,MLS,TAS\r\n"
            "2022-05-01 08:00:00.0000000,Closed,M4L,,,Ward A,Cadaver - Wildlife,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            "2025-05-01 09:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Domestic Animals,MLS,TAS\r\n"
            "2025-05-01 09:30:00.0000000,Completed,M4L,,,Ward A,Pothole,Transportation,Roads\r\n")
        self.assertEqual([r[1] for r in rows], ["wildlife", "wildlife", "wildlife", "domestic"])
        self.assertEqual((stats["rows"], stats["kept"]), (5, 4))
        self.assertEqual(rows[0][0], "2013-05-01 08:00:00")

    def test_places(self):
        rows, _ = self.rows(
            "2025-05-01 08:00:00.0000000,Completed,Intersection,Queen St  W,Bathurst St,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,m4l,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,Intersection,Queen St W,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n")
        self.assertEqual([r[3:7] for r in rows], [
            ["intersection", "", "BATHURST ST", "QUEEN ST W"],
            ["postal", "M4L", "", ""],
            ["none", "", "", ""],
            ["none", "", "", ""]])

    def test_malformed_unknown_and_bad_date(self):
        rows, stats = self.rows(
            "2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Pruning,Parks, Forestry,Ops\r\n"
            "2025-05-01 08:00:00.0000000,Completed,Intersection,A St, East,B St,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Dead Wildlife on a Beach,MLS,TAS\r\n"
            "2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Deadline Extension,MLS,TAS\r\n"
            "not a date,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n")
        self.assertEqual(rows, [])
        self.assertEqual((stats["malformed"], stats["malformed_dead"], stats["bad_date"]), (3, 2, 1))
        self.assertEqual(stats["unknown_types"], {"Dead Wildlife on a Beach": 1})

    def test_comma_after_the_type_is_recovered(self):
        rows, stats = self.rows(
            "2025-05-01 08:00:00.0000000,Completed,m4l,,,Ward A,Pick up Dead Wildlife,Parks, Forestry,Ops\r\n")
        self.assertEqual([r[:5] for r in rows], [["2025-05-01 08:00:00", "wildlife", "Completed", "postal", "M4L"]])
        self.assertEqual((stats["malformed"], stats["malformed_dead"], stats["kept"]), (1, 0, 1))

    def test_stray_quote_swallowing_lines_is_noticed(self):
        rows, stats = self.rows(
            '2025-05-01 08:00:00.0000000,Completed,M4L,,,Ward A,Pothole,T,"Roads\r\n'
            "2025-05-02 08:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
            '2025-05-03 08:00:00.0000000,Completed,M4L,,,Ward A,Pothole,T,Roads"\r\n'
            "2025-05-04 08:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n")
        self.assertEqual([r[0] for r in rows], ["2025-05-04 08:00:00"])
        self.assertEqual((stats["malformed"], stats["malformed_dead"]), (1, 1))

    def test_wrong_header(self):
        with self.assertRaises(ValueError):
            list(extract.rows_from("a,b,c\r\n1,2,3\r\n", new_stats()))
        with self.assertRaises(ValueError):
            list(extract.rows_from("", new_stats()))

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "raw")
            os.mkdir(raw)
            with zipfile.ZipFile(os.path.join(raw, "sr2025.zip"), "w") as z:
                z.writestr("SR2025.csv", (HEAD +
                    "2025-01-02 00:00:00.0000000,Completed,M5V,,,Ward A,Caf\u00e9TO Encroachment,T,S\r\n"
                    "2025-03-01 10:00:00.0000000,Completed,Intersection,B St,A Ave,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
                    "2024-12-31 23:59:00.0000000,Completed,M5V,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n").encode("cp1252"))
            with zipfile.ZipFile(os.path.join(raw, "sr2013.zip"), "w") as z:
                z.writestr("SR2013.csv", "\ufeff" + HEAD +
                    "2013-03-01 10:00:00.0000000,Closed,M4L,,,Ward B,CADAVER WILDLIFE,MLS,TAS\r\n")
            open(os.path.join(raw, "notes.zip"), "w").close()
            out = os.path.join(d, "out.csv")
            code, _, err = run(extract, raw, out)
            self.assertEqual(code, 2)  # the wrong-year row is a warning
            self.assertIn("wrong-year", err)
            with open(out, newline="", encoding="utf-8") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got[0], extract.OUT)
            self.assertEqual([r[:7] for r in got[1:]], [
                ["2013-03-01 10:00:00", "wildlife", "Closed", "postal", "M4L", "", ""],
                ["2025-03-01 10:00:00", "wildlife", "Completed", "intersection", "", "A AVE", "B ST"]])
            self.assertFalse(os.path.exists(out + ".part"))

    def test_unreadable_year_keeps_the_old_table(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "raw")
            os.mkdir(raw)
            with zipfile.ZipFile(os.path.join(raw, "sr2013.zip"), "w") as z:
                z.writestr("SR2013.csv", HEAD + "2013-03-01 10:00:00.0000000,Closed,M4L,,,W,CADAVER WILDLIFE,MLS,TAS\r\n")
            with zipfile.ZipFile(os.path.join(raw, "sr2014.zip"), "w") as z:
                z.writestr("a.csv", HEAD)
                z.writestr("b.csv", HEAD)
            with open(os.path.join(raw, "sr2015.zip"), "w") as fh:
                fh.write("<html>maintenance</html>")
            with zipfile.ZipFile(os.path.join(raw, "sr2016.zip"), "w") as z:  # a field too long for the csv module
                z.writestr("SR2016.csv", HEAD + '2016-03-01 10:00:00.0000000,Closed,M4L,,,W,Pothole,T,"' + "x" * 200000)
            out = os.path.join(d, "out.csv")
            with open(out, "w") as fh:
                fh.write("the complete table from last time")
            code, _, err = run(extract, raw, out)
            self.assertEqual(code, 1)
            self.assertIn("sr2014.zip: SKIPPED", err)
            self.assertIn("sr2015.zip: SKIPPED", err)
            self.assertIn("sr2016.zip: SKIPPED", err)
            with open(out) as fh:
                self.assertEqual(fh.read(), "the complete table from last time")
            self.assertFalse(os.path.exists(out + ".part"))

    def test_no_files(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run(extract, d, os.path.join(d, "o.csv"))[0], 1)


class Hotspots(unittest.TestCase):
    def test_events_merge_chains(self):
        t = lambda day, hour=0: datetime.datetime(2025, 1, day, hour)
        ev = hotspots.events([("x", t(1)), ("x", t(3)), ("x", t(5)), ("x", t(8)), ("x", t(8, 1)), ("y", t(1)),
                              ("x", t(11, 1))], 3)
        self.assertEqual(ev["x"], [t(1), t(8), t(11, 1)])  # 1,3,5 chain; 8 is 3 days after 5; 11 01:00 is 3 days after 8 01:00
        self.assertEqual(ev["y"], [t(1)])
        self.assertEqual(len(hotspots.events([("x", t(1)), ("x", t(1))], 0)["x"]), 2)

    def test_ranks_and_correlation(self):
        self.assertEqual(hotspots.ranks([10, 20, 10, 30]), [1.5, 3.0, 1.5, 4.0])
        self.assertAlmostEqual(hotspots.pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(hotspots.pearson([1, 2, 3], [3, 2, 1]), -1.0)
        self.assertNotEqual(hotspots.pearson([1, 1, 1], [1, 2, 3]), hotspots.pearson([1, 1, 1], [1, 2, 3]))  # nan

    def test_busiest_takes_ties_and_no_zeros(self):
        self.assertEqual(hotspots.busiest({"a": 2, "b": 2, "c": 5, "d": 1}, 2), {"a", "b", "c"})
        self.assertEqual(hotspots.busiest({"a": 2, "b": 0, "c": 0}, 2), {"a"})
        self.assertEqual(hotspots.busiest({"a": 0}, 5), set())
        self.assertEqual(hotspots.busiest({}, 5), set())

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.csv")
            with open(path, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(extract.OUT)
                for y in (2013, 2014, 2015, 2016):
                    for m in (1, 3, 5):
                        w.writerow([f"{y}-{m:02d}-01 08:00:00", "wildlife", "Closed", "intersection", "", "A AVE", "B ST", "W", "t"])
                    w.writerow([f"{y}-01-01 09:00:00", "wildlife", "Closed", "intersection", "", "A AVE", "B ST", "W", "t"])
                    w.writerow([f"{y}-06-01 08:00:00", "wildlife", "Closed", "intersection", "", "C RD", "D RD", "W", "t"])
                    w.writerow([f"{y}-06-01 08:00:00", "domestic", "Closed", "intersection", "", "C RD", "D RD", "W", "t"])
                    w.writerow([f"{y}-06-01 08:00:00", "wildlife", "Closed", "postal", "M4L", "", "", "W", "t"])
                w.writerow(["2012-06-01 08:00:00", "wildlife", "Closed", "intersection", "", "C RD", "D RD", "W", "t"])
            code, out, _ = run(hotspots, "--top", "1", path)
            self.assertEqual(code, 0)
            self.assertIn("20 reports, 16 events", out)
            self.assertIn("2 intersections", out)
            self.assertIn("2013        5       4", out)
            self.assertIn("   12   3  3  3  3  A AVE / B ST", out)
            self.assertNotIn("C RD / D RD", out)
            self.assertIn("needs at least two years", run(hotspots, "--from", "2016", path)[1])
            self.assertEqual(run(hotspots, "--from", "2030", path)[0], 1)
            self.assertEqual(run(hotspots, "--days")[0], 1)
            self.assertEqual(run(hotspots, "--bogus")[0], 1)


if __name__ == "__main__":
    unittest.main()
