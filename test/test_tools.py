#!/usr/bin/env python3
"""Tests for the tools. Run: python3 -I test/test_tools.py"""
import collections, contextlib, csv, datetime, importlib.machinery, importlib.util, io, json, math, os, random, statistics, struct, sys, tempfile, unittest, zipfile

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")      # numpy's threads and new processes don't mix: Python warns
sys.dont_write_bytecode = True  # loading tools/extract would otherwise leave tools/__pycache__

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, os.path.join(ROOT, "tools", name))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


extract, hotspots, places, mapper, fetch, ravines, traffic, shortlist, passages, seasons, stretches, pilot, limits, slower, sickness, surroundings = (
    load(n) for n in ("extract", "hotspots", "places", "map", "fetch", "ravines", "traffic", "shortlist", "passages", "seasons", "stretches", "pilot",
                      "limits", "slower", "sickness", "surroundings"))
lib = sys.modules["lib"]  # the tools have put their folder on the path and loaded it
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

    def test_sick_animals_have_their_own_kinds(self):
        stats = new_stats()
        rows = list(extract.rows_from(HEAD + "".join(
            f"2025-05-01 08:00:00.0000000,Closed,M4L,,,Ward A,{t},MLS,TAS\r\n" for t in (
                "INJUR/DIST WILDLIFE", "Injured - Wildlife", "INJUR/DIST DOMESTIC", "Injured - Domestic", "Cadaver - Wildlife",
                "Unauthorized Tree Injury or Removal", "Disturbing/Injuring/Feeding Wildlife in a City Park", "Sick or Injured Raccoon")),
            stats, extract.SICK_KINDS, extract.LOOKS_SICK))
        self.assertEqual([r[1] for r in rows], ["wildlife", "wildlife", "domestic", "domestic"])
        self.assertEqual(stats["unknown_types"], {"Sick or Injured Raccoon": 1})

    def test_the_second_table(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "raw")
            os.mkdir(raw)
            with zipfile.ZipFile(os.path.join(raw, "sr2025.zip"), "w") as z:
                z.writestr("SR2025.csv", HEAD +
                    "2025-03-01 10:00:00.0000000,Completed,M4L,,,Ward A,Pick up Dead Wildlife,MLS,TAS\r\n"
                    "2025-03-02 10:00:00.0000000,Completed,M4L,,,Ward A,Injured - Wildlife,MLS,TAS\r\n")
            out = os.path.join(d, "dead_animals.csv")
            self.assertEqual(run(extract, raw, out)[0], 0)
            for name, day in (("dead_animals.csv", "2025-03-01"), ("sick_animals.csv", "2025-03-02")):
                with open(os.path.join(d, name), newline="", encoding="utf-8") as fh:
                    got = list(csv.DictReader(fh))
                self.assertEqual([r["created"][:10] for r in got], [day])
            self.assertEqual(sorted(os.listdir(d)), ["dead_animals.csv", "raw", "sick_animals.csv"])
            self.assertEqual(run(extract, raw, os.path.join(d, "sick_animals.csv"))[0], 1)  # the two would be one file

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
        self.addCleanup(csv.field_size_limit, csv.field_size_limit(131072))                     # Python's own; other tools raise it, for all that come after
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
            self.assertEqual(sorted(f for f in os.listdir(d) if f != "raw"), ["out.csv"])  # no half tables left behind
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
            for bad in ("-1", "nan", "inf", "soon"):
                self.assertEqual(run(hotspots, "--days", bad, path)[0], 1)
                self.assertEqual(run(mapper, "--days", bad)[0], 1)
            self.assertEqual(run(hotspots, "--bogus")[0], 1)


def crossing(ident, desc, lat, lon, city="Minor-Single Level"):
    return {"INTERSECTION_ID": ident, "INTERSECTION_DESC": desc, "CLASSIFICATION_DESC": city,
            "geometry": json.dumps({"type": "MultiPoint", "coordinates": [[lon, lat]]})}


def shp_bytes(polygons, kind=5):
    """A minimal shapefile holding the given polygons (each a list of rings of (x, y))."""
    body = b""
    for n, rings in enumerate(polygons, 1):
        pts = [p for ring in rings for p in ring]
        starts, at = [], 0
        for ring in rings:
            starts.append(at)
            at += len(ring)
        rec = struct.pack("<i4dii", kind, 0, 0, 0, 0, len(rings), len(pts))
        rec += struct.pack(f"<{len(starts)}i", *starts) + b"".join(struct.pack("<2d", *p) for p in pts)
        body += struct.pack(">ii", n, len(rec) // 2) + rec
    return struct.pack(">i", 9994) + b"\0" * 96 + body


class Places(unittest.TestCase):
    def setUp(self):
        lines = places.touching([
            {"FROM_INTERSECTION_ID": "1", "TO_INTERSECTION_ID": "2", "FEATURE_CODE_DESC": "Major Arterial"},
            {"FROM_INTERSECTION_ID": "2", "TO_INTERSECTION_ID": "3", "FEATURE_CODE_DESC": "Trail"},
            {"FROM_INTERSECTION_ID": "4", "TO_INTERSECTION_ID": "5", "FEATURE_CODE_DESC": "Trail"},
            {"FROM_INTERSECTION_ID": "6", "TO_INTERSECTION_ID": "", "FEATURE_CODE_DESC": "Local"},
            {"FROM_INTERSECTION_ID": "8", "TO_INTERSECTION_ID": "", "FEATURE_CODE_DESC": "Collector"},
            {"FROM_INTERSECTION_ID": "9", "TO_INTERSECTION_ID": "", "FEATURE_CODE_DESC": "Trail"},
        ])
        self.idx, self.skipped, self.crossings = places.index([
            crossing("1", "Main St / O'Connor Dr", 43.70, -79.40),
            crossing("1", "Main St / O'Connor Dr", 43.70, -79.40),          # the same place, second level
            crossing("2", "Main St / Side Rd", 43.71, -79.40, "Pseudo Intersection-Overpass/Underpass"),   # one level lists two names,
            crossing("2", "Main St / Creek Trl / Side Rd", 43.71, -79.40, "Major-Multi Level"),              # another all three
            crossing("4", "Creek Trl / Park Trl", 43.72, -79.41, "Lesser-Single Level"),
            crossing("6", "Split Rd / Wide Ave", 43.7300, -79.4200),
            crossing("7", "Split Rd / Wide Ave", 43.7305, -79.4200),         # 56 m north: one divided road
            crossing("8", "Long Rd / Winding Rd", 43.60, -79.50),
            crossing("9", "Long Rd / Winding Rd", 43.61, -79.50),            # 1.1 km apart
            crossing("10", "Nowhere St / Lost Rd", 10.0, 10.0),              # not in the city
            {"INTERSECTION_ID": "11", "INTERSECTION_DESC": "Bad St / Worse St", "geometry": "{"},
            {"INTERSECTION_ID": "12", "INTERSECTION_DESC": "Twin St / Pair Ave", "geometry": json.dumps(
                {"type": "MultiPoint", "coordinates": [[-79.30, 43.70], [-79.30, 43.71]]})},   # two points in one row
            {"INTERSECTION_ID": "13", "INTERSECTION_DESC": "Dot St / Point Ave", "geometry": json.dumps(
                {"type": "Point", "coordinates": [-79.31, 43.70]})},
            crossing("4", "Same Spot Rd / Other Rd", 43.74, -79.43, "Lesser-Single Level"),   # a trail's id first,
            crossing("6", "Same Spot Rd / Other Rd", 43.74, -79.43),         # then a street's, at the same point
        ], lines)

    def test_index(self):
        self.assertEqual(self.skipped, 2)
        self.assertEqual(self.idx[("MAIN ST", "OCONNOR DR")], [(43.70, -79.40, True, "1")])
        self.assertEqual(self.crossings["1"], [43.70, -79.40, "major arterial", 2, "minor"])
        # the biggest street wins; and it is a meeting of streets if any of its levels says so
        self.assertEqual(self.crossings["2"], [43.71, -79.40, "major arterial", 3, "major"])
        # a trail's crossing keeps the city's word for it
        self.assertEqual(self.crossings["4"][4], "lesser")
        self.assertEqual(self.crossings["12"][4], "")    # the file gave no class
        self.assertEqual([places.city_class(x) for x in ("Minor-Single Level", "Major-Multi Level", "Lesser-Single Level",
                                                         "Pseudo Intersection-Overpass/Underpass", "Cul de Sac-Single Level",
                                                         "Expressway Interchange-Single Level", "Statistical-Single Level",
                                                         "Error No Domain Descrption", "", None)],
                         ["minor", "major", "lesser", "pseudo", "cul de sac", "interchange", "statistical", "", "", ""])
        self.assertEqual((self.crossings["4"][2], self.crossings["6"][2], self.crossings["13"][2]), ("offroad", "local", "offroad"))
        self.assertNotIn("10", self.crossings)
        self.assertEqual(self.idx[("OTHER RD", "SAME SPOT RD")], [(43.74, -79.43, True, "6")])   # the street's id wins
        self.assertIn(("CREEK TRL", "SIDE RD"), self.idx)   # every pair of a three-way meeting
        self.assertNotIn(("LOST RD", "NOWHERE ST"), self.idx)

    def test_locate(self):
        self.assertEqual(places.locate("O'CONNOR DR", "MAIN ST", self.idx), ["one", "road", "43.700000", "-79.400000", "0", "", "1"])
        self.assertEqual(places.locate("CREEK TRL", "PARK TRL", self.idx)[:2], ["one", "offroad"])
        near = places.locate("SPLIT RD", "WIDE AVE", self.idx)
        self.assertEqual(near[:4], ["near", "road", "43.730250", "-79.420000"])
        self.assertEqual((near[4], near[6]), ("56", "6 7"))   # equally far from the middle: by id
        far = places.locate("LONG RD", "WINDING RD", self.idx)
        self.assertEqual((far[0], far[2], far[3]), ("several", "", ""))
        self.assertEqual(far[5:], ["43.600000 -79.500000 road;43.610000 -79.500000 offroad", "8 9"])
        self.assertAlmostEqual(int(far[4]), 1112, delta=3)
        self.assertEqual(places.locate("MAIN ST", "NO SUCH ST", self.idx), ["none", "", "", "", "", "", ""])
        self.assertEqual(places.locate("PAIR AVE", "TWIN ST", self.idx)[0], "several")   # both points of the row count
        self.assertEqual(places.locate("DOT ST", "POINT AVE", self.idx)[:3], ["one", "offroad", "43.700000"])

    def test_norm_and_metres(self):
        self.assertEqual(places.norm("  St.  Clair  Ave w "), "ST CLAIR AVE W")
        self.assertEqual(places.norm("Sewell\u2019s Rd"), "SEWELLS RD")
        self.assertAlmostEqual(places.metres((43.7, -79.4), (43.7, -79.39)), 804, delta=3)

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            with open(os.path.join(d, "raw", "centreline.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["FROM_INTERSECTION_ID", "TO_INTERSECTION_ID", "FEATURE_CODE_DESC", "geometry"])
                w.writerow(["1", "2", "Local", "{}"])
            with open(os.path.join(d, "raw", "intersections.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["INTERSECTION_ID", "INTERSECTION_DESC", "CLASSIFICATION_DESC", "geometry"])
                w.writerow(["1", "A Ave / B St", "Minor-Single Level", '{"type": "MultiPoint", "coordinates": [[-79.4, 43.7]]}'])
            with open(os.path.join(d, "dead_animals.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(extract.OUT)
                w.writerow(["2025-03-01 10:00:00", "wildlife", "Closed", "intersection", "", "A AVE", "B ST", "W", "t"])
                w.writerow(["2025-03-02 10:00:00", "domestic", "Closed", "intersection", "", "A AVE", "B ST", "W", "t"])
                w.writerow(["2025-03-03 10:00:00", "wildlife", "Closed", "intersection", "", "A AVE", "Z ST", "W", "t"])
                w.writerow(["2025-03-04 10:00:00", "wildlife", "Closed", "postal", "M4L", "", "", "W", "t"])
            code, out, _ = run(places, d)
            self.assertEqual(code, 0)
            with open(os.path.join(d, "places.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got, [places.OUT, ["A AVE", "B ST", "one", "road", "43.700000", "-79.400000", "0", "", "1"],
                                   ["A AVE", "Z ST", "none", "", "", "", "", "", ""]])
            with open(os.path.join(d, "crossings.csv"), newline="") as fh:
                self.assertEqual(list(csv.reader(fh)), [places.CROSSINGS, ["1", "43.700000", "-79.400000", "local", "2", "minor"]])
            self.assertRegex(out, r"one\s+1\s+2\s+66.7%")
            self.assertEqual(run(places, os.path.join(d, "missing"))[0], 1)


class Map(unittest.TestCase):
    def test_simplify(self):
        line = [(0, 0), (100, 1), (200, 0), (300, 90), (400, 0)]
        self.assertEqual(mapper.simplify(line, 5), [(0, 0), (200, 0), (300, 90), (400, 0)])
        self.assertEqual(mapper.simplify(line, 500), [(0, 0), (400, 0)])
        self.assertEqual(mapper.simplify([(0, 0), (5, 5)], 1), [(0, 0), (5, 5)])
        back = [(0, 0), (1000, 1), (10, 0)]   # out and back: near the endless line, far from the chord
        self.assertEqual(mapper.simplify(back, 8), back)
        ring = [(0, 0), (500, 0), (500, 500), (0, 500), (0, 0)]   # first == last: the chord has no length
        self.assertEqual(mapper.simplify(ring, 5), ring)

    def test_area_and_grid(self):
        self.assertAlmostEqual(mapper.area_m2([(0, 0), (100, 0), (100, 100), (0, 100)]),
                               100 * mapper.M_LON * 100 * mapper.M_LAT)
        self.assertEqual(mapper.grid(mapper.LON0 + 0.001, mapper.LAT0 + 0.002), (100, 200))

    def test_shapefile(self):
        outer = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
        hole = [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.2)]
        other = [(2.0, 2.0), (2.0, 3.0), (3.0, 3.0), (2.0, 2.0)]
        got = mapper.shapefile_polygons(shp_bytes([[outer, hole], [other]]))
        self.assertEqual(got, [[outer, hole], [other]])
        self.assertEqual(mapper.shapefile_polygons(shp_bytes([[other]], kind=1)), [])   # points are skipped
        null = struct.pack(">ii", 1, 2) + struct.pack("<i", 0)                           # an empty record
        self.assertEqual(mapper.shapefile_polygons(shp_bytes([])[:100] + null + shp_bytes([[other]])[100:]), [[other]])
        for bad in (b"", b"x" * 200, shp_bytes([[outer]])[:-8]):
            with self.assertRaises(ValueError):
                mapper.shapefile_polygons(bad)
        lying = bytearray(shp_bytes([[outer]]))
        lying[100 + 8 + 40:100 + 8 + 44] = struct.pack("<i", 10**6)   # claims a million points
        with self.assertRaises(ValueError):
            mapper.shapefile_polygons(bytes(lying))

    def test_ravines_drop_slivers(self):
        big = [(-79.50, 43.70), (-79.50, 43.71), (-79.49, 43.71), (-79.49, 43.70), (-79.50, 43.70)]
        tiny = [(-79.40, 43.70), (-79.40, 43.7001), (-79.3999, 43.7001), (-79.40, 43.70)]
        stray = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.0, 0.0)]   # a placeholder coordinate far from the city
        with tempfile.TemporaryDirectory() as d:
            z = os.path.join(d, "r.zip")
            with zipfile.ZipFile(z, "w") as zf:
                zf.writestr("R.shp", shp_bytes([[big], [tiny], [stray]]))
                zf.writestr("R.dbf", b"")
            got = mapper.ravines(z)
            self.assertEqual(got, [[[14000, 12000, 14000, 13000, 15000, 13000, 15000, 12000, 14000, 12000]]])
            with zipfile.ZipFile(z, "w") as zf:
                zf.writestr("readme.txt", "no shapefile here")
            with self.assertRaises(ValueError):
                mapper.ravines(z)

    def test_lines(self):
        geom = lambda pts: json.dumps({"type": "MultiLineString", "coordinates": [pts]})
        got = mapper.lines([
            {"FEATURE_CODE_DESC": "River", "geometry": geom([[-79.64, 43.58], [-79.63, 43.58], [-79.62, 43.58]])},
            {"FEATURE_CODE_DESC": "Local", "geometry": geom([[-79.64, 43.58], [-79.63, 43.58]])},
            {"FEATURE_CODE_DESC": "Expressway", "geometry": "not json"},
            {"FEATURE_CODE_DESC": "Expressway", "geometry": geom([[0, 0], [-79.63, 43.58]])},
            {"FEATURE_CODE_DESC": "Major Arterial", "geometry": json.dumps({"type": "LineString", "coordinates": [[-79.64, 43.59], [-79.63, 43.59]]})},
        ])
        self.assertEqual(got, {"water": [[0, 0, 2000, 0]], "arterial": [[0, 1000, 1000, 1000]]})

    def test_lines_keep_the_segments_asked_for(self):
        geom = json.dumps({"type": "LineString", "coordinates": [[-79.64, 43.58], [-79.63, 43.58]]})
        shapes = {"7": None, "9": None}
        got = mapper.lines([{"CENTRELINE_ID": "7", "FEATURE_CODE_DESC": "Local", "geometry": geom},
                            {"CENTRELINE_ID": "8", "FEATURE_CODE_DESC": "Major Arterial", "geometry": geom}], keep=shapes)
        self.assertEqual((got, shapes), ({"arterial": [[0, 0, 1000, 0]]}, {"7": geom, "9": None}))

    def test_stretches(self):
        geom = lambda *pts: json.dumps({"type": "LineString", "coordinates": pts})
        row = {"rank": "2", "street": "A Ave", "from": "B St & B St Trl & D Rd", "to": "C Ramp & E Ramp & more", "length_m": "300", "per_year": "1.50", "per_km_year": "5.00",
               "address_share": "0.25", "passage": "", "ids": "7 9"}
        shapes = {"7": geom([-79.64, 43.58], [-79.63, 43.58]), "9": geom([-79.63, 43.58], [-79.62, 43.59])}
        got = mapper.stretch_records([row, dict(row, rank="1", ids="9")], shapes)
        self.assertEqual([(s["rank"], s["line"]) for s in got], [(1, [[1000, 0, 2000, 1000]]), (2, [[0, 0, 1000, 0], [1000, 0, 2000, 1000]])])
        self.assertEqual((got[1]["from"], got[1]["to"], got[1]["length_m"], got[1]["address_share"]), ("B St / D Rd", "C Ramp", 300, 0.25))
        with self.assertRaisesRegex(ValueError, "no segment 9 .* tools/stretches"):   # the centreline file is newer than the ranking
            mapper.stretch_records([row], {"7": shapes["7"], "9": None})
        with self.assertRaisesRegex(ValueError, "stretch 2 .* no line"):              # nothing of it lies in the city
            mapper.stretch_records([row], {"7": geom([0, 0], [1, 1]), "9": geom([0, 0], [1, 1])})

    def test_odd_places(self):
        self.assertEqual(mapper.without_ramps("A St / B Rd / A N B Ramp / B Rd Trl"), "A St / B Rd")
        self.assertEqual(mapper.without_ramps("A St / A N B Ramp"), "A St / A N B Ramp")
        recs = [{"name": "A St / C St", "events": 3}, {"name": "A St / B St", "events": 30}, {"name": "X St / Y St", "events": 9}]
        at = lambda ids, match="one": {"match": match, "ids": ids}
        places = {("A ST", "C ST"): at("1"), ("A ST", "B ST"): at("1"), ("X ST", "Y ST"): at("2 3", "several"), ("Q ST", "Z ST"): at("4")}
        row = {"kind": "more", "rank": "1", "id": "1", "intersection": "A St / B St / C St", "events": "33", "expected": "10.4",
               "events_2022_2026": "12", "expected_2022_2026": "3.6", "ravine_m": "20.5"}
        mapper.mark_odd(recs, places, [row, dict(row, kind="fewer", id="2")])
        self.assertEqual([("odd" in r) for r in recs], [False, True, False])          # the name most reports use for it
        self.assertEqual(recs[1]["odd"], {"rank": 1, "name": "A St / B St / C St", "events": 33, "expected": 10.4, "recent": 12,
                                          "recent_expected": 3.6, "ravine_m": 20.5})
        for lost in ("2", "4", "5"):                                                  # not placed for sure, not reported, unknown
            with self.assertRaisesRegex(ValueError, "tools/odd --reveal again"):
                mapper.mark_odd(recs, places, [dict(row, id=lost)])
        self.assertEqual(mapper.optional(os.path.join("no", "such", "odd.csv")), [])

    def test_nice(self):
        self.assertEqual(mapper.nice("O'CONNOR DR"), "O'Connor Dr")
        self.assertEqual(mapper.nice("SEWELL'S RD"), "Sewell's Rd")
        self.assertEqual(mapper.nice("BAYVIEW AVE"), "Bayview Ave")
        self.assertEqual(mapper.nice("MCCOWAN RD"), "McCowan Rd")

    def test_records_and_summary(self):
        t = lambda y, m, d: datetime.datetime(y, m, d, 9)
        reports = [(("A AVE", "B ST"), t(2013, 1, 1)), (("A AVE", "B ST"), t(2013, 1, 2)), (("A AVE", "B ST"), t(2015, 6, 1)),
                   (("C RD", "D RD"), t(2014, 1, 1)), (("E TRL", "F TRL"), t(2014, 2, 1)), (("G ST", "H ST"), t(2015, 2, 1))]
        where = {("A AVE", "B ST"): {"match": "one", "kind": "road", "lat": "43.7", "lon": "-79.4", "spread_m": "0", "candidates": ""},
                 ("C RD", "D RD"): {"match": "several", "kind": "road", "lat": "", "lon": "", "spread_m": "900",
                                    "candidates": "43.6 -79.5 road;43.61 -79.5 offroad"},
                 ("E TRL", "F TRL"): {"match": "near", "kind": "offroad", "lat": "43.65", "lon": "-79.45", "spread_m": "40", "candidates": ""}}
        with self.assertRaisesRegex(ValueError, "G ST / H ST: run tools/places again"):   # a stale places.csv
            mapper.records(reports, where, 3)
        where[("G ST", "H ST")] = {"match": "none", "kind": "", "lat": "", "lon": "", "spread_m": "", "candidates": ""}
        where[("I TRL", "J TRL")] = {"match": "several", "kind": "offroad", "lat": "", "lon": "", "spread_m": "500",
                                     "candidates": "43.6 -79.5 offroad;43.605 -79.5 offroad"}
        reports.append((("I TRL", "J TRL"), t(2015, 3, 1)))
        recs, years = mapper.records(reports, where, 3)
        self.assertEqual(years, [2013, 2014, 2015])
        self.assertEqual(recs[0], {"name": "A Ave / B St", "match": "one", "kind": "road", "events": 2, "reports": 3,
                                   "years": [1, 0, 1], "lat": 43.7, "lon": -79.4})
        self.assertEqual([r["name"] for r in recs], ["A Ave / B St", "C Rd / D Rd", "E Trl / F Trl", "G St / H St", "I Trl / J Trl"])
        self.assertEqual(recs[1]["candidates"], [[43.6, -79.5, 1], [43.61, -79.5, 0]])
        self.assertEqual((recs[3]["match"], "lat" in recs[3]), ("none", False))
        s = mapper.summarise(recs, years, reports, 3)
        self.assertEqual(s["all"], {"places": 5, "events": 6, "reports": 7})
        self.assertEqual(s["placed"], {"places": 2, "events": 3, "reports": 4})
        self.assertEqual((s["several"]["events"], s["none"]["events"]), (2, 1))
        self.assertEqual(s["placed_offroad"], {"places": 1, "events": 1, "reports": 1})   # the ambiguous trail pair isn't "placed"
        self.assertEqual((s["first_year"], s["last_year"], s["last_report"]), (2013, 2015, "2015-06-01"))


class Ravines(unittest.TestCase):
    def setUp(self):
        outer = [(0, 0), (1000, 0), (1000, 1000), (0, 1000)]
        hole = [(400, 400), (600, 400), (600, 600), (400, 600)]
        self.areas = ravines.Areas([[outer, hole], [[(3000, 0), (3100, 0), (3100, 100)]], [[(0, 0), (1, 1)]]])

    def test_inside_and_distance(self):
        a = self.areas
        self.assertEqual(len(a.polys), 2)                                # the two-point "polygon" is dropped
        self.assertEqual(a.distance(200, 200), 0.0)                      # inside
        self.assertAlmostEqual(a.distance(500, 500), 100.0)              # in the hole: outside, 100 m from its edge
        self.assertAlmostEqual(a.distance(1250, 500), 250.0)             # east of it
        self.assertAlmostEqual(a.distance(1300, 1400), 500.0)            # exactly at the cap
        self.assertAlmostEqual(a.distance(-30, -40), 50.0)               # off a corner
        self.assertEqual(a.distance(2000, 2000), ravines.CAP)            # further than the cap
        self.assertAlmostEqual(a.distance(1499, 500), 499.0)             # just inside the cap, several cells away
        self.assertAlmostEqual(a.distance(3050, -20), 20.0)              # the small triangle
        self.assertEqual(a.distance(-100000, 5), ravines.CAP)

    def test_xy(self):
        x, y = ravines.xy(ravines.LAT0 + 0.01, ravines.LON0 + 0.01)
        self.assertAlmostEqual(y, 1112.0)
        self.assertAlmostEqual(x, 1112.0 * ravines.KX)

    def test_events_per_crossing(self):
        t = lambda d: datetime.datetime(2020, 1, d, 9)
        reports = [(("A", "B"), t(1)), (("A", "B"), t(2)), (("A", "B"), t(20)), (("C", "D"), t(1)), (("E", "F"), t(1)), (("G", "H"), t(1)),
                   (("A", "Z"), t(21)),                                   # the same animal as on the 20th, named by another pair
                   (("K", "L"), t(1)), (("M", "N"), t(1)), (("I", "J"), t(1))]
        where = {("A", "B"): {"match": "one", "ids": "7"}, ("A", "Z"): {"match": "one", "ids": "7"},
                 ("C", "D"): {"match": "near", "ids": "9 8"},
                 ("E", "F"): {"match": "several", "ids": "1 2"}, ("G", "H"): {"match": "none", "ids": ""},
                 ("I", "J"): {"match": "one", "ids": ""},
                 ("K", "L"): {"match": "near", "ids": "50 8"},            # a trail's node beside a street's
                 ("M", "N"): {"match": "one", "ids": "50"}}
        per, lost = ravines.events_per_crossing(reports, where, 3, {"7", "8", "9"})
        self.assertEqual(dict(per), {"7": 2.0, "8": 1.5, "9": 0.5})      # a divided road shares; the trail's node gets nothing
        self.assertEqual(dict(lost), {"several": 1, "none": 1, "no id": 1, "elsewhere": 1})
        with self.assertRaisesRegex(ValueError, "run tools/places again"):
            ravines.events_per_crossing(reports + [(("X", "Y"), t(1))], where, 3, {"7"})

    def test_ratios(self):
        self.assertAlmostEqual(ravines.ratio([2, 4], [1, 1, 1, 1]), 3.0)
        self.assertTrue(math.isnan(ravines.ratio([], [1])) and math.isnan(ravines.ratio([0], [0, 0])))
        self.assertEqual(ravines.ratio([1], [0, 0]), math.inf)
        # no events far away in a quarter of the resamples: the range must reach infinity
        self.assertEqual(ravines.interval(lambda g: ravines.ratio(*g[0]), [([1, 1], [0, 1])], 400, ravines.random.Random(3))[1], math.inf)
        self.assertTrue(math.isnan(ravines.interval(lambda g: ravines.ratio(*g[0]), [([0, 0, 1], [0, 0, 1])], 400, ravines.random.Random(3))[0]))
        # two classes: near is twice far in each, though the classes differ tenfold
        groups = [([20, 20], [10, 10, 10]), ([2], [1, 1, 1, 1]), ([5], [])]
        self.assertAlmostEqual(ravines.pooled(groups), 2.0)
        self.assertTrue(math.isnan(ravines.pooled([([], [1])])))
        lo, hi = ravines.interval(ravines.pooled, groups, 200, ravines.random.Random(1))
        self.assertEqual((lo, hi), (2.0, 2.0))                           # no spread inside the groups, none in the interval
        lo, hi = ravines.interval(lambda g: ravines.ratio(*g[0]), [([0, 2, 4, 6] * 20, [1, 2, 3] * 30)], 300, ravines.random.Random(1))
        self.assertTrue(lo < 1.5 < hi and hi - lo < 1.0)
        self.assertEqual(ravines.interval(ravines.pooled, groups, 200, ravines.random.Random(5)),
                         ravines.interval(ravines.pooled, groups, 200, ravines.random.Random(5)))

    def test_bands(self):
        got = [ravines.band_of(d) for d in (0, 0.5, 49.9, 50, 99.9, 100, 250, 499.9, 500)]
        self.assertEqual(got, ["inside a ravine area", "within 50 m", "within 50 m", "50 to 100 m", "50 to 100 m",
                               "100 to 250 m", "250 to 500 m", "250 to 500 m", "500 m or more"])

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            sq = [(-79.50, 43.70), (-79.50, 43.71), (-79.49, 43.71), (-79.49, 43.70), (-79.50, 43.70)]
            with zipfile.ZipFile(os.path.join(d, "raw", "ravine.zip"), "w") as z:
                z.writestr("R.shp", shp_bytes([[sq]]))
            with open(os.path.join(d, "crossings.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(places.CROSSINGS)
                w.writerow(["1", "43.705", "-79.495", "local", "2", "minor"])        # inside
                w.writerow(["2", "43.7105", "-79.495", "local", "2", "minor"])       # 56 m north of it
                w.writerow(["3", "43.75", "-79.495", "local", "3", "major"])         # far
                w.writerow(["4", "43.76", "-79.495", "local", "2", "minor"])         # far, nothing reported
                w.writerow(["5", "43.705", "-79.495", "offroad", "2", "minor"])      # not a street: left out
                w.writerow(["6", "43.705", "-79.495", "local", "1", "minor"])        # one name: left out
                w.writerow(["7", "43.705", "-79.495", "local", "2", "lesser"])       # a street and a trail: left out,
                w.writerow(["8", "43.76", "-79.495", "local", "2", "pseudo"])        # a street and a river: left out,
                w.writerow(["9", "43.76", "-79.495", "local", "2", ""])              # and so is a place of no known class
            with open(os.path.join(d, "places.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(places.OUT)
                w.writerow(["A", "B", "one", "road", "43.705", "-79.495", "0", "", "1"])
                w.writerow(["C", "D", "one", "road", "43.75", "-79.495", "0", "", "3"])
                w.writerow(["E", "F", "one", "offroad", "43.705", "-79.495", "0", "", "5"])
                w.writerow(["I", "J", "one", "road", "43.705", "-79.495", "0", "", "7"])
                w.writerow(["G", "H", "several", "road", "", "", "900", "x", "8 9"])
            with open(os.path.join(d, "dead_animals.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(extract.OUT)
                for day, a, b in ((1, "A", "B"), (10, "A", "B"), (20, "A", "B"), (1, "C", "D"), (1, "E", "F"), (1, "G", "H"), (1, "I", "J")):
                    w.writerow([f"2020-01-{day:02d} 09:00:00", "wildlife", "Closed", "intersection", "", a, b, "W", "t"])
            code, out, err = run(ravines, "--boot", "100", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("4 street intersections with two or more names; 4 events at them, 2020-2020", out)
            self.assertIn("listed but not compared: 3 places the city doesn't class as streets meeting", out)
            self.assertIn("one street over another), with 1 events", out)
            self.assertIn("not placed: 1 events at pairs that meet in several places, 0 at names the city's file lacks, 1 at crossings", out)
            self.assertIn("2 intersections (50%)", out)
            self.assertRegex(out, r"local\s+2\s+2\s+1\.50\s+0\.50\s+3\.00")
            with open(os.path.join(d, "ravines.csv"), newline="") as fh:
                self.assertEqual(list(csv.reader(fh)), [
                    ["id", "road_class", "ravine_m", "events", "city_class"],
                    ["1", "local", "0.0", "3", "minor"], ["2", "local", "55.6", "0", "minor"],
                    ["3", "local", "500.0", "1", "major"], ["4", "local", "500.0", "0", "minor"],
                    # listed with their events, for the shortlist; not compared
                    ["7", "local", "0.0", "1", "lesser"], ["8", "local", "500.0", "0", "pseudo"], ["9", "local", "500.0", "0", ""]])
            # a crossings.csv from before the city's class was added: say what to do
            with open(os.path.join(d, "crossings.csv")) as fh:
                kept = fh.read()
            with open(os.path.join(d, "crossings.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(places.CROSSINGS[:5])
                w.writerow(["1", "43.705", "-79.495", "local", "2"])
            code, _, err = run(ravines, "--boot", "100", d)
            self.assertEqual(code, 1)
            self.assertIn("city_class", err)
            with open(os.path.join(d, "crossings.csv"), "w", newline="") as fh:
                fh.write(kept)
            # a shapefile in some other coordinate system must not be taken for ravines (or fill the memory)
            with zipfile.ZipFile(os.path.join(d, "raw", "ravine.zip"), "w") as z:
                z.writestr("R.shp", shp_bytes([[[(0.0, 0.0), (0.0, 600000.0), (600000.0, 600000.0), (0.0, 0.0)]]]))
            self.assertEqual(run(ravines, "--boot", "100", d)[0], 1)
            for bad in (["--near", "0"], ["--near", "900"], ["--boot", "5"], ["--days", "nan"], ["--near"], ["--what"]):
                self.assertEqual(run(ravines, *bad, d)[0], 1)
            self.assertEqual(run(ravines, os.path.join(d, "missing"))[0], 1)


class Traffic(unittest.TestCase):
    def test_number(self):
        self.assertEqual([traffic.number(x) for x in ("12.5", "0", "", "None", None, "nan", "inf", "abc")],
                         [12.5, 0.0, None, None, None, None, None, None])

    def test_midblock_takes_the_main_street(self):
        segments = {"s1": ("1", "2", "local"), "s2": ("2", "3", "collector"), "s3": ("3", "", "collector"),
                    "s4": ("4", "5", "local"), "s5": ("6", "7", "local"), "s6": ("6", "7", "local"), "s7": ("6", "", "local")}
        class_of = {"1": "local", "2": "collector", "3": "collector", "4": "local", "5": "local", "6": "local", "7": "local"}
        rows = [
            {"centreline_id": "s1", "avg_daily_vol": "1000", "avg_85th_percentile_speed": "45.5"},  # a side street at crossing 2
            {"centreline_id": "s2", "avg_daily_vol": "9000", "avg_85th_percentile_speed": ""},      # its main street, no speed measured
            {"centreline_id": "s3", "avg_daily_vol": "500", "avg_85th_percentile_speed": "999"},    # not a street speed
            {"centreline_id": "s4", "avg_daily_vol": "", "avg_85th_percentile_speed": "40"},        # no volume: unusable
            {"centreline_id": "zz", "avg_daily_vol": "100", "avg_85th_percentile_speed": "40"},     # unknown street
            {"centreline_id": "s4", "avg_daily_vol": "-5", "avg_85th_percentile_speed": "40"},
            {"centreline_id": "s5", "avg_daily_vol": "700", "avg_85th_percentile_speed": ""},       # equal volumes at 6 and 7:
            {"centreline_id": "s6", "avg_daily_vol": "700", "avg_85th_percentile_speed": "38"},     # the one with a speed wins
            {"centreline_id": "s7", "avg_daily_vol": "700", "avg_85th_percentile_speed": "41"},     # then the higher id
        ]
        want = {"1": (1000.0, 45.5), "2": (9000.0, None), "3": (9000.0, None), "6": (700.0, 41.0), "7": (700.0, 38.0)}
        self.assertEqual(traffic.midblock(rows, segments, class_of), want)
        self.assertEqual(traffic.midblock(rows[::-1], segments, class_of), want)   # whatever the order of the rows

    def test_at_intersections_takes_the_latest_or_nothing(self):
        row = lambda **kw: {"centreline_type": "2", "centreline_id": "7", "count_duration": "14", "total_vehicle": "100",
                            "total_pedestrian": "10", "latest_count_date": "2024-01-01", **kw}
        got = traffic.at_intersections([
            row(), row(latest_count_date="2025-06-01", total_vehicle="300", count_duration="8R"), row(latest_count_date="2023-01-01", total_vehicle="5"),
            row(centreline_id="8", centreline_type="1"),            # a stretch of street, not an intersection
            row(centreline_id="9", count_duration="24"),            # a kind of count we don't know
            row(centreline_id="10", total_pedestrian=""),           # incomplete
            row(centreline_id="11", total_vehicle="0"),
            row(centreline_id="12", total_pedestrian="0"),          # nobody walking is a real count
            row(centreline_id="13"), row(centreline_id="13", latest_count_date="2025-01-01", total_pedestrian=""),   # the latest is incomplete
        ])
        self.assertEqual(got, {"7": (300.0, 10.0, "8R"), "12": (100.0, 0.0, "14")})

    def test_bands(self):
        rows = [{"v": i} for i in range(100)]
        cut = traffic.bands(rows, lambda r: r["v"], 4)
        self.assertEqual([len(b) for b in cut], [25, 25, 25, 25])
        self.assertEqual((cut[0][0]["v"], cut[3][-1]["v"]), (0, 99))
        self.assertEqual(len(traffic.bands(rows[:45], lambda r: r["v"], 10)), 2)   # 45 rows only fill two bands of 20
        self.assertEqual(len(traffic.bands(rows[:5], lambda r: r["v"], 10)), 1)
        # equal values never land in two bands, whatever order the rows come in
        tied = [{"v": 1, "i": i} for i in range(30)] + [{"v": 2, "i": i} for i in range(30)] + [{"v": 3, "i": i} for i in range(20)]
        for rows in (tied, tied[::-1], tied[1::2] + tied[::2]):
            cut = traffic.bands(rows, lambda r: r["v"], 4)
            self.assertEqual([sorted({r["v"] for r in b}) for b in cut], [[1], [2], [3]])
        self.assertEqual(len(traffic.bands([{"v": 5}] * 100, lambda r: r["v"], 4)), 1)

    def test_split(self):
        ask = lambda r: r["a"]
        band = [{"a": 0}] * 9 + [{"a": 1}] * 11
        up, down = traffic.split(band, ask)
        self.assertEqual((len(up), len(down)), (11, 9))                    # ties stay together; the fairest cut is taken
        self.assertIsNone(traffic.split([{"a": 0}] * 19 + [{"a": 1}], ask))   # a "half" of one is no comparison
        self.assertIsNone(traffic.split([{"a": 4}] * 20, ask))
        up, down = traffic.split([{"a": v} for v in (5, 1, 4, 2, 3, 6)], ask)
        self.assertEqual((sorted(ask(r) for r in up), sorted(ask(r) for r in down)), ([4, 5, 6], [1, 2, 3]))

    def test_halves_hold_one_thing_equal(self):
        # Events depend on volume only; speed rises with volume. Held equal, speed shows nothing.
        rows = [{"vol": v, "speed": 30 + v + (i % 2), "events": float(v)} for v in range(1, 9) for i in range(40)]
        groups, ups, downs = traffic.halves(rows, lambda r: r["vol"], lambda r: r["speed"], 8)
        self.assertEqual(len(groups), 8)
        self.assertAlmostEqual(traffic.pooled(groups), 1.0)
        self.assertEqual((len(ups), len(downs)), (160, 160))
        self.assertTrue(statistics.median(ups) > statistics.median(downs))
        # not held equal (one band), the same data would say that faster means more events
        naive, _, _ = traffic.halves(rows, lambda r: 0, lambda r: r["speed"], 1)
        self.assertGreater(traffic.pooled(naive), 2.0)
        # a band where everything has the same speed can't be split
        flat = [{"vol": 1, "speed": 40, "events": 1.0} for _ in range(40)]
        self.assertEqual(traffic.halves(flat, lambda r: r["vol"], lambda r: r["speed"], 2)[0], [])
        self.assertEqual(traffic.halves(rows[:5], lambda r: r["vol"], lambda r: r["speed"], 2)[0], [])   # too few
        # thirty rows fill only one band: asked to hold volume equal, that would hold nothing equal
        self.assertEqual(traffic.halves(rows[:30], lambda r: r["vol"], lambda r: r["speed"], 10)[0], [])

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            with open(os.path.join(d, "ravines.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["id", "road_class", "ravine_m", "events", "city_class"])
                for i in range(1, 201):
                    w.writerow([str(i), "local", "500.0", str(i % 5 + (2 if i > 100 else 0)), "minor"])
                w.writerow(["900", "collector", "12.5", "1.5", "major"])
                w.writerow(["901", "local", "3.0", "50", "pseudo"])       # a street over a creek: listed, not compared
            with open(os.path.join(d, "raw", "centreline.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["CENTRELINE_ID", "FROM_INTERSECTION_ID", "TO_INTERSECTION_ID", "FEATURE_CODE_DESC", "geometry"])
                for i in range(1, 201):
                    w.writerow([f"s{i}", str(i), "", "Local", "{}"])
                w.writerow(["s900", "900", "", "Local", "{}"])           # a side street at the collector crossing
                w.writerow(["s901", "901", "", "Local", "{}"])
            with open(os.path.join(d, "raw", "counts_midblock.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["centreline_id", "avg_daily_vol", "avg_85th_percentile_speed"])
                for i in range(1, 201):
                    w.writerow([f"s{i}", str(100 * i), str(30 + i % 7) if i != 3 else ""])
                w.writerow(["s900", "400", "33"])
                w.writerow(["s901", "20000", "60"])
            with open(os.path.join(d, "raw", "counts_intersections.csv"), "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["centreline_type", "centreline_id", "count_duration", "total_vehicle", "total_pedestrian", "latest_count_date"])
                for i in range(1, 121):
                    w.writerow(["2", str(i), "14", str(50 * i), str(i % 9), "2025-01-01"])
            code, out, err = run(traffic, "--boot", "100", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("201 compared intersections: 200 have a daily count on their main street (199 with a speed), 120 have their own count", out)
            # four groups of 50 by volume; events average 2 in the lower hundred and 4 in the upper
            self.assertRegex(out, r"local\s+2550 a day:\s+2\.00\s+7550 a day:\s+2\.00\s+12550 a day:\s+4\.00\s+17550 a day:\s+4\.00")
            self.assertRegex(out, r"FASTER, with daily volume held equal[^\n]*\n[^\n]*\n[^\n]*\nmajor arterial\s+0\s+\(too few to compare\)")
            self.assertRegex(out, r"local, 14\s+120\s")
            with open(os.path.join(d, "traffic.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got[0], traffic.OUT)
            self.assertEqual(got[1], ["1", "local", "1", "500.0", "100", "31", "50", "1", "14", "minor"])
            self.assertEqual(got[3], ["3", "local", "3", "500.0", "300", "", "150", "3", "14", "minor"])
            self.assertEqual(got[201], ["900", "collector", "1.5", "12.5", "", "", "", "", "", "major"])   # its side street's count isn't its own
            # the place that isn't an intersection of streets is written with its traffic, and took no part above
            self.assertEqual(got[202], ["901", "local", "50", "3.0", "20000", "60", "", "", "", "pseudo"])
            with open(os.path.join(d, "raw", "counts_intersections.csv"), "w", newline="") as fh:
                fh.write("centreline_id,total_vehicle\n1,5\n")
            code, _, err = run(traffic, "--boot", "100", d)
            self.assertEqual(code, 1)
            self.assertIn("counts_intersections.csv has no column centreline_type", err)
            self.assertEqual(run(traffic, "--boot", "5", d)[0], 1)
            self.assertEqual(run(traffic, "--boot")[0], 1)
            self.assertEqual(run(traffic, os.path.join(d, "missing"))[0], 1)


class Shortlist(unittest.TestCase):
    def test_names_for(self):
        t = datetime.datetime(2020, 1, 1)
        where = {("A", "B"): {"match": "one", "ids": "7"}, ("A", "C"): {"match": "one", "ids": "7"},
                 ("D", "E"): {"match": "near", "ids": "8 9"}, ("F", "G"): {"match": "several", "ids": "7 8"}}
        reports = [(("A", "C"), t)] * 3 + [(("A", "B"), t)] * 3 + [(("D", "E"), t), (("F", "G"), t), (("X", "Y"), t)]
        got = shortlist.names_for(reports, where, {"7", "8"})
        self.assertEqual(got, {"7": ("A", "B"), "8": ("D", "E")})   # a tie goes to the first in the alphabet; 9 wasn't asked for

    def test_rank(self):
        t = lambda y: datetime.datetime(y, 6, 1)
        at = {"1": [(t(2013), 1.0), (t(2025), 1.0), (t(2025), 0.5)], "2": [(t(2022), 1.0), (t(2023), 1.0), (t(2024), 0.5)],
              "3": [(t(2014), 1.0)]}
        rows = [{"id": i, "cls": "major arterial", "ravine_m": 5.0, "day_volume": None} for i in ("3", "2", "1", "4")]
        got = shortlist.rank(rows, at, 2013, 2026)
        self.assertEqual([(r["id"], r["events"], r["recent"], r["years"]) for r in got],
                         [("2", 2.5, 2.5, 3), ("1", 2.5, 1.5, 2), ("3", 1.0, 0.0, 1), ("4", 0, 0, 0)])   # equal events: the more recent first
        # seven thirds and two-and-a-third are the same number, whatever floating point makes of them
        third = [(t(2025), 1 / 3)] * 7
        mixed = [(t(2013), 1.0), (t(2014), 1.0), (t(2013), 1 / 3)]
        got = shortlist.rank(rows[:2], {"3": mixed, "2": third}, 2013, 2026)
        self.assertEqual([r["id"] for r in got], ["2", "3"])
        self.assertEqual([shortlist.amount(x) for x in (7718.0, 0.5, 12.34, 0)], ["7718", "0.5", "12.3", "0"])

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            def write(name, header, rows):
                with open(os.path.join(d, name), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rows)
            write("traffic.csv", traffic.OUT, [
                ["1", "major arterial", "3", "20.0", "30000", "", "", "", "", "major"],
                ["2", "minor arterial", "1", "0.0", "", "", "", "", "", "pseudo"],      # an arterial over a creek
                ["3", "major arterial", "2", "400.0", "", "", "", "", "", "minor"],     # too far from a ravine
                ["4", "local", "1", "5.0", "", "", "", "", "", "minor"],                # not an arterial
                ["5", "major arterial", "0", "99.6", "", "", "", "", "", "minor"]])     # near, never reported
            write("crossings.csv", places.CROSSINGS, [[str(i), f"43.7{i}", "-79.4", "local", "2", "minor"] for i in range(1, 6)])
            write("places.csv", places.OUT, [
                ["MAIN ST", "O'CONNOR DR", "one", "road", "", "", "0", "", "1"], ["MAIN ST", "SIDE RD", "one", "road", "", "", "0", "", "2"],
                ["FAR RD", "MAIN ST", "one", "road", "", "", "0", "", "3"], ["LANE", "MAIN ST", "one", "road", "", "", "0", "", "4"]])
            rows = [("2013-05-01", "MAIN ST", "O'CONNOR DR"), ("2020-05-01", "MAIN ST", "O'CONNOR DR"), ("2026-05-01", "MAIN ST", "O'CONNOR DR"),
                    ("2024-01-01", "MAIN ST", "SIDE RD"), ("2015-01-01", "FAR RD", "MAIN ST"), ("2016-01-01", "FAR RD", "MAIN ST"),
                    ("2015-01-01", "LANE", "MAIN ST")]
            write("dead_animals.csv", extract.OUT, [[f"{day} 09:00:00", "wildlife", "Closed", "intersection", "", a, b, "W", "t"] for day, a, b in rows])
            code, out, err = run(shortlist, "--top", "2", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("3 places on an arterial within 100 m of a ravine area (60.0% of the 5 listed) have 4 events, 57.1% of all, 2013-2026", out)
            self.assertIn("2 of them are intersections of streets, with 3 of those events", out)
            self.assertRegex(out, r"1\s+3\.0\s+1\.0\s+3\s+20\s+30000\s+Main St / O'Connor Dr \(major\)\n")
            self.assertRegex(out, r"2\s+1\.0\s+1\.0\s+1\s+0\s+Main St / Side Rd \(minor\) \*\n")
            self.assertIn("* not an intersection of streets in the city's file", out)
            self.assertNotIn("never reported", out)   # third in rank, and only two were asked for
            with open(os.path.join(d, "shortlist.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got[0], shortlist.OUT)
            self.assertEqual(got[1], ["1", "Main St / O'Connor Dr", "major arterial", "3", "1", "3", "20", "30000", "43.71", "-79.4", "1", "major"])
            self.assertEqual(got[2][-2:], ["2", "pseudo"])
            self.assertEqual(got[3], ["3", "(never reported)", "major arterial", "0", "0", "0", "100", "", "43.75", "-79.4", "5", "minor"])
            self.assertEqual(len(got), 4)
            # other settings than the files were built with: refuse instead of listing numbers that don't match
            code, _, err = run(shortlist, "--from", "2020", d)
            self.assertEqual(code, 1)
            self.assertIn("count different events at 3 intersections", err)
            # the same total moved between two crossings must be noticed too
            write("traffic.csv", traffic.OUT, [
                ["1", "major arterial", "2", "20.0", "30000", "", "", "", "", "major"], ["2", "minor arterial", "2", "0.0", "", "", "", "", "", "minor"],
                ["3", "major arterial", "2", "400.0", "", "", "", "", "", "minor"], ["4", "local", "1", "5.0", "", "", "", "", "", "minor"],
                ["5", "major arterial", "0", "99.6", "", "", "", "", "", "minor"]])
            self.assertIn("count different events at 2 intersections", run(shortlist, d)[2])
            # nothing reported at any compared crossing: say so instead of dividing by zero
            write("traffic.csv", traffic.OUT, [["5", "major arterial", "0", "99.6", "", "", "", "", "", "minor"]])
            self.assertIn("nothing to rank", run(shortlist, d)[2])
            write("traffic.csv", traffic.OUT, [
                ["1", "major arterial", "3", "20.0", "30000", "", "", "", "", "major"], ["2", "minor arterial", "1", "0.0", "", "", "", "", "", "minor"],
                ["3", "major arterial", "2", "400.0", "", "", "", "", "", "minor"], ["4", "local", "1", "5.0", "", "", "", "", "", "minor"],
                ["5", "major arterial", "0", "99.6", "", "", "", "", "", "minor"]])
            self.assertEqual(run(shortlist, "--near", "1", d)[0], 0)
            for bad in (["--top", "0"], ["--near", "-1"], ["--days", "nan"], ["--top"], ["--nope"]):
                self.assertEqual(run(shortlist, *bad, d)[0], 1)
            self.assertEqual(run(shortlist, os.path.join(d, "missing"))[0], 1)


class Passages(unittest.TestCase):
    def test_passage_kind(self):
        road, parks = "City Transportation Services", "City Parks, Forestry & Recreation Services"
        cases = [
            ("Culvert", road, "Jane Street over Black Creek", "culvert"),
            ("Culvert", parks, "HIGH PARK - Bridge (  4)", None),                     # under a park path, not a street
            ("Culvert", road, "Ramp E-N (409WB - 427NB) Tunnel", None),
            ("Road Bridge", road, "Lake Shore Boulevard over Etobicoke Creek", "bridge"),
            ("Road Bridge", road, "Steeles Avenue over Don River E Branch", "bridge"),
            ("Road Bridge", road, "Ellesmere Road over Ellesmere Ravine", "bridge"),
            ("Road Bridge", road, "Brown's Line over rail - Oakville Mi 9.41", None),
            ("Road Bridge", road, "Dufferin Street over Yorkdale Dufferin ramp", None),
            ("Road Bridge", road, "Jane Street over Black Creek Drive", None),         # a street named after a creek
            ("Road Bridge", road, "Glen Road over Rosedale Valley Road", None),
            ("Road Bridge", road, "Don Valley Parkway under Don Mills Road", None),    # the road is the lower one
            ("Road Bridge", road, "Rosedale Valley Road over rail", None),             # the creek is in the street's own name
            ("Road Bridge", road, "HUMBER R. BR#3 EB 401 COLLECTOR", "bridge"),
            ("Road Bridge", road, "HUMBER R.BR 1", "bridge"),
            ("Road Bridge", road, "Main Street over Humber R.", "bridge"),
            ("Road Bridge", road, "C.P.R. OVERHEAD WIDENING BRIDGE #16", None),
            ("Road Bridge", road, "Twyn Rivers Drive over Rouge River\u00d4\u00c7\u00f4 Closed for vehicular use", "bridge"),   # as the city's table has it
            # these two rest on reading "over" and "under", not on the street-name rule
            ("Road Bridge", road, "Mill Pond Crossing over rail - Kingston Mi 3", None),
            ("Road Bridge", road, "Lower Road under Upper Road at Mimico Creek", None),
            ("Road Bridge", road, "C.N.R.O/H W.OF ISLINGTON 401 EB COLLECTORS", None),
            ("Road Bridge", road, "DIXON ROAD OVERPASS, EBL EB CORE/COLL + 1 RAMP", None),
            ("Road Bridge", road, "Bayview Avenue over Don River and Black Creek Drive", "bridge"),
            ("Pedestrian Bridge", road, "Humber River Recreational Trail over Humber River", None),   # carries no street
            ("Rail Bridge", road, "Bridge over Mimico Creek", None),
            ("road bridge", "", "Main Street OVER Some CREEK", "bridge"),
            (None, None, None, None),
        ]
        for use, category, desc, want in cases:
            self.assertEqual(passages.passage_kind(use, category, desc), want, desc)

    def test_metres_and_nearest(self):
        self.assertAlmostEqual(passages.metres(43.70, -79.40, 43.701, -79.40), 111.2, places=1)
        self.assertAlmostEqual(passages.metres(43.70, -79.40, 43.70, -79.401), 111.2 * math.cos(math.radians(43.70)), places=1)
        some = [(43.71, -79.40, "bridge", "far"), (43.7005, -79.40, "culvert", "near")]
        d, kind, desc = passages.nearest(43.70, -79.40, some)
        self.assertEqual((round(d), kind, desc), (56, "culvert", "near"))
        self.assertEqual(passages.nearest(43.70, -79.40, []), (None, "", ""))

    def data(self, d, shortlisted, structures, head=("STR_USE", "CATEGORY", "LOC_DESC", "geometry")):
        os.makedirs(os.path.join(d, "raw"), exist_ok=True)
        with open(os.path.join(d, "shortlist.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(shortlist.OUT)
            w.writerows(shortlisted)
        with open(os.path.join(d, "raw", "structures.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(head)
            w.writerows(structures)

    def test_end_to_end(self):
        point = lambda lat, lon: json.dumps({"type": "MultiPoint", "coordinates": [[lon, lat]]})
        listed = [   # rank, name, class, events, recent, years, ravine_m, day_volume, lat, lon, id, city class
            [1, "A / B", "major arterial", "40", "9", 14, 5, "30000", "43.7000", "-79.4000", "11", "major"],   # 56 m from the culvert
            [2, "C / D", "major arterial", "10", "2", 9, 5, "", "43.7500", "-79.4000", "12", "minor"],         # 5 km from anything
            [3, "E / F", "major arterial", "20.5", "2", 9, 5, "", "43.7030", "-79.4000", "13", "minor"],       # 278 m: beyond 150
            [4, "G / H", "minor arterial", "6", "1", 5, 5, "", "43.7001", "-79.4000", "14", "minor"],          # 44 m
            [5, "I / J", "minor arterial", "3", "1", 3, 5, "", "43.8000", "-79.4000", "15", "minor"],
            [6, "K / L", "major arterial", "2", "0", 2, 5, "", "", "", "16", "minor"],                         # no position
            [7, "Main St / Little Creek", "major arterial", "0.5", "0", 1, 0, "", "43.7005", "-79.4000", "17", "pseudo"],   # the culvert itself
        ]
        road = "City Transportation Services"
        built = [
            ["Culvert", road, "Main Street over  Little Creek", point(43.7005, -79.4000)],
            ["Road Bridge", road, "Main Street over rail", point(43.7500, -79.4000)],                  # not a passage
            ["Road Bridge", road, "Far Road over Big River", point(43.7545, -79.4000)],                # 500 m from C / D
            ["Road Bridge", road, "Lost Road over Lost River", point(10.0, 10.0)],                     # not in the city
            ["Road Bridge", road, "Bad Road over Bad River", "{"],
        ]
        with tempfile.TemporaryDirectory() as d:
            self.data(d, listed, built)
            code, out, err = run(passages, "--boot", "100", "--top", "3", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("5 structures in the city's file; 2 carry a road over a watercourse or valley (1 culverts, 1 bridges); "
                          "2 more had no usable point", out)
            self.assertIn("1 places on the shortlist have no position and were left out", out)
            self.assertIn("6 places on the shortlist; 3 (50%) have a passage within 150 m, and 58% of the list's events", out)
            # the culvert's own place is listed, and takes no part in the comparison
            self.assertIn("compared below: the 5 that are intersections of streets (2 with a passage within 150 m)", out)
            self.assertRegex(out, r"major arterial\s+1\s+2\s+40\.00\s+15\.25\s+2\.62")
            self.assertRegex(out, r"minor arterial\s+1\s+1\s+6\.00\s+3\.00\s+2\.00")
            self.assertIn("the busiest 3: 1 have a passage within 150 m", out)
            self.assertRegex(out, r"1\s+40\.0\s+56 m  culvert: Main Street over Little Creek   \[A / B\]")
            self.assertRegex(out, r"2\s+10\.0\s+none  within 500 m   \[C / D\]")
            self.assertNotIn("* not an intersection", out)        # none among the three shown
            self.assertIn("[Main St / Little Creek *]", run(passages, "--boot", "100", d)[1])
            with open(os.path.join(d, "passages.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got, [passages.OUT,
                                   ["1", "A / B", "major arterial", "40", "55.6", "culvert", "Main Street over Little Creek", "11", "major"],
                                   ["2", "C / D", "major arterial", "10", "", "", "", "12", "minor"],
                                   ["3", "E / F", "major arterial", "20.5", "278.0", "culvert", "Main Street over Little Creek", "13", "minor"],
                                   ["4", "G / H", "minor arterial", "6", "44.5", "culvert", "Main Street over Little Creek", "14", "minor"],
                                   ["5", "I / J", "minor arterial", "3", "", "", "", "15", "minor"],
                                   ["7", "Main St / Little Creek", "major arterial", "0.5", "0.0", "culvert", "Main Street over Little Creek", "17", "pseudo"]])
            # a wider circle takes in the third place
            code, out, _ = run(passages, "--boot", "100", "--within", "300", d)
            self.assertIn("4 (67%) have a passage within 300 m", out)
            for bad in (["--within", "0"], ["--within", "900"], ["--within", "nan"], ["--boot", "5"], ["--top", "0"], ["--top"], ["--what"]):
                self.assertEqual(run(passages, *bad, d)[0], 1, bad)
            # the city's table without a column we need, no passages at all, and no files
            self.data(d, listed, [r[:3] for r in built], head=("STR_USE", "CATEGORY", "LOC_DESC"))
            code, _, err = run(passages, d)
            self.assertEqual(code, 1)
            self.assertIn("structures.csv lacks the column(s) geometry", err)
            self.data(d, listed, built[1:2])
            self.assertEqual(run(passages, d)[0], 1)
            self.data(d, [r[:3] + ["many"] + r[4:] for r in listed], built)
            self.assertEqual(run(passages, d)[0], 1)
            self.assertEqual(run(passages, os.path.join(d, "missing"))[0], 1)


class Seasons(unittest.TestCase):
    def test_shares_and_ratios(self):
        keep = {(2020, 3), (2020, 7), (2020, 9), (2021, 6)}
        street = {(2020, 3): 1.0, (2020, 9): 1.0, (2021, 6): 1.0, (2020, 4): 5.0}   # April isn't kept: ignored
        address = {(2020, 3): 1.0, (2020, 7): 1.0, (2020, 9): 2.0, (2021, 6): 1.0}
        self.assertEqual(seasons.shares(street, [(2020, 3), (2020, 7), (2020, 9)]), {(2020, 3): 0.5, (2020, 7): 0.0, (2020, 9): 0.5})
        self.assertIsNone(seasons.shares({}, [(2020, 3)]))
        got = seasons.yearly_ratios(street, address, keep)
        self.assertEqual(dict(got), {3: [2.0], 7: [0.0], 9: [1.0], 6: [1.0]})
        # a year where the street group has nothing is skipped, not counted as all zeros
        got = seasons.yearly_ratios({(2020, 3): 1.0}, address, keep)
        self.assertEqual(dict(got), {3: [4.0], 7: [0.0], 9: [0.0]})
        # a month with events on the street and none at addresses is infinitely busier there
        got = seasons.yearly_ratios({(2020, 3): 1.0, (2020, 7): 1.0}, {(2020, 3): 2.0}, {(2020, 3), (2020, 7)})
        self.assertEqual(dict(got), {3: [0.5], 7: [float("inf")]})
        t = datetime.datetime
        counts = seasons.tally({"a": [(t(2020, 3, 1), 0.5), (t(2020, 3, 9), 1.0), (t(2020, 4, 1), 1.0)]}, {(2020, 3)})
        self.assertEqual(dict(counts["a"]), {(2020, 3): 1.5})
        self.assertEqual([seasons.amount(x) for x in (1.0, 0.5, 1 / 3, 0)], ["1", "0.5", "0.33", "0"])

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            def write(name, header, rows):
                with open(os.path.join(d, name), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rows)
            write("ravines.csv", ["id", "road_class", "ravine_m", "events", "city_class"], [
                ["1", "major arterial", "20.0", "3", "major"], ["2", "local", "300.0", "1", "minor"],
                ["3", "collector", "0.0", "1", "pseudo"], ["4", "local", "50.0", "0", "minor"]])
            write("places.csv", places.OUT, [
                ["MAIN ST", "SIDE RD", "one", "road", "", "", "0", "", "1"], ["LANE", "MAIN ST", "one", "road", "", "", "0", "", "2"],
                ["BRIDGE", "MAIN ST", "one", "road", "", "", "0", "", "3"]])
            def report(day, kind="wildlife", place="intersection", a="", b=""):
                return [f"{day} 09:00:00", kind, "Closed", place, "M1A" if place == "postal" else "", a, b, "W", "t"]
            write("dead_animals.csv", extract.OUT, [
                report("2020-03-01", a="MAIN ST", b="SIDE RD"), report("2020-03-02", a="MAIN ST", b="SIDE RD"),   # one event
                report("2020-09-10", a="MAIN ST", b="SIDE RD"), report("2020-03-05", a="LANE", b="MAIN ST"),
                report("2020-07-01", a="BRIDGE", b="MAIN ST"),   # not an intersection of streets, but July has a report at one
                report("2020-03-03", place="postal"), report("2020-07-02", place="postal"),
                report("2020-09-01", place="postal"), report("2020-09-02", place="postal"),
                report("2020-09-15", kind="expressway"), report("2020-04-01", kind="expressway"),   # April: no wildlife report at all
                report("2021-05-01", place="postal"),   # May 2021: nothing at an intersection, so left out
                report("2021-06-01", a="MAIN ST", b="SIDE RD"), report("2021-06-02", place="postal"),
                report("2020-03-04", kind="domestic", place="postal"), report("2026-03-01", place="postal")])
            code, out, err = run(seasons, "--from", "2020", "--to", "2021", d)
            self.assertEqual((code, err), (0, ""))
            gaps = out.split("left out of every group")[1].split("\n")[0]
            self.assertIn("2021-05", gaps)
            self.assertIn("2020-04", gaps)
            self.assertNotIn("2020-03", gaps)
            self.assertRegex(out, r"arterial\s+3\s+0\.0\s+0\.0\s+33\.3\s+0\.0\s+0\.0\s+33\.3\s+0\.0\s+0\.0\s+33\.3\s+0\.0\s+0\.0\s+0\.0\n")
            self.assertRegex(out, r"collector\s+0\s+\(none\)")
            self.assertRegex(out, r"address\s+5\s+0\.0\s+0\.0\s+20\.0\s+0\.0\s+0\.0\s+20\.0\s+20\.0\s+0\.0\s+40\.0")
            self.assertRegex(out, r"expressway\s+1\s+(0\.0\s+){8}100\.0")
            self.assertRegex(out, r"Mar\s+2\.00\s+1 of  1\s+4\.00\s+1 of  1\n")
            self.assertRegex(out, r"Jun\s+1\.00\s+0 of  1\n")   # local had nothing in 2021: that year is skipped
            self.assertRegex(out, r"Sep\s+1\.00\s+0 of  1\s+0\.00\s+0 of  1\n")
            self.assertRegex(out, r"Jan\s*\n")
            with open(os.path.join(d, "seasons.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got[0], seasons.OUT)
            self.assertEqual(len(got), 1 + 5 * 4)
            self.assertIn(["arterial", "2020", "3", "1"], got)
            self.assertIn(["address", "2020", "9", "2"], got)
            self.assertIn(["local", "2021", "6", "0"], got)
            self.assertNotIn("2021-05", {f"{r[1]}-{int(r[2]):02d}" for r in got[1:]})
            # reports a day apart are one event, unless asked otherwise
            self.assertRegex(run(seasons, "--days", "0", "--from", "2020", "--to", "2021", d)[1], r"arterial\s+4\s")
            self.assertIn("nothing to compare", run(seasons, "--from", "2030", "--to", "2031", d)[2])
            for bad in (["--days", "-1"], ["--days", "nan"], ["--from", "2022", "--to", "2021"], ["--from", "x"], ["--days"], ["--nope"]):
                self.assertEqual(run(seasons, *bad, d)[0], 1)
            self.assertEqual(run(seasons, os.path.join(d, "missing"))[0], 1)
            write("ravines.csv", ["id", "road_class", "ravine_m", "events"], [["1", "major arterial", "20.0", "3"]])
            self.assertIn("run tools/ravines again", run(seasons, d)[2])
            for bad in (["--days", "1e9"], ["--to", "20252025"], ["--from", "1900"]):
                self.assertEqual(run(seasons, *bad, d)[0], 1)

    def test_left_out_months_and_shared_events(self):
        with tempfile.TemporaryDirectory() as d:
            def write(name, header, rows):
                with open(os.path.join(d, name), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rows)
            write("ravines.csv", ["id", "road_class", "ravine_m", "events", "city_class"], [
                ["1", "major arterial", "20.0", "1", "major"], ["5", "collector", "20.0", "1", "minor"],
                ["3", "collector", "0.0", "1", "pseudo"]])
            write("places.csv", places.OUT, [
                ["MAIN ST", "SIDE RD", "one", "road", "", "", "0", "", "1"],
                ["MAIN ST", "WIDE AVE", "near", "road", "", "", "40", "", "1 5"],   # one event shared by two crossings
                ["BRIDGE", "MAIN ST", "one", "road", "", "", "0", "", "3"]])
            def report(day, place="intersection", a="", b=""):
                return [f"{day} 09:00:00", "wildlife", "Closed", place, "M1A" if place == "postal" else "", a, b, "W", "t"]
            # January has no address report, so it is left out; the report of February 1st
            # must stay an event of its own and not be swallowed by the one a day before
            rows = [report("2020-01-31", a="MAIN ST", b="SIDE RD"), report("2020-02-01", a="MAIN ST", b="SIDE RD"),
                    report("2020-02-10", place="postal"), report("2020-03-10", a="MAIN ST", b="WIDE AVE"),
                    report("2020-03-11", place="postal")]
            write("dead_animals.csv", extract.OUT, rows)
            code, out, err = run(seasons, "--from", "2020", "--to", "2020", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("2020-01", out.split("left out of every group")[1].split("\n")[0])
            self.assertRegex(out, r"arterial\s+1\.5\s+0\.0\s+66\.7\s+33\.3\s")
            self.assertRegex(out, r"collector\s+0\.5\s+0\.0\s+0\.0\s+100\.0\s")
            # nothing kept at a street intersection: refuse, and leave the last seasons.csv alone
            with open(os.path.join(d, "seasons.csv")) as fh:
                before = fh.read()
            write("dead_animals.csv", extract.OUT, [report("2020-01-05", a="MAIN ST", b="SIDE RD"),
                                                    report("2020-02-05", place="postal"), report("2020-02-06", a="BRIDGE", b="MAIN ST")])
            code, _, err = run(seasons, "--from", "2020", "--to", "2020", d)
            self.assertEqual(code, 1)
            self.assertIn("nothing to compare", err)
            with open(os.path.join(d, "seasons.csv")) as fh:
                self.assertEqual(fh.read(), before)

    def test_above_one_allows_for_rounding(self):
        thirds = sum([1 / 3] * 3)   # whole events split three ways
        self.assertFalse(seasons.above((thirds / 2) / (1 / 2)))
        self.assertFalse(seasons.above(1 + 1e-12))
        self.assertTrue(seasons.above(1.01))
        self.assertTrue(seasons.above(float("inf")))


class Stretches(unittest.TestCase):
    def test_ranks_spearman_top(self):
        self.assertEqual(stretches.ranks([3, 1, 2, 2]), [4.0, 1.0, 2.5, 2.5])
        self.assertAlmostEqual(stretches.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(stretches.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertTrue(math.isnan(stretches.spearman([1, 2], [1, 2])))          # too few
        self.assertTrue(math.isnan(stretches.spearman([1, 1, 1], [1, 2, 3])))    # no spread
        rows = [{"key": k, "v": v} for k, v in (("a", 5), ("b", 3), ("c", 3), ("d", 1))]
        self.assertEqual(stretches.top(rows, "v", 2), {"a", "b", "c"})            # a tie at the cut stays in
        self.assertEqual(stretches.top(rows, "v", 9), {"a", "b", "c", "d"})
        rows += [{"key": k, "v": 0} for k in "xyz"]
        self.assertEqual(stretches.top(rows, "v", 9), {"a", "b", "c", "d"})        # nothing isn't a place in the top

    def test_a_ring_road_without_gaps_ends(self):
        seg = lambda a, b: {"name": "RING RD", "a": a, "b": b, "pts": [], "xy": [], "addr": False, "len": 100.0}
        segs = {"1": seg("A", "B"), "2": seg("B", "C"), "3": seg("C", "A")}
        ends = collections.defaultdict(list)
        for i, s in segs.items():
            ends[s["a"]].append((i, "Major Arterial", "RING RD"))
            ends[s["b"]].append((i, "Major Arterial", "RING RD"))
        got = stretches.stretches(segs, ends, {})
        self.assertEqual(len(got), 1)
        self.assertEqual(sorted(got[0][0]), ["1", "2", "3"])

    def test_gaps(self):
        segs = {"1": {"name": "MAIN ST"}, "2": {"name": "MAIN ST"}, "3": {"name": "MAIN ST"}}
        ends = {"n": [("1", "Major Arterial", "MAIN ST"), ("2", "Major Arterial", "MAIN ST")]}
        self.assertFalse(stretches.gap("n", "MAIN ST", segs, ends, {}))
        for kind in ("Local", "Laneway", "Trail", "Walkway", "Expressway Ramp"):
            ends["n"].append(("9", kind, "OTHER"))
            self.assertTrue(stretches.gap("n", "MAIN ST", segs, ends, {}), kind)
            self.assertFalse(stretches.gap("n", "MAIN ST", segs, ends, {"n": "SEUML"}), kind)   # over or under: no gap
            ends["n"].pop()
        for kind in ("River", "Creek/Tributary", "Major Railway", "Hydro Line"):
            ends["n"].append(("9", kind, "OTHER"))
            self.assertFalse(stretches.gap("n", "MAIN ST", segs, ends, {}), kind)
            ends["n"].pop()
        ends["n"].append(("9", "Local", "MAIN ST"))      # a side road with the street's own name is a gap too
        self.assertTrue(stretches.gap("n", "MAIN ST", segs, ends, {}))
        ends["n"].pop()
        ends["n"].append(("3", "Major Arterial", "MAIN ST"))   # the carriageways split here
        self.assertTrue(stretches.gap("n", "MAIN ST", segs, ends, {"n": "SEUML"}))
        self.assertTrue(stretches.gap("m", "MAIN ST", segs, collections.defaultdict(list, {"m": [("1", "Major Arterial", "MAIN ST")]}), {}))

    def seg(self, a, b, *parts, name="MAIN ST", base="Main"):
        parts = [list(p) for p in parts]
        xys = [[ravines.xy(*p) for p in part] for part in parts]
        length = sum(math.dist(xy[i], xy[i + 1]) for xy in xys for i in range(len(xy) - 1))
        return {"name": name, "base": base, "a": a, "b": b, "parts": parts, "xys": xys, "addr": False, "len": length}

    def test_read_network(self):
        line = lambda *parts: json.dumps({"type": "MultiLineString", "coordinates": [[[lon, lat] for lat, lon in p] for p in parts]})
        head = ["CENTRELINE_ID", "LINEAR_NAME_FULL", "LINEAR_NAME", "FROM_INTERSECTION_ID", "TO_INTERSECTION_ID", "FEATURE_CODE_DESC",
                "ADDRESS_L", "ADDRESS_R", "geometry"]
        A, B, C = (43.70, -79.50), (43.70, -79.49), (43.71, -79.49)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.csv")
            with open(p, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(head)
                w.writerow(["1", "Main St", "Main", "x", "y", "Major Arterial", "None", "None", line([A, B], [C, B])])   # two parts
                w.writerow(["2", "", "", "x", "", "Laneway", "None", "None", line([A, B])])      # one end missing
                w.writerow(["3", "Loop Lane", "Loop", "y", "y", "Laneway", "None", "None", line([B, C])])
                w.writerow(["4", "Cross Ave", "Cross", "y", "z", "Minor Arterial", "None", "None", "{"])   # broken shape
                w.writerow(["5", "Gap Ave", "Gap", "v", "w", "Major Arterial", "None", "None", line([A, (10.0, 10.0), B, C])])
                w.writerow(["6", "Ring Rd", "Ring", "q", "q", "Major Arterial", "None", "None", line([A, B, C, A])])   # a loop
            segs, ends, lost, arterial_ends = stretches.read_network(p)
        self.assertEqual(sorted(segs), ["1", "5", "6"])
        self.assertEqual(lost, 1)
        self.assertAlmostEqual(segs["5"]["len"], math.dist(ravines.xy(*B), ravines.xy(*C)), places=3)   # not across the bad point
        self.assertEqual(len(segs["5"]["parts"]), 1)
        self.assertEqual(arterial_ends, collections.Counter({"y": 2, "x": 1, "z": 1, "v": 1, "w": 1, "q": 2}))
        self.assertEqual([i for i, _, _ in ends["q"]], ["6", "6"])                # both ends of the loop
        one = ravines.xy(*A), ravines.xy(*B), ravines.xy(*C)
        self.assertAlmostEqual(segs["1"]["len"], math.dist(one[0], one[1]) + math.dist(one[2], one[1]), places=3)   # no edge from B to C
        self.assertEqual(sorted(i for i, _, _ in ends["x"]), ["1", "2"])        # the lane counts at the end it has
        self.assertEqual(sorted(i for i, _, _ in ends["y"]), ["1", "3", "3", "4"])   # both ends of the lane's loop; the broken arterial still joins
        self.assertTrue(stretches.gap("y", "Main St", {**segs, "9": segs["1"]}, {"y": ends["y"] + [("9", "Major Arterial", "Main St")]}, {}))

    def test_near_share_measures_every_25_m(self):
        class Half:
            def distance(self, x, y):
                return 0.0 if x < 30 else 999.0
        segs = {"1": {"xys": [[(0.0, 0.0), (48.0, 0.0)]]}}
        self.assertAlmostEqual(stretches.near_share(["1"], segs, Half(), 100), 0.5)   # two points, at 12 m and 36 m

    def test_passage_must_be_on_the_street(self):
        segs = {"1": {"base": "Main", "xys": [[(0.0, 0.0), (100.0, 0.0)]]}}
        self.assertEqual(stretches.passage_on(["1"], segs, [(50.0, 40.0, "bridge", "Other Road over Creek")]), "")
        self.assertEqual(stretches.passage_on(["1"], segs, [(50.0, 40.0, "bridge", "Main Street over Creek")]), "bridge: Main Street over Creek")
        self.assertEqual(stretches.passage_on(["1"], segs, [(50.0, 70.0, "bridge", "Main Street over Creek")]), "")
        self.assertEqual(stretches.passage_on(["1"], segs, [(50.0, 10.0, "culvert", "HUMBER R. BR#3")]), "culvert: HUMBER R. BR#3")
        self.assertEqual(stretches.passage_on(["1"], segs, [(50.0, 40.0, "bridge", "Mainland Road over Creek")]), "")   # a whole word
        creek = {"1": {"base": "Black Creek", "xys": [[(0.0, 0.0), (100.0, 0.0)]]}}
        self.assertEqual(stretches.passage_on(["1"], creek, [(50.0, 40.0, "bridge", "Lawrence Avenue over Black Creek")]), "")   # it carries Lawrence
        self.assertEqual(stretches.passage_on(["1"], creek, [(50.0, 40.0, "bridge", "Black Creek Drive over Humber River")]),
                         "bridge: Black Creek Drive over Humber River")

    def test_midpoint_follows_the_stretch(self):
        segs = {"1": self.seg("A", "B", [(43.70, -79.50), (43.70, -79.49)]),
                "2": self.seg("C", "B", [(43.70, -79.47), (43.70, -79.49)])}     # drawn from its far end
        lat, lon = stretches.midpoint(["1", "2"], "A", segs, {})
        self.assertAlmostEqual(lon, -79.485, places=4)
        lat, lon = stretches.midpoint(["2", "1"], "C", segs, {})
        self.assertAlmostEqual(lon, -79.485, places=4)
        # one segment, A to C, drawn as two parts that face each other: walked from A's position
        A, B, C = (43.70, -79.50), (43.70, -79.49), (43.70, -79.47)
        one = {"1": self.seg("A", "C", [A, B], [C, B])}
        self.assertAlmostEqual(stretches.midpoint(["1"], "A", one, {"A": A})[1], -79.485, places=4)
        self.assertAlmostEqual(stretches.midpoint(["1"], "C", one, {"C": C})[1], -79.485, places=4)

    def test_shares_and_tips(self):
        t = datetime.datetime(2020, 1, 1)
        segs = {"1": {"a": "A", "b": "B"}, "2": {"a": "B", "b": "A"}}        # a ring with its one gap at A
        arms = collections.Counter({"A": 2, "B": 2})
        got, inside = stretches.shares(["1", "2"], {"A"}, segs, arms, {"A": [(t, 1.0)], "B": [(t, 1.0), (t, 0.5)]})
        self.assertAlmostEqual(sum(s for _, s in got), 2.5)
        self.assertAlmostEqual(inside, 1.5)                                   # B is inside; A is its gap

    def test_ends_of_a_ring(self):
        ring = {"1": {"name": "RING RD", "a": "A", "b": "B"}, "2": {"name": "RING RD", "a": "B", "b": "C"},
                "3": {"name": "RING RD", "a": "C", "b": "A"}}
        ends = collections.defaultdict(list)
        for i, s in ring.items():
            ends[s["a"]].append((i, "Major Arterial", "RING RD"))
            ends[s["b"]].append((i, "Major Arterial", "RING RD"))
        (ids, a, b), = stretches.stretches(ring, ends, {})
        self.assertEqual(stretches.ends_of(a, b, "RING RD", ring, ends, {}), (set(), True))     # no gap: no tips
        ends["A"].append(("9", "Local", "SIDE ST"))
        (ids, a, b), = stretches.stretches(ring, ends, {})
        self.assertEqual((a, b), ("A", "A"))
        self.assertEqual(stretches.ends_of(a, b, "RING RD", ring, ends, {}), ({"A"}, False))   # its one gap is its tip

    def test_labels(self):
        segs = {"1": {}, "2": {}, "3": {}}
        e = lambda *x: {"n": list(x)}
        self.assertEqual(stretches.joining("n", "MAIN ST", segs, e(("1", "Major Arterial", "MAIN ST"), ("9", "Laneway", ""))),
                         "(an unnamed lane or path)")
        self.assertEqual(stretches.joining("n", "MAIN ST", segs, e(*[(i, "Major Arterial", "MAIN ST") for i in "123"])),
                         "(its carriageways split)")
        self.assertEqual(stretches.joining("n", "MAIN ST", segs, e(("1", "Major Arterial", "MAIN ST"), ("9", "Collector", "MAIN ST"))),
                         "(it goes on as a collector)")
        self.assertEqual(stretches.joining("n", "MAIN ST", segs, e(("1", "Major Arterial", "MAIN ST"), ("9", "River", "DON R"))),
                         "(street ends)")
        self.assertEqual(stretches.joining("n", "MAIN ST", segs, e(("1", "Major Arterial", "MAIN ST"), ("8", "Local", "B ST"),
                                                                   ("9", "Local", "A ST"), ("7", "Trail", "C TRL"))), "A St & B St & more")

    def test_stability_line(self):
        rows = lambda odd, even: [{"key": str(i), "odd": o, "even": e} for i, (o, e) in enumerate(zip(odd, even))]
        self.assertIn("too few ranked stretches (2)", stretches.stability(rows([1, 2], [1, 2]), 5))
        self.assertIn("one half has no spread", stretches.stability(rows([1, 2, 3], [0, 0, 0]), 5))
        self.assertEqual(stretches.stability(rows([1, 2, 3, 4], [1, 2, 4, 3]), 2),
                         "from alternate years (no report in both): rank correlation 0.80; 2 stretches are in the top 2 of both halves")
        self.assertEqual(stretches.stability(rows([1, 2, 3, 4], [1, 4, 3, 2]), 2),
                         "from alternate years (no report in both): rank correlation 0.20; 1 stretches are in the top 2 of both halves")

    def test_end_to_end(self):
        line = lambda *pts: json.dumps({"type": "MultiLineString", "coordinates": [[[lon, lat] for lat, lon in pts]]})
        point = lambda lat, lon: json.dumps({"type": "MultiPoint", "coordinates": [[lon, lat]]})
        n = {"1": (43.700, -79.500), "2": (43.700, -79.497), "3": (43.700, -79.494), "4": (43.700, -79.490),
             "5": (43.700, -79.485), "6": (43.700, -79.480), "7": (43.705, -79.497), "8": (43.695, -79.490),
             "9": (43.698, -79.494), "10": (43.702, -79.485)}
        head = ["CENTRELINE_ID", "LINEAR_NAME_FULL", "FROM_INTERSECTION_ID", "TO_INTERSECTION_ID", "FEATURE_CODE_DESC",
                "ADDRESS_L", "ADDRESS_R", "LINEAR_NAME", "geometry"]
        lines = [
            ["11", "Main St", "1", "2", "Major Arterial", "1-99", "None", "Main"],
            ["12", "Main St", "2", "3", "Major Arterial", "None", "None", "Main"],
            ["13", "Main St", "4", "3", "Major Arterial", "None", "None", "Main"],          # drawn the other way
            ["14", "Main St", "4", "5", "Major Arterial", "None", "None", "Main"],
            ["15", "Main St", "5", "6", "Major Arterial", "None", "None", "Main"],
            ["21", "Cross Ave", "2", "7", "Minor Arterial", "None", "2-50", "Cross"],     # joins Main St: a gap
            ["31", "Under Rd", "4", "8", "Local", "None", "None", "Under"],               # passes under Main St: no gap
            ["41", "Little Creek", "3", "9", "Creek/Tributary", "None", "None", "Little"], # a creek under it: no gap
            ["51", "Park Trl", "5", "10", "Trail", "None", "None", "Park"],             # a trail joining: a gap
        ]
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            def write(name, header, rows):
                with open(os.path.join(d, name), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rows)
            write("raw/centreline.csv", head, [r + [line(n[r[2]], n[r[3]])] for r in lines] + [
                ["16", "Lost St", "6", "", "Major Arterial", "None", "None", "Lost", line(n["6"], n["5"])],   # no end
                ["17", "Broken St", "6", "1", "Major Arterial", "None", "None", "Broken", "{"]])                # no shape
            write("raw/intersections.csv", ["INTERSECTION_ID", "CLASSIFICATION", "geometry"],
                  [[k, "SEUML" if k == "4" else "MNRSL", point(*n[k])] for k in n])
            write("crossings.csv", places.CROSSINGS, [[k, str(lat), str(lon), "major arterial", "2", "minor"] for k, (lat, lon) in n.items()])
            pairs = {("CROSS AVE", "MAIN ST"): "2", ("LITTLE CREEK", "MAIN ST"): "3", ("MAIN ST", "UNDER RD"): "4", ("MAIN ST", "PARK TRL"): "5",
                     ("LOST ST", "MAIN ST"): "6"}
            write("places.csv", places.OUT, [[a, b, "one", "road", "", "", "0", "", i] for (a, b), i in pairs.items()])
            reports = [("2020-05-01", "CROSS AVE", "MAIN ST"), ("2021-05-01", "CROSS AVE", "MAIN ST"), ("2022-05-01", "CROSS AVE", "MAIN ST"),
                       ("2020-06-01", "LITTLE CREEK", "MAIN ST"), ("2021-06-01", "LITTLE CREEK", "MAIN ST"),
                       ("2022-06-01", "MAIN ST", "UNDER RD"), ("2020-07-01", "MAIN ST", "PARK TRL"), ("2021-07-01", "MAIN ST", "PARK TRL"),
                       ("2021-08-01", "LOST ST", "MAIN ST"),   # shared with the two broken arterials that end there
                       ("2026-07-01", "MAIN ST", "PARK TRL")]   # after --to: not counted
            write("dead_animals.csv", extract.OUT, [[f"{day} 09:00:00", "wildlife", "Closed", "intersection", "", a, b, "W", "t"]
                                                    for day, a, b in reports])
            sq = [(-79.496, 43.695), (-79.496, 43.705), (-79.486, 43.705), (-79.486, 43.695), (-79.496, 43.695)]
            with zipfile.ZipFile(os.path.join(d, "raw", "ravine.zip"), "w") as z:
                z.writestr("R.shp", shp_bytes([[sq]]))
            write("raw/structures.csv", ["STR_USE", "CATEGORY", "LOC_DESC", "geometry"], [
                ["Culvert", "City Transportation Services", "Main Street over Little Creek", point(43.700, -79.494)],
                ["Road Bridge", "City Transportation Services", "Far Road over Big River", point(43.750, -79.400)]])
            code, out, err = run(stretches, "--from", "2020", "--to", "2022", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("6 arterial segments in the city's file (2 more left out: no ends or no usable shape), in 4 stretches between gaps", out)
            self.assertIn("8.3 of the 9 placed events 2020-2022 fall to arterial stretches", out)
            self.assertIn("ranked: 2 stretches at least 250 m long with at least 50% of their length within 100 m of a ravine area (of 3 at least that long)", out)
            self.assertIn("too few ranked stretches (2) to compare alternate years", out)
            self.assertRegex(out, r"\n   1\s+1\.73\s+1\.67\s+3\s+3\s+965m\s+100%\s+0%\s+Main St: Cross Ave to Park Trl\s+\[culvert: Main Street over Little Creek\]\n")
            self.assertRegex(out, r"\n   2\s+0\.60\s+0\.33\s+0\s+3\s+556m\s+100%\s+100%\s+Cross Ave: Main St to \(street ends\)\n")
            with open(os.path.join(d, "stretches.csv"), newline="") as fh:
                got = list(csv.reader(fh))
            self.assertEqual(got[0], stretches.OUT)
            self.assertEqual(len(got), 5)
            self.assertEqual(got[1][:13], ["1", "Main St", "Cross Ave", "Park Trl", "965", "5", "1.67", "1.73", "3", "3", "1.00", "0.00",
                                           "culvert: Main Street over Little Creek"])
            self.assertEqual(got[1][15], "12 13 14")
            self.assertAlmostEqual(float(got[1][13]), 43.7, places=5)
            self.assertAlmostEqual(float(got[1][14]), -79.491, places=3)      # half way along, on the middle segment
            self.assertEqual(got[2][:4] + [got[2][12]], ["2", "Cross Ave", "Main St", "(street ends)", ""])
            with open(os.path.join(d, "stretch_events.csv"), newline="") as fh:
                each = list(csv.DictReader(fh))
            self.assertEqual(list(each[0]), stretches.OUT_EVENTS)
            by = collections.defaultdict(float)
            for r in each:
                by[r["ids"]] += float(r["share"])
            for r in got[1:]:                                   # every event of every stretch, ranked or not
                self.assertAlmostEqual(by[r[15]], float(r[5]), places=2)
            self.assertEqual({datetime.datetime.fromisoformat(r["event"]).year for r in each}, {2020, 2021, 2022})
            left = {r[15]: r for r in got[3:]}
            self.assertEqual(sorted(left), ["11", "15"])
            self.assertEqual((left["11"][0], left["11"][4], left["11"][10], left["11"][11]), ("", "241", "", "1.00"))   # too short to measure
            self.assertEqual((left["15"][0], left["15"][5]), ("", "1.33"))    # half of the trail's two, and a third at its far end
            self.assertLess(float(left["15"][10]), 0.5)                       # far enough from the ravine
            # a stricter length leaves only the long one; the alternate years can't be compared with one
            code, out, _ = run(stretches, "--from", "2020", "--to", "2022", "--min", "600", d)
            self.assertIn("ranked: 1 stretches at least 600 m long", out)
            for bad in (["--min", "-1"], ["--near", "0"], ["--near", "900"], ["--share", "2"], ["--days", "nan"], ["--from", "2023", "--to", "2022"],
                        ["--to", "20252025"], ["--top", "0"], ["--top"], ["--what"]):
                self.assertEqual(run(stretches, *bad, d)[0], 1, bad)
            self.assertEqual(run(stretches, os.path.join(d, "missing"))[0], 1)
            write("raw/centreline.csv", head[:-1], [r for r in lines])
            code, _, err = run(stretches, d)
            self.assertEqual(code, 1)
            self.assertIn("centreline.csv lacks the column(s) geometry", err)


class Pilot(unittest.TestCase):
    @staticmethod
    def city(rates, years, km=1.0):
        """Stretches with the same number of events every year, and the city's totals."""
        cands = [{"km": km, "events": [(y, 1.0, f"{i} {y} {j}") for y in years for j in range(n)]} for i, n in enumerate(rates)]
        total = collections.Counter(y for c in cands for y, _, _ in c["events"])
        return cands, total

    def test_forecast_keeps_what_is_steady(self):
        # no swings at all from year to year: every difference is real, nothing is pulled in
        cands, total = self.city([1, 2, 6], range(2000, 2010))
        got = pilot.forecast(cands, total, range(2000, 2008), range(2008, 2010))
        for g, n in zip(got, (1, 2, 6)):
            self.assertAlmostEqual(g["rate"], n)
            self.assertAlmostEqual(g["mean"], 2 * n)
            self.assertEqual((g["sum"], sum(s for _, s in g["came"])), (2 * n, 2 * n))
        self.assertEqual(pilot.best(got, 2), [2, 1])

    def test_forecast_pulls_luck_to_the_average(self):
        # wild swings from year to year, and one event more in one of them: no real difference
        years = range(2000, 2010)
        cands = [{"km": 1.0, "events": [(y, 1.0, "") for y in years for _ in range(n(y))]}
                 for n in (lambda y: y % 2 * 4 + (y == 2004), lambda y: (1 - y % 2) * 4, lambda y: 2)]
        total = collections.Counter(y for c in cands for y, _, _ in c["events"])
        got = pilot.forecast(cands, total, years, range(2010, 2011))
        self.assertAlmostEqual(got[0]["past"], 2.1)
        for g in got:
            self.assertAlmostEqual(g["rate"], 61 / 30)
        # a single stretch has nothing to be compared with
        self.assertAlmostEqual(pilot.forecast(cands[:1], total, years, range(2010, 2011))[0]["rate"], 2.1)
        # a longer stretch rests on more, and keeps more of its own rate
        rng = random.Random(4)
        mixed = [{"km": k, "events": [(y, 1.0, "") for y in range(2000, 2010) for _ in range(round(k * rng.choice(r)))]}
                 for k, r in ((1, (5, 6, 9)), (4, (5, 6, 9)), (1, (0, 1, 2)), (4, (0, 1, 2)), (1, (1, 2, 3)), (4, (1, 2, 3)))]
        tot = collections.Counter(y for c in mixed for y, _, _ in c["events"])
        got = pilot.forecast(mixed, tot, range(2000, 2010), range(2010, 2011))
        mu = sum(len(c["events"]) for c in mixed) / sum(c["km"] * 10 for c in mixed)
        kept = [(g["rate"] - mu) / (g["past"] - mu) for g in got]
        self.assertTrue(all(0 < k < 1 for k in kept))
        self.assertGreater(kept[1], kept[0])

    def test_forecast_knows_how_far_it_may_miss(self):
        # a made-up city where only chance is at work: rates drawn from a gamma, counts from a
        # Poisson, no drift. The variance has to be right for the busy stretches too.
        rng = random.Random(11)

        def poisson(m):
            n, p, stop = 0, rng.random(), math.exp(-m)
            while p > stop:
                n, p = n + 1, p * rng.random()
            return n
        cands = []
        for i in range(3000):
            rate = rng.gammavariate(1.0, 2.0)
            cands.append({"km": 1.0, "events": [(y, 1.0, "") for y in range(2000, 2010) for _ in range(poisson(rate))]})
        total = collections.Counter({y: 1000 for y in range(2000, 2010)})
        got = pilot.forecast(cands, total, range(2000, 2005), range(2005, 2010))
        top = pilot.best(got, 300)
        miss = [(got[i]["sum"] - got[i]["mean"]) ** 2 / got[i]["chance"] for i in top]
        self.assertAlmostEqual(statistics.mean(miss), 1.0, delta=0.2)
        self.assertAlmostEqual(sum(got[i]["sum"] for i in top) / sum(got[i]["mean"] for i in top), 1.0, delta=0.03)
        self.assertGreater(sum(got[i]["past"] for i in top) / sum(got[i]["rate"] for i in top), 1.05)       # luck, taken off
        # long quiet stretches and short busy ones: still a Poisson count about a rate that is nearly known
        cands = [{"km": km, "events": [(y, 1.0, "") for y in range(2000, 2030) for _ in range(poisson(km * rate))]}
                 for km, rate in [(0.3, 10.0), (3.0, 1.0)] * 150]
        total = collections.Counter({y: 1000 for y in range(2000, 2030)})
        got = pilot.forecast(cands, total, range(2000, 2025), range(2025, 2030))
        self.assertAlmostEqual(statistics.mean(g["chance"] / g["mean"] for g in got), 1.0, delta=0.35)

    def test_a_year_counts_for_what_the_city_saw(self):
        # half the reports everywhere in 2003: a small year, not a safe one
        cands, _ = self.city([4, 8], range(2000, 2003))
        for c, n in zip(cands, (2, 4)):
            c["events"] += [(2003, 1.0, "")] * n
        total = collections.Counter(y for c in cands for y, _, _ in c["events"])
        got = pilot.forecast(cands, total, range(2000, 2003), range(2003, 2004))
        self.assertAlmostEqual(got[0]["mean"], 2)
        self.assertAlmostEqual(got[1]["mean"], 4)
        # and learning from it changes nothing: against the city, neither stretch had a swing
        got = pilot.forecast(cands, total, range(2000, 2004), range(2004, 2005))
        self.assertAlmostEqual(got[0]["rate"], 3.5)
        self.assertAlmostEqual(got[1]["rate"], 7)
        # the future counts as average years
        self.assertAlmostEqual(pilot.forecast(cands, total, range(2000, 2003), range(2030, 2032))[1]["mean"], 16)

    def test_spans_of_the_past(self):
        self.assertEqual([(list(a), list(b)) for a, b in pilot.tests(2010, 2017, 2)],
                         [([2010, 2011, 2012, 2013, 2014], [2015, 2016]), ([2010, 2011, 2012, 2013, 2014, 2015], [2016, 2017])])
        self.assertEqual(pilot.tests(2010, 2015, 2), [])

    def test_drift(self):
        cands, total = self.city([1, 2, 6, 3], range(2000, 2010))
        self.assertEqual(pilot.drift(cands, total, 2000, 2009, 2), 0.0)
        self.assertTrue(math.isnan(pilot.drift(cands, total, 2000, 2005, 3)))
        # two stretches trade places half way
        for c, n in zip(cands, (6, 2, 1, 3)):
            c["events"] = [e for e in c["events"] if e[0] < 2005] + [(y, 1.0, "") for y in range(2005, 2010) for _ in range(n)]
        self.assertGreater(pilot.drift(cands, total, 2000, 2009, 2), 0.4)

    def test_shortfall_bar_and_limit(self):
        g = {"mean": 10.0, "chance": 9.0}
        self.assertAlmostEqual(pilot.shortfall([g], 4, 0.0), 2.0)
        self.assertAlmostEqual(pilot.shortfall([g], 4, 0.4), 6 / 5)       # sqrt(9 + 4 squared)
        self.assertAlmostEqual(pilot.shortfall([g, g], 8, 0.0), 12 / math.sqrt(18))
        self.assertEqual(pilot.shortfall([{"mean": 0.0, "chance": 0.0}], 0, 0.3), 0.0)
        sure = {"mean": 10.0, "chance": 0.0}                            # a forecast that can't miss
        self.assertEqual([pilot.shortfall([sure], n, 0.0) for n in (4, 10, 12)], [math.inf, 0.0, -math.inf])
        self.assertEqual(pilot.bar([0.1] * 100), pilot.Z)               # never lower than theory asks
        self.assertEqual(pilot.bar([0.0] * 95 + [3.0] * 5), pilot.Z)
        self.assertEqual(pilot.bar([0.0] * 94 + [3.0] * 6), 3.0)
        self.assertAlmostEqual(pilot.at_best(pilot.Z * 0.3, 0.3), 0.5)
        self.assertAlmostEqual(pilot.at_best(0.3, 0.4), 0.1005, places=3)
        self.assertEqual((pilot.at_best(0.5, 0.0), pilot.at_best(1.0, 0.3)), (1.0, 1.0))
        self.assertEqual((pilot.at_best(1.0, 0.7), pilot.at_best(0.54, 0.7)), (0.0, 0.0))     # even no deaths would prove nothing
        low, high = pilot.reach(g, 0.4)
        self.assertAlmostEqual(low, 10 - pilot.Z * 5)
        self.assertAlmostEqual(high, 10 + pilot.Z * 5)
        self.assertEqual(pilot.reach({"mean": 1.0, "chance": 9.0}, 0.0)[0], 0.0)

    def test_how_often_the_range_held(self):
        cands, total = self.city([1, 2, 6], range(2000, 2010))
        self.assertEqual(pilot.inside(cands, total, 2000, 2009, 2, 0.0, 3), 1.0)
        # two of them trade places half way: the range must miss them after that
        for c, n in zip(cands, (6, 2, 1)):
            c["events"] = [e for e in c["events"] if e[0] < 2005] + [(y, 1.0, "") for y in range(2005, 2010) for _ in range(n)]
        self.assertLess(pilot.inside(cands, total, 2000, 2009, 2, 0.0, 3), 0.7)
        self.assertTrue(math.isnan(pilot.inside(cands, total, 2000, 2005, 3, 0.0, 3)))

    def test_trials_take_away_what_the_fence_prevents(self):
        got = [{"rate": 1.0, "mean": 10.0, "chance": 10.0, "came": [(f"{i} {j}", 1.0) for j in range(10)]} for i in range(5)]
        rng = random.Random(1)
        self.assertEqual(set(pilot.trials([got], 2, 0.0, 0.0, 100, rng)), {0.0})
        self.assertAlmostEqual(pilot.trials([got], 2, 1.0, 0.0, 100, rng)[0], 20 / math.sqrt(20))
        half = pilot.trials([got, got], 1, 0.5, 0.0, 4000, rng)
        self.assertEqual(len(half), 4000)
        self.assertAlmostEqual(sum(half) / len(half), 5 / math.sqrt(10), delta=0.05)
        # two neighbours with half of one event each: it is prevented in both or in neither
        both = [{"rate": 1.0, "mean": 0.5, "chance": 0.5, "came": [("one", 0.5)]} for _ in range(2)]
        self.assertEqual({round(z, 6) for z in pilot.trials([both], 2, 0.5, 0.0, 400, rng)}, {0.0, 1.0})

    def test_end_to_end(self):
        rng = random.Random(8)
        with tempfile.TemporaryDirectory() as d:
            def write(name, header, rows):
                with open(os.path.join(d, name), "w", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(header)
                    w.writerows(rows)
            rows, each = [], []
            for n in range(30):
                mine = [[f"s{n:02d}", f"{y}-05-01T08:{n:02d}:{j:02d}", "0.500000"] for y in range(2010, 2022) for j in range(rng.randrange(0, 60 // (n + 3) + 2))]
                each += mine
                rows.append([n + 1, f"Street {n}", "A St", "B St", "500", f"{len(mine) / 2:g}", "", "", f"{len(mine) / 8:g}", "", "1.00", "0.25", "", "43.7", "-79.4", f"s{n:02d}"])
            each += [["elsewhere", f"{y}-06-01T09:00:{j:02d}", "1.000000"] for y in range(2010, 2022) for j in range(50)]
            rows.append(["", "Far St", "A St", "B St", "90", "600", "", "", "0", "", "", "1.00", "", "43.7", "-79.4", "elsewhere"])
            write("stretches.csv", stretches.OUT, rows)
            write("stretch_events.csv", stretches.OUT_EVENTS, each)
            code, out, err = run(pilot, "--sims", "200", "--top", "3", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("30 ranked stretches, 15 km, 2010-2021", out)
            self.assertRegex(out, r"\n +2010-2015 +2016-2021 +25 +\d+\.\d\d +\d+\.\d\d +\d+\.\d\d\n")
            self.assertIn("all of the first 10: 5.0 km of road", out)
            self.assertIn("preventing 27% of them", out)
            self.assertRegex(out, r"in the past it held \d+% of the time on the first 25, \d+% on all\n")
            self.assertRegex(out, r"\n +10( +\d+%){6}\n")
            self.assertEqual(run(pilot, "--sims", "200", "--top", "3", d)[1], out)        # the same trials every time
            with open(os.path.join(d, "pilot.csv"), newline="") as fh:
                got = list(csv.DictReader(fh))
            self.assertEqual(list(got[0]), pilot.OUT)
            self.assertEqual(len(got), 30)                                                # only the ranked ones
            self.assertEqual([r["forecast_rank"] for r in got], [str(i) for i in range(1, 31)])
            for r in got:
                low, mid, high = float(r["low"]), float(r["forecast_per_year"]), float(r["high"])
                self.assertTrue(0 <= low <= mid <= high)
                self.assertAlmostEqual(float(r["saved_high"]), 0.54 * mid, delta=0.011)
                self.assertAlmostEqual(float(r["saved_low"]), 0.54 * mid / 4, delta=0.011)     # a quarter named inside
            mine = [s for i, e, s in each if i == got[0]["ids"] and e >= "2019"]
            self.assertAlmostEqual(float(got[0]["last3_per_year"]), len(mine) / 6, places=2)
            for bad in (["--effect", "0"], ["--effect", "nan"], ["--sims", "5"], ["--top", "0"], ["--top"], ["--what"], [d, d]):
                self.assertEqual(run(pilot, *bad, *([] if d in bad else [d]))[0], 1, bad)
            self.assertEqual(run(pilot, os.path.join(d, "missing"))[0], 1)
            write("stretch_events.csv", stretches.OUT_EVENTS, each[1:])
            code, _, err = run(pilot, d)
            self.assertEqual(code, 1)
            self.assertIn("disagree on stretch s00", err)
            write("stretch_events.csv", stretches.OUT_EVENTS, each + [["s00", "2012-05-01T08:00:00"]])     # a row cut short
            self.assertEqual(run(pilot, d)[0], 1)
            write("stretch_events.csv", stretches.OUT_EVENTS, each[:-1])                  # one that isn't ranked counts too
            code, _, err = run(pilot, d)
            self.assertEqual(code, 1)
            self.assertIn("disagree on stretch elsewhere", err)
            write("stretch_events.csv", stretches.OUT_EVENTS, [e for e in each if e[1][:4] != "2014"])
            code, _, err = run(pilot, d)
            self.assertEqual(code, 1)
            self.assertIn("no events at all in 2014", err)
            for cut in ("2013", "2016"):
                write("stretches.csv", stretches.OUT, [r[:5] + [sum(float(s) for i, e, s in each if i == r[15] and e < cut)] + r[6:] for r in rows])
                write("stretch_events.csv", stretches.OUT_EVENTS, [e for e in each if e[1] < cut])
                code, out, err = run(pilot, d)
                if cut == "2013":
                    self.assertEqual(code, 1)
                    self.assertIn("too little to go on", err)
                else:                                           # enough to forecast, too little to say how far it may miss
                    self.assertEqual((code, err), (0, ""))
                    self.assertIn("unknown", out)
                    with open(os.path.join(d, "pilot.csv"), newline="") as fh:
                        self.assertEqual({(r["low"], r["high"]) for r in csv.DictReader(fh)}, {("", "")})


def at_m(x, y):
    """[lon, lat] of a point x metres east and y metres north of a corner in the middle of the city."""
    return [-79.4 + x / (ravines.M_DEG * ravines.KX), 43.7 + y / ravines.M_DEG]


def street_rows(streets, kind="Major Arterial"):
    """Centreline rows for {name: [(node, x, y), ...]}: one segment between each two nodes, named A1, A2, ..."""
    out = []
    for name, nodes in streets.items():
        for n, ((a, xa, ya), (b, xb, yb)) in enumerate(zip(nodes, nodes[1:]), 1):
            out.append({"CENTRELINE_ID": f"{name.split()[0]}{n}", "LINEAR_NAME_FULL_LEGAL": name, "LINEAR_NAME_FULL": name,
                        "FROM_INTERSECTION_ID": a, "TO_INTERSECTION_ID": b, "FEATURE_CODE_DESC": kind,
                        "geometry": json.dumps({"type": "MultiLineString", "coordinates": [[at_m(xa, ya), at_m(xb, yb)]]})})
    return out


def write_rows(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def by_law(street, between, limit, *actions):
    return {"tableData": [{"key": "Highway", "value": street}, {"key": "Between", "value": between},
                          {"key": "Speed Limit (km/h)", "value": str(limit)}],
            "regulationActions": [{"regulationEffective": day, "regulationAction": what} for day, what in actions], "geoData": []}


class Limits(unittest.TestCase):
    # Main Street runs west to east through First, Second, Third and Fourth, 500 m apart
    MAIN = {"Main Street": [(f"n{i}", i * 500, 0) for i in range(5)]}
    CROSS = {f"{name} Avenue": [(f"n{i}", i * 500, 0), (f"{name}N", i * 500, 400)] for i, name in enumerate(["Zero", "First", "Second", "Third", "Fourth"])}

    def network(self, extra=()):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "centreline.csv")
            write_rows(p, street_rows(self.MAIN) + street_rows(self.CROSS, "Local") + list(extra))
            return limits.read_network(p)

    def cover(self, between, extra=(), coords=(), street="Main Street"):
        segs, lines, where = self.network(extra)
        k = limits.key(street)
        s = limits.Street(sorted(i for i in segs if segs[i]["key"] == k), segs, where)
        got = limits.cover({"between": between, "coords": coords}, s, lines, where)
        return got and (sorted(got[0]), sorted(got[1]))

    def test_key(self):
        same = [("St. Clair Avenue East", "St Clair Ave E"), ("Don Mills Road", "DON MILLS RD"), ("King's Highway 27", "Highway 27"),
                ("O'Connor Drive", "O’Connor Dr"), ("Lake Shore Boulevard West (eastbound)", "Lake Shore Blvd W"),
                ("The Queensway", "The Queensway")]
        for a, b in same:
            self.assertEqual(limits.key(a), limits.key(b), a)
        for a, b in (("The East Mall", "The West Mall"), ("East Avenue", "West Avenue"), ("Main Street", "Main Road")):
            self.assertNotEqual(limits.key(a), limits.key(b), a)

    def test_spans(self):
        d = datetime.date
        added, gone = (d(2016, 7, 15), "Added"), (d(2019, 7, 18), "Repealed")
        self.assertEqual(limits.spans([]), [(d.min, d.max)])
        self.assertEqual(limits.spans([gone]), [(d.min, d(2019, 7, 17))])
        self.assertEqual(limits.spans([gone, added]), [(d(2016, 7, 15), d(2019, 7, 17))])
        self.assertEqual(limits.spans([gone, (d(2021, 1, 1), "Added")]), [(d.min, d(2019, 7, 17)), (d(2021, 1, 1), d.max)])
        # repealed again without being added in between: the later by-law counts
        self.assertEqual(limits.spans([gone, (d(2020, 6, 19), "Repealed")]), [(d.min, d(2020, 6, 18))])
        # replaced on one day: no gap
        self.assertEqual(limits.spans([added, (d(2016, 7, 15), "Repealed")])[-1][1], d.max)

    def test_ends_of(self):
        self.assertEqual(limits.ends_of("First Avenue and Second Avenue"), [("First Avenue", "Second Avenue")])
        self.assertEqual(limits.ends_of("between  A Road and B Road"), [("A Road", "B Road")])
        self.assertEqual(limits.ends_of("Yonge Street to Mount Road"), [("Yonge Street", "Mount Road")])
        self.assertEqual(len(limits.ends_of("Dean and Son Road and C Road")), 2)

    def test_cover_corner_to_corner(self):
        self.assertEqual(self.cover("First Avenue and Third Avenue"), (["Main2", "Main3"], []))
        self.assertEqual(self.cover("Third Avenue and First Avenue"), (["Main2", "Main3"], []))
        self.assertEqual(self.cover("the west end of Main Street and First Avenue"), (["Main1"], []))
        self.assertIsNone(self.cover("First Avenue and Nowhere Avenue"))
        self.assertIsNone(self.cover("First Avenue"))

    def test_cover_from_a_point_along_the_street(self):
        # close to a corner it is that corner; half way along a segment that one is unclear
        self.assertEqual(self.cover("A point 30 metres east of First Avenue and Third Avenue"), (["Main2", "Main3"], []))
        self.assertEqual(self.cover("A point 250 metres east of First Avenue and Fourth Avenue"), (["Main3", "Main4"], ["Main2"]))
        self.assertEqual(self.cover("First Avenue and a point 500 metres east"), (["Main2"], []))
        self.assertIsNone(self.cover("First Avenue and a point 90000 metres east"))
        self.assertIsNone(self.cover("Third Avenue and a point 900 metres east"))       # 400 m past the end, not 400 m back from it
        self.assertEqual(self.cover("Third Avenue and a point 540 metres east"), (["Main4"], []))      # just past it: the end

    def test_cover_the_other_carriageway(self):
        # a second Main Street 20 m to the north, with corners of its own, not joined to the first
        other = street_rows({"Main Street": [("m1", 520, 20), ("m2", 980, 20), ("m3", 1480, 20)]})
        for n, r in enumerate(other):
            r["CENTRELINE_ID"] = f"Other{n + 1}"
        self.assertEqual(self.cover("First Avenue and Second Avenue", other), (["Main2", "Other1"], []))

    def test_cover_a_street_met_twice(self):
        # Bend Road meets Main Street at First and at Third: 500 m on either side of Second, so neither side is certain
        bend = street_rows({"Bend Road": [("n1", 500, 0), ("b", 1000, 900), ("n3", 1500, 0)]}, "Local")
        self.assertEqual(self.cover("Bend Road and Second Avenue", bend), ([], ["Main2", "Main3"]))
        # what both readings share is
        self.assertEqual(self.cover("Bend Road and Fourth Avenue", bend), (["Main4"], ["Main2", "Main3"]))
        # and the by-law's own coordinates for that corner settle it, but not those of the other one
        third, second = ravines.xy(*at_m(1500, 0)[::-1]), ravines.xy(*at_m(1000, 0)[::-1])
        main = limits.key("Main Street")
        self.assertEqual(self.cover("Bend Road and Second Avenue", bend, [((main, limits.key("Bend Road")), third)]), (["Main3"], []))
        self.assertEqual(self.cover("Bend Road and Second Avenue", bend, [((main, limits.key("Second Avenue")), second)]), ([], ["Main2", "Main3"]))

    def test_cover_from_one_carriageway_to_the_other(self):
        # Wide Road splits at w0 into two carriageways 20 m apart, which don't meet again: from corner to corner
        # across them the way leads back to w0, but that doesn't make the part before First uncertain
        wide = street_rows({"Wide Road": [("w0", 0, 7000), ("e1", 500, 7000), ("e2", 1000, 7000)],
                            "Alpha Avenue": [("e1", 500, 7000), ("f1", 500, 7020)], "Beta Avenue": [("e2", 1000, 7000), ("f2", 1000, 7020)]})
        wide += [dict(r, CENTRELINE_ID=f"Up{n}") for n, r in enumerate(street_rows({"Wide Road": [("w0", 0, 7000), ("f1", 500, 7020), ("f2", 1000, 7020)]}), 1)]
        self.assertEqual(self.cover("Alpha Avenue and Beta Avenue", wide, street="Wide Road"), (["Up2", "Wide2"], []))

    def test_no_leap_within_one_part(self):
        # a horseshoe whose ends are 100 m apart is walked round, not jumped; a break in a street is jumped
        shoe = street_rows({"Shoe Road": [("s0", 0, 3000), ("s1", 0, 4000), ("s2", 100, 4000), ("s3", 100, 3000)],
                            "Broken Road": [("k0", 0, 6000), ("k1", 500, 6000)]})
        shoe += [dict(r, CENTRELINE_ID="Broken9") for r in street_rows({"Broken Road": [("k2", 700, 6000), ("k3", 1200, 6000)]})]
        segs, lines, where = self.network(shoe)
        horse = limits.Street(sorted(i for i in segs if i.startswith("Shoe")), segs, where)
        self.assertEqual(horse.way("s0", "s3")[1], ["Shoe1", "Shoe2", "Shoe3"])
        broken = limits.Street(sorted(i for i in segs if i.startswith("Broken")), segs, where)
        self.assertEqual(broken.way("k0", "k3")[1], ["Broken1", "Broken9"])

    def test_cover_a_corner_only_roughly_known(self):
        far = street_rows({"Fifth Avenue": [("f1", 1000, 300), ("f2", 1000, 800)]}, "Local")
        sure, maybe = self.cover("Fifth Avenue and Fourth Avenue", far)
        self.assertEqual(sure, ["Main4"])
        self.assertEqual(maybe, ["Main2", "Main3"])

    def test_timeline_and_status(self):
        d = datetime.date

        def became(*laid):
            return limits.status(limits.timeline([({"limit": v, "spans": [(a, b)]}, sure) for v, a, b, sure in laid]))
        always, end, start = d.min, d.max, d(2019, 7, 18)
        eve = d(2019, 7, 17)
        self.assertEqual(became(), "unchanged")                                       # 50 throughout, by the general rule
        self.assertEqual(became((60, always, end, True)), "unchanged")
        self.assertEqual(became((60, always, eve, True)), "changed")
        self.assertEqual(became((60, always, d(2021, 10, 3), True)), "changed")
        self.assertEqual(became((60, always, eve, True), (40, start, end, True)), "other")
        self.assertEqual(became((60, always, d(2016, 7, 14), True)), "first")
        self.assertEqual(became((60, always, d(2016, 2, 1), True)), "other")          # before July: not the wave tested
        self.assertEqual(became((60, always, d(2017, 10, 3), True)), "other")
        self.assertEqual(became((60, always, eve, True), (40, start, d(2020, 1, 1), False)), "unclear")
        self.assertEqual(became((40, d(2016, 7, 15), end, True)), "other")
        self.assertEqual(became((60, always, eve, False)), "unclear")
        self.assertEqual(became((60, always, end, True), (40, always, end, True)), "unclear")
        self.assertEqual(became((60, always, end, True), (60, always, end, False)), "unchanged")

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            write_rows(os.path.join(d, "raw", "centreline.csv"), street_rows(self.MAIN) + street_rows(self.CROSS, "Local"))
            with open(os.path.join(d, "raw", "speed_limits.json"), "w") as f:
                json.dump([by_law("Main Street", "Zero Avenue and Second Avenue", 60, ("2019-07-18", "Repealed")),
                           by_law("Main Street", "Second Avenue and Third Avenue", 60),
                           by_law("Main Street (north branch)", "Third Avenue and Fourth Avenue", 20),
                           by_law("First Avenue", "Main Street and the north end of First Avenue", 40)], f)
            code, out, err = run(limits, "--list", d)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("2 speed limit records on streets with an arterial part; in 0 an end could not be found", out)
            with open(os.path.join(d, "limits.csv"), newline="") as fh:
                got = {r["id"]: r for r in csv.DictReader(fh)}
            self.assertEqual({i: (r["status"], r["before"], r["after"]) for i, r in got.items()},
                             {"Main1": ("changed", "60", "50"), "Main2": ("changed", "60", "50"),
                              "Main3": ("unchanged", "60", "60"), "Main4": ("unchanged", "50", "50")})
            self.assertEqual(got["Main1"]["history"], "2013-01-01:60 2019-07-18:50")
            self.assertAlmostEqual(float(got["Main1"]["length_m"]), 500, delta=1)
            with open(os.path.join(d, "raw", "speed_limits.json"), "w") as f:
                json.dump([by_law("Main Street", "Zero Avenue and Second Avenue", 60, ("2019-07-18", "Amended"))], f)
            code, _, err = run(limits, d)
            self.assertEqual(code, 1)
            self.assertIn("unknown action", err)
            self.assertEqual(run(limits, "--what")[0], 1)
            self.assertEqual(run(limits, os.path.join(d, "missing"))[0], 1)


class Slower(unittest.TestCase):
    def unit(self, group, street, before, after, district=0, place="p", spans=None):
        (a0, _), (b0, _) = spans or slower.MAIN
        hour = datetime.timedelta(hours=1)
        return slower.Unit(place, group, district, (street,) if isinstance(street, str) else street, "major arterial", "60", True,
                           [(a0 + n * hour, 1.0) for n in range(before)] + [(b0 + n * hour, 1.0) for n in range(after)])

    def test_group_of(self):
        self.assertEqual(slower.group_of(["changed", "changed"]), "changed")
        self.assertEqual(slower.group_of(["unchanged"]), "unchanged")
        self.assertEqual(slower.group_of(["first"]), "first")
        for mix in (["changed", "unchanged"], ["other"], ["unclear", "unclear"], ["changed", "first"]):
            self.assertEqual(slower.group_of(mix), "mixed")

    def test_one_street(self):
        got = slower.one_street([self.unit("changed", ("A", "B"), 1, 1, place="1"), self.unit("changed", "B", 1, 1, place="2"),
                                 self.unit("changed", ("C", "D"), 1, 1, place="3")])
        self.assertEqual([u.street for u in got], ["B", "B", "D"])
        # a corner shared out among its segments is still one corner
        got = slower.one_street([self.unit("changed", ("A", "B"), 1, 1, place="1")] + [self.unit("changed", ("A",), 1, 1, place="2")] * 4
                                + [self.unit("changed", ("B",), 1, 1, place=p) for p in "34"])
        self.assertEqual(got[0].street, "B")

    def test_corners(self):
        square = slower.Districts([[[tuple(at_m(x, y)) for x, y in ((-9000, -9000), (-9000, 9000), (9000, 9000), (9000, -9000))]]])

        def seg(key, status, road="major arterial", early=False, y=0.0):
            x0, y0 = ravines.xy(*at_m(0, y)[::-1])
            return {"key": key, "status": status, "before": "60", "class": road, "early": early, "xys": [[(x0, y0), (x0 + 1000, y0)]]}
        segs = {"1": seg("A", "changed", early=True), "2": seg("A", "changed"), "3": seg("B", "unchanged", "minor arterial", y=2000)}
        arms = {"both": ["1", "2"], "mix": ["2", "3"], "silent": ["3"]}

        def crossing(ident, x, y, road="major arterial", city="minor"):
            lon, lat = at_m(x, y)
            return {"id": ident, "lat": lat, "lon": lon, "road_class": road, "city_class": city}
        listed = [crossing("both", 0, 0), crossing("mix", 100, 0), crossing("silent", 0, 2000), crossing("small", 500, 1700, "local"),
                  crossing("trail", 500, 300, "local", "pseudo"), crossing("far", 500, 1000, "local")]
        day = slower.DAY(2015, 1, 1)
        whole, shared, small = slower.corners(listed, segs, arms, {"mix": [(day, 1.0)], "small": [(day, 0.5)]}, square)
        self.assertEqual([(u.place, u.group, u.road_class, u.early) for u in whole],
                         [("both", "changed", "major arterial", False), ("mix", "mixed", "", False), ("silent", "unchanged", "minor arterial", False)])
        self.assertEqual([(u.group, u.street, u.times) for u in shared if u.place == "mix"],
                         [("changed", ("A", "B"), [(day, 0.5)]), ("unchanged", ("A", "B"), [(day, 0.5)])])
        self.assertEqual([(u.place, u.group, u.times) for u in small], [("small", "unchanged", [(day, 0.5)])])

    def test_ratio_holds_the_district_equal(self):
        # in both districts changed roads moved like the unchanged ones; the districts themselves differ
        units = [self.unit("changed", "A", 100, 50, 0), self.unit("unchanged", "B", 10, 5, 0),
                 self.unit("changed", "C", 10, 20, 1), self.unit("unchanged", "D", 100, 200, 1)]
        t = slower.tally(units, "changed", slower.MAIN).values()
        self.assertAlmostEqual(slower.ratio(t), 1.0)
        self.assertAlmostEqual(slower.ratio(t, by_district=False), (70 / 110) / (205 / 110))
        units[0] = self.unit("changed", "A", 100, 25, 0)
        t = slower.tally(units, "changed", slower.MAIN).values()
        self.assertAlmostEqual(slower.ratio(t), 45 / 70)

    def test_ratio_without_anything_to_go_by(self):
        lone = [self.unit("changed", "A", 100, 50, 0), self.unit("unchanged", "B", 10, 5, 1)]
        self.assertTrue(math.isnan(slower.ratio(slower.tally(lone, "changed", slower.MAIN).values())))
        both = lone + [self.unit("changed", "C", 10, 20, 1)]    # only the district with something to compare counts
        self.assertAlmostEqual(slower.ratio(slower.tally(both, "changed", slower.MAIN).values()), 20 / 5)

    def test_tally_takes_only_its_groups_and_years(self):
        u = self.unit("changed", "A", 2, 3)
        u.times.extend([(slower.MAIN[0][1], 1.0), (slower.MAIN[1][0] - datetime.timedelta(seconds=1), 1.0), (slower.MAIN[1][1], 1.0)])
        got = slower.tally([u, self.unit("first", "B", 5, 5), self.unit("mixed", "C", 5, 5)], "changed", slower.MAIN)
        self.assertEqual(got, {"A": {(0, True): [2.0, 3.0]}})

    def test_compare_finds_a_fall_and_only_a_fall(self):
        rng = random.Random(1)

        def city(fall):
            out = []
            for n in range(120):
                level = rng.uniform(5, 40)
                treated = n % 3 == 0
                out.append(self.unit("changed" if treated else "unchanged", f"S{n}", round(level),
                                     round(level * 0.6 * rng.uniform(0.7, 1.3) * (fall if treated else 1))))
            return out
        value, low, high, se = slower.compare(city(0.6), "changed", slower.MAIN, 300, rng)
        self.assertTrue(low < value < high < 0.85 and 0.45 < value, (low, value, high))
        self.assertTrue(0 < se < 0.2)
        value, low, high, _ = slower.compare(city(1.0), "changed", slower.MAIN, 300, rng)
        self.assertTrue(low < 1 < high, (low, value, high))
        self.assertTrue(all(math.isnan(v) for v in slower.compare([], "changed", slower.MAIN, 100, rng)))

    def test_nearest_and_districts(self):
        near = slower.Nearest({"a": [[(0.0, 0.0), (2000.0, 0.0)]], "b": [[(0.0, 700.0), (2000.0, 700.0)]]})
        self.assertEqual((near.to(1000, 100), near.to(1000, 600), near.to(1000, -499), near.to(1000, -501)), ("a", "b", "a", None))
        two = slower.Districts([[[tuple(at_m(x, y)) for x, y in ((a, 0), (a, 1000), (a + 1000, 1000), (a + 1000, 0))]] for a in (0, 1000)])
        spot = [ravines.xy(*at_m(x, y)[::-1]) for x, y in ((500, 500), (1500, 500), (2100, 500), (-50, 500))]
        self.assertEqual([two.at(*p) for p in spot], [0, 1, 1, 0])

    def test_speeds(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.csv")
            head = ["centreline_id", "count_date_start", "avg_speed", "avg_daily_vol"]
            rows = [["1", "2018-05-01", "60", "1000"], ["1", "2019-10-31", "58", ""], ["1", "2020-06-01", "20", "9"], ["1", "2024-05-01", "50", "2000"],
                    ["2", "2015-05-01", "50", "500"], ["2", "2023-05-01", "48", "500"], ["3", "2015-05-01", "50", "500"], ["2", "", "9", "9"],
                    ["2", "2023-05-02", "900", "0"], ["9", "2015-05-01", "50", "500"]]
            write_rows(p, [dict(zip(head, r)) for r in rows])
            counts = slower.read_counts(p)
        segs = {i: {"key": k, "status": s} for i, k, s in (("1", "A", "changed"), ("2", "B", "unchanged"), ("3", "B", "unchanged"), ("4", "C", "other"))}
        pairs = slower.paired(segs, counts, 0, "changed")
        self.assertEqual(dict(pairs), {("A", True): [(59.0, 50.0)], ("B", False): [(50.0, 48.0)]})
        self.assertEqual(slower.gap(pairs.items()), (-9.0, -2.0, -7.0))
        cars = slower.gap(slower.paired(segs, counts, 1, "changed").items())
        self.assertAlmostEqual(math.exp(cars[2]), 2.0)
        self.assertTrue(math.isnan(slower.gap([])[2]))

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            os.mkdir(os.path.join(d, "raw"))
            # 12 streets one km apart, each of three segments; every other one went from 60 to 50
            names = [f"Street{n:02d} Road" for n in range(12)]
            grid = {name: [(f"{n}-{i}", i * 600, n * 1000) for i in range(4)] for n, name in enumerate(names)}
            write_rows(os.path.join(d, "raw", "centreline.csv"), street_rows(grid))
            write_rows(os.path.join(d, "limits.csv"), [
                {"id": f"Street{n:02d}{i}", "street": names[n], "road_class": "major arterial", "length_m": 600,
                 "status": "unchanged" if n % 2 else "changed", "before": 60, "after": 60 if n % 2 else 50,
                 "history": "2013-01-01:60" + ("" if n % 2 else " 2019-07-18:50" if n else " 2021-07-18:50")}
                for n in range(12) for i in (1, 2, 3)])
            cross, place, report = [], [], []
            for n in range(12):
                for i in range(4):
                    lon, lat = at_m(i * 600, n * 1000)
                    cross.append({"id": f"{n}-{i}", "lat": lat, "lon": lon, "road_class": "major arterial", "names": 2, "city_class": "minor"})
                    place.append({"street_a": f"S{n}", "street_b": f"C{i}", "match": "one", "kind": "road", "ids": f"{n}-{i}"})
                    for year in range(2013, 2026):
                        for month in range(1, 13 if year < 2020 or n % 2 else 7):     # half the reports go, on the changed roads
                            report.append({"created": f"{year}-{month:02d}-{1 + n:02d} 08:00:00", "kind": "wildlife", "place": "intersection",
                                           "street_a": f"S{n}", "street_b": f"C{i}"})
            lon, lat = at_m(300, 200)                                # a small corner 200 m from the first street
            cross.append({"id": "small", "lat": lat, "lon": lon, "road_class": "local", "names": 2, "city_class": "minor"})
            place.append({"street_a": "X", "street_b": "Y", "match": "one", "kind": "road", "ids": "small"})
            report.append({"created": "2014-01-01 08:00:00", "kind": "wildlife", "place": "intersection", "street_a": "X", "street_b": "Y"})
            write_rows(os.path.join(d, "crossings.csv"), cross)
            write_rows(os.path.join(d, "places.csv"), place)
            write_rows(os.path.join(d, "dead_animals.csv"), report)
            write_rows(os.path.join(d, "raw", "counts_midblock_all.csv"), [
                {"centreline_id": f"Street{n:02d}2", "count_date_start": day, "avg_speed": speed - (0 if n % 2 or day < "2020" else 6), "avg_daily_vol": 20000}
                for n in range(12) for day, speed in (("2018-05-01", 60), ("2024-05-01", 58))])
            ring = [tuple(at_m(x, y)) for x, y in ((-5000, -5000), (-5000, 20000), (9000, 20000), (9000, -5000), (-5000, -5000))]
            with zipfile.ZipFile(os.path.join(d, "raw", "districts.zip"), "w") as z:
                z.writestr("D.shp", shp_bytes([[ring]]))
            code, out, err = run(slower, "--boot", "200", d)
            self.assertEqual((code, err), (0, ""))
            self.assertRegex(out, r"changed +24 corners +1968 events")       # 6 streets of 4 corners, 82 months
            self.assertRegex(out, r"small +1 corners +1 events")
            self.assertIn("6 changed stretches on 6 streets, 6 unchanged on 6", out)
            self.assertIn("difference -6.0 km/h, 95% interval -6.0 to -6.0", out)
            self.assertIn("the pretended change shows nothing, as it should", out)
            self.assertIn("hidden", out)
            self.assertNotIn("MAIN", out)
            code, shown, _ = run(slower, "--boot", "200", "--reveal", d)
            self.assertEqual(code, 0)
            self.assertRegex(shown, r"MAIN: changed over unchanged, district by district +0\.50   0\.50 to 0\.50")
            self.assertRegex(shown, r"changed in 2019 only, pandemic included \(2020 to 2025\) +0\.50")
            self.assertRegex(shown, r"\n  2024 +144 +288   0\.50\n")
            self.assertTrue(shown.startswith(out[:out.index("5. The answer")]))      # hiding the answer changes nothing else
            for bad in (["--boot", "5"], ["--boot"], ["--days", "nan"], ["--what"], ["--days", "x"]):
                self.assertEqual(run(slower, *bad, d)[0], 1, bad)
            with open(os.path.join(d, "limits.csv")) as fh:
                kept = fh.read().splitlines(True)
            with open(os.path.join(d, "limits.csv"), "w") as fh:
                fh.writelines(kept[:-1])                                             # a segment short: made from another street file
            code, _, err = run(slower, d)
            self.assertEqual(code, 1)
            self.assertIn("run tools/limits again", err)
            self.assertEqual(run(slower, os.path.join(d, "missing"))[0], 1)


class Sickness(unittest.TestCase):
    AREA_WARDS = ("Etobicoke Centre (02)", "Willowdale (18)", "Davenport (09)", "Scarborough North (23)")

    def setUp(self):
        self.old = sickness.CHECKS, sickness.CHECKS_AT_0, sickness.CHECK_BOOT, sickness.KNOWN
        sickness.CHECKS, sickness.CHECKS_AT_0, sickness.CHECK_BOOT = 6, 6, 60     # with fewer, one draw of the same year five times would open the interval

    def tearDown(self):
        sickness.CHECKS, sickness.CHECKS_AT_0, sickness.CHECK_BOOT, sickness.KNOWN = self.old

    @staticmethod
    def heat(rng, years, units="ABCD"):
        """Sick reports by unit, year and month, with waves that differ from unit to unit."""
        return {(u, y, m): round(200 * math.exp(rng.gauss(0, 0.5))) for u in units for y in years for m in range(1, 13)}

    def made(self, b, years=range(2013, 2021), noise=None, units="ABCD", scale=40):
        """A panel whose deaths follow sickness with a known b, on top of an area's own calendar and city-wide months."""
        rng = random.Random(5)
        sick = self.heat(rng, years, units)
        city = {(y, m): math.exp(rng.gauss(0, 0.6)) for y in years for m in range(1, 13)}
        own = {(u, m): scale * math.exp(rng.gauss(0, 0.5)) for u in units for m in range(1, 13)}
        dead = {(u, y, m): own[(u, m)] * city[(y, m)] * (s + 0.5) ** b / 200 ** b for (u, y, m), s in sick.items()}
        if noise:
            dead = {k: max(0, round(noise.gauss(v, math.sqrt(v)))) for k, v in dead.items()}
        return sickness.Panel(sick, {"address": dead, "arterial": dead}, set(city))

    def test_area_of_a_ward(self):
        self.assertEqual(sickness.area_of("Davenport (09)"), "Toronto and East York")
        self.assertEqual(sickness.area_of("York West (07)"), "Etobicoke York")
        self.assertEqual(sickness.area_of("St. Paul's (21)"), "Toronto and East York")
        self.assertIsNone(sickness.area_of("Unknown"))
        self.assertIsNone(sickness.area_of(""))
        self.assertIsNone(sickness.ward_of("Unknown", 2020))
        # on both maps, but not the same ward
        self.assertNotEqual(sickness.ward_of("Etobicoke North (01)", 2017), sickness.ward_of("Etobicoke North (01)", 2018))
        self.assertEqual(sickness.ward_of("Etobicoke North (01)", 2018), sickness.ward_of("Etobicoke North (01)", 2025))
        self.assertEqual(sum(len(w) for w in sickness.AREAS.values()), len(sickness.AREA_OF))  # no ward in two areas

    def test_slope_finds_a_known_answer(self):
        for b in (-0.4, 0.0, 0.3, 1.2):
            p = self.made(b)
            self.assertAlmostEqual(p.slope(p.deaths["address"]), b, places=5)
            self.assertAlmostEqual(p.slope(p.deaths["address"], [2013, 2015, 2015, 2019]), b, places=5)
            self.assertAlmostEqual(p.slope(p.deaths["address"], drift=True), b, places=5)
        # a level of its own for each area in each year (or each copy of a year) is taken out by drift
        p = self.made(0.3)
        rng = random.Random(9)
        moved = {(u, y): math.exp(rng.gauss(0, 1)) for u in "ABCD" for y in p.years}
        dead = {(u, y, m): v * moved[(u, y)] for (u, y, m), v in p.deaths["address"].items()}
        self.assertAlmostEqual(p.slope(dead, drift=True), 0.3, places=5)
        self.assertAlmostEqual(p.slope(dead, [2014, 2014, 2016, 2017], drift=True), 0.3, places=5)
        self.assertGreater(abs(p.slope(dead) - 0.3), 0.01)

    def test_a_year_drawn_twice_is_two_copies_of_it(self):
        p = self.made(0.3, noise=random.Random(2), years=range(2013, 2018))
        # the same years under other names, so that the copies are told apart
        name = {2013: 2013, 2014: 2014, 3013: 2013, 2016: 2016}
        sick = {(u, y, m): p.sick[(u, name[y], m)] for u in "ABCD" for y in name for m in range(1, 13)}
        dead = {(u, y, m): p.deaths["address"][(u, name[y], m)] for u in "ABCD" for y in name for m in range(1, 13)}
        copies = sickness.Panel(sick, {}, {(y, m) for y in name for m in range(1, 13)})
        for drift in (False, True):
            self.assertAlmostEqual(p.slope(p.deaths["address"], [2013, 2014, 2013, 2016], drift=drift), copies.slope(dead, drift=drift), places=5)

    def test_slope_with_counts(self):
        p = self.made(0.5, noise=random.Random(1), scale=80)
        self.assertAlmostEqual(p.slope(p.deaths["address"]), 0.5, delta=0.08)

    def test_what_the_whole_city_shares_says_nothing(self):
        # sickness doubles everywhere in some months and so do deaths: no area differs from another
        years, sick, dead = range(2013, 2017), {}, {}
        for y in years:
            for m in range(1, 13):
                wave = 2 if (y + m) % 3 == 0 else 1
                for k, u in enumerate("ABCD"):
                    sick[(u, y, m)] = 100 * wave - 0.5
                    dead[(u, y, m)] = 30 * wave * (k + 1)
        p = sickness.Panel(sick, {}, {(y, m) for y in years for m in range(1, 13)})
        self.assertTrue(math.isnan(p.slope(dead)))

    def test_slope_with_nothing_to_go_by(self):
        self.assertTrue(math.isnan(sickness.slope(sickness.index([]))))
        p = self.made(0.3)
        self.assertTrue(math.isnan(p.slope({})))
        one = {k: v for k, v in p.deaths["address"].items() if k[0] == "A"}      # deaths in one area only: nothing to compare
        self.assertTrue(math.isnan(p.slope(one)))

    def test_levels_match_the_totals(self):
        factors, ys = [([0, 0, 1, 1, 2, 2], 3), ([0, 1, 0, 1, 0, 1], 2)], [3.0, 5.0, 2.0, 0.0, 0.0, 0.0]
        got = sickness.fit_levels(factors, [1.0, 2.0, 1.0, 1.0, 1.0, 3.0], ys)
        self.assertAlmostEqual(got[0] + got[1], 8)
        self.assertAlmostEqual(got[1] + got[3] + got[5], 5)
        self.assertEqual(got[4:], [0, 0])

    def test_a_ward_exists_from_its_first_report_to_its_last(self):
        months = {(y, m) for y in (2017, 2018, 2019) for m in range(1, 13)}
        p = sickness.Panel({("old", 2017, 1): 3, ("new", 2018, 12): 2}, {"address": {("old", 2018, 11): 1, ("new", 2019, 12): 4}}, months)
        self.assertEqual(p.cells[2018], [("old", m) for m in range(1, 12)] + [("new", 12)])
        self.assertEqual(p.cells[2019], [("new", m) for m in range(1, 13)])
        self.assertAlmostEqual(p.x("old", 2017, 2), math.log(0.5))

    def test_partners(self):
        rng = random.Random(3)
        p = self.made(0.3)
        own = 0
        for _ in range(400):
            pair = sickness.partners(p, rng)
            self.assertEqual((sorted(pair), sorted(pair.values())), (p.years, p.years))
            own += sum(a == b for a, b in pair.items())
        self.assertAlmostEqual(own / 400, 1, delta=0.2)      # one year in each order gets itself, as chance has it
        months = {(y, m) for y in range(2016, 2021) for m in range(1, 13)}
        wards = sickness.Panel({("old", 2016, 1): 1, ("new", 2018, 6): 1}, {"address": {("old", 2018, 5): 1, ("new", 2020, 12): 1}}, months)
        for _ in range(20):
            pair = sickness.partners(wards, rng)
            self.assertEqual(sorted(pair), [2016, 2017, 2019, 2020])      # 2018 has both: alone, so left out
            self.assertEqual({pair[2016], pair[2017]}, {2016, 2017})      # an old map never gets a new one

    def test_the_checks_dont_give_the_answer_away(self):
        # the same events, following sickness more or less strongly on top: the checks must hardly notice
        p = self.made(0.6, noise=random.Random(6))
        events, address = p.deaths["arterial"], p.deaths["address"]
        plain = sickness.made_up(p, events, address), sickness.false_alarms(p, events)
        for more in (-1.0, 0.5):
            other = {k: n * math.exp(more * p.x(*k)) for k, n in events.items()}
            seen, alarms = sickness.made_up(p, other, address), sickness.false_alarms(p, other)
            self.assertAlmostEqual(alarms[0], plain[1][0], delta=0.2)            # of 6
            for r in sickness.KNOWN:
                self.assertAlmostEqual(seen[r][0], plain[0][r][0], delta=0.02)
                self.assertAlmostEqual(seen[r][1], plain[0][r][1], delta=0.2)
        self.assertAlmostEqual(p.slope(sickness.untied(p, events)), 0, places=5)

    def test_interval(self):
        self.assertAlmostEqual(sickness.stretch(13), 2.1788 / 1.95996 * math.sqrt(13 / 12), places=3)
        self.assertAlmostEqual(sickness.stretch(5), 2.7764 / 1.95996 * math.sqrt(5 / 4), places=2)
        self.assertAlmostEqual(sickness.stretch(14, 2), 2.1788 / 1.95996 * math.sqrt(14 / 12), places=3)
        self.assertTrue(math.isnan(sickness.interval(1.0, [1.0] * 100, 2, 2)[0]))      # two maps of one year each
        low, high = sickness.interval(10.0, [float(v) for v in range(1, 21)], 13)
        self.assertAlmostEqual(low, 10 - 9 * sickness.stretch(13))
        self.assertAlmostEqual(high, 10 + 10 * sickness.stretch(13))
        # what couldn't be worked out could have been anything, at either end
        self.assertEqual(sickness.interval(1.0, [1.0] * 90 + [math.nan] * 10, 13), (-math.inf, math.inf))
        low, high = sickness.interval(1.0, [0.5] * 500 + [1.5] * 490 + [math.nan] * 10, 13)
        self.assertTrue(-math.inf < low < 0.5 and 1.5 < high < math.inf)
        self.assertEqual(sickness.verdict(-math.inf, math.inf), "can't tell")
        self.assertTrue(math.isnan(sickness.interval(math.nan, [1.0] * 100, 13)[0]))
        self.assertTrue(math.isnan(sickness.interval(1.0, [], 13)[0]))

    def test_verdict(self):
        self.assertIn("at most half", sickness.verdict(-0.1, 0.49))
        self.assertIn("a large part", sickness.verdict(0.51, 1.2))
        self.assertEqual(sickness.verdict(0.2, 0.8), "can't tell")
        self.assertIn("too few", sickness.verdict(math.nan, math.nan))
        self.assertTrue(math.isnan(sickness.over(0.2, 0.0)))
        self.assertTrue(math.isnan(sickness.over(0.2, math.nan)))

    def test_made_up_events_give_back_the_r_put_in(self):
        p = self.made(0.6, noise=random.Random(6), scale=200)
        corners = self.made(0.0, noise=random.Random(7), scale=200).deaths["arterial"]      # the same city, but these don't follow
        seen = sickness.made_up(p, corners, p.deaths["address"])
        for true, (middle, below, above) in seen.items():
            self.assertAlmostEqual(middle, true, delta=0.1)
        self.assertEqual((seen[0.0][1], seen[1.0][2]), (1.0, 1.0))
        # with no slope at addresses to compare with, nothing can be said (and it doesn't hang)
        self.assertEqual(sickness.made_up(p, p.deaths["arterial"], {})[0.0][1:], (0.0, 0.0))

    def test_spread_keeps_the_order(self):
        half = 2      # work can use what is around it
        self.assertEqual(lib.spread(lambda x: x / half, range(200)), [x / 2 for x in range(200)])
        self.assertEqual(lib.spread(lambda x: x, []), [])
        with self.assertRaises(ZeroDivisionError):
            lib.spread(lambda x: 1 / x, [1, 0, 2])

    def test_without_noise(self):
        # few sick reports: b comes out too low, and the correction brings it back
        rng, years = random.Random(12), range(2013, 2021)
        true = {(u, y, m): 12 * math.exp(rng.gauss(0, 0.5)) for u in "ABCDEFGH" for y in years for m in range(1, 13)}
        sick = {k: sum(rng.random() < 0.01 for _ in range(round(100 * v))) for k, v in true.items()}
        p = sickness.Panel(sick, {}, {(y, m) for y in years for m in range(1, 13)})
        b, clean = sickness.without_noise(p, {k: 50 * v ** 0.6 for k, v in true.items()})
        self.assertLess(b, 0.5)
        self.assertAlmostEqual(clean, 0.6, delta=0.06)
        self.assertIs(p.sick, sick)
        self.assertTrue(math.isnan(sickness.without_noise(p, {k: v ** -0.6 for k, v in true.items()})[1]))
        self.assertTrue(math.isnan(sickness.without_noise(p, {})[1]))

    def test_the_same_group_has_r_one(self):
        p = self.made(0.6, noise=random.Random(6))
        r, low, high = sickness.Follow(p, 20).r("arterial")
        self.assertAlmostEqual(r, 1)
        self.assertAlmostEqual(low, 1)
        self.assertAlmostEqual(high, 1)

    @staticmethod
    def row(day, kind="wildlife", place="postal", ward="Davenport (09)", a="", b="", status="Closed", time="09:00:00"):
        return {"created": f"{day} {time}", "kind": kind, "place": place, "ward": ward, "street_a": a, "street_b": b, "status": status,
                "when": datetime.datetime.fromisoformat(f"{day} {time}")}

    PLACES = {("BIG RD", "MAIN ST"): {"match": "one", "ids": "1"}, ("MAIN ST", "SIDE RD"): {"match": "one", "ids": "2"},
              ("BIG RD", "SOME TRL"): {"match": "one", "ids": "3"}}
    LISTED = {"1": {"city_class": "major", "road_class": "major arterial"}, "2": {"city_class": "minor", "road_class": "local"},
              "3": {"city_class": "lesser", "road_class": "major arterial"}}

    def test_panel(self):
        row, corner = self.row, dict(place="intersection", a="BIG RD", b="MAIN ST")
        sick = [row("2020-01-05"), row("2020-01-06"), row("2020-01-07", place="intersection", a="BIG RD", b="MAIN ST"),
                row("2020-01-08", kind="domestic"), row("2020-02-08", ward="Unknown"), row("2020-02-09"), row("2020-03-09")]
        dead = [row("2020-01-10"), row("2020-01-11", kind="domestic"), row("2020-01-12", kind="expressway", place="none"),
                row("2020-01-13", **corner), row("2020-01-14", **corner), row("2020-01-20", **corner),       # two events
                row("2020-01-15", place="intersection", a="MAIN ST", b="SIDE RD"),
                row("2020-01-16", place="intersection", a="BIG RD", b="SOME TRL"),                           # not where streets meet
                row("2020-01-27", ward="Willowdale (18)", **corner),                                        # another area
                row("2020-01-18", kind="park"),
                row("2020-02-28", **corner), row("2020-02-29", ward="Willowdale (18)", **corner),            # one animal, two wards
                row("2020-02-10"), row("2020-02-11", **corner), row("2020-03-10")]                           # March: no corner, so left out
        p, lost = sickness.panel(dead, sick, self.PLACES, self.LISTED, 3, sickness.area_of)
        t = "Toronto and East York"
        self.assertEqual(p.sick, {(t, 2020, 1): 2, (t, 2020, 2): 1})
        self.assertEqual(p.deaths["address"], {(t, 2020, 1): 1, (t, 2020, 2): 1})
        self.assertEqual(p.deaths["pets"], {(t, 2020, 1): 1})
        self.assertEqual(p.deaths["expressway"], {(t, 2020, 1): 1})
        self.assertEqual(p.deaths["arterial"], {(t, 2020, 1): 2, (t, 2020, 2): 2, ("North York", 2020, 1): 1})
        self.assertEqual(p.deaths["major arterial"], p.deaths["arterial"])
        self.assertEqual(p.deaths["local"], {(t, 2020, 1): 1})
        self.assertEqual({m for _, m in p.cells[2020]}, {1, 2})
        self.assertAlmostEqual(lost, 1 / 17)      # one of 5 sick at addresses, 3 dead at addresses and 9 at corners

    def test_panel_smooth_takes_the_mean_of_two_months(self):
        row, corner = self.row, dict(place="intersection", a="BIG RD", b="MAIN ST")
        sick = [row(d) for d in ("2019-12-05", "2020-01-05", "2020-01-06", "2020-01-07", "2020-02-07")]
        dead = [row(f"{m}-10", **k) for m in ("2019-12", "2020-01", "2020-02") for k in ({}, corner)]
        p = sickness.panel(dead, sick, self.PLACES, self.LISTED, 3, sickness.area_of)[0].smoothed()
        t = "Toronto and East York"
        self.assertEqual(p.sick, {(t, 2020, 1): 2, (t, 2020, 2): 2})      # December has no month before it
        self.assertEqual((dict(p.cells), p.years), ({2020: [(t, 1), (t, 2)]}, [2020]))
        # a ward doesn't come to life outside its own time
        months = {(y, m) for y in (2017, 2018) for m in range(1, 13)}
        wards = sickness.Panel({("old", 2017, 1): 1, ("old", 2017, 12): 3, ("new", 2018, 1): 4, ("new", 2018, 12): 2}, {}, months).smoothed()
        self.assertEqual(wards.cells, {2017: [("old", m) for m in range(2, 13)], 2018: [("new", m) for m in range(2, 13)]})
        self.assertEqual((wards.sick[("old", 2017, 2)], wards.sick[("new", 2018, 12)]), (0.5, 1))

    def city(self, d, years=range(2018, 2023), ward=None, follow=1.0):
        """A small made-up city on disk. follow: how strongly deaths at addresses follow sickness."""
        rng = random.Random(8)
        dead, sick = [], []
        for y in years:
            for m in range(1, 13):
                for w in self.AREA_WARDS:
                    wave = math.exp(rng.gauss(0, 0.8))
                    day = lambda: f"{y}-{m:02d}-{rng.randint(1, 28):02d} {rng.randint(0, 23):02d}:00:00"
                    for _ in range(round(20 * wave)):
                        sick.append([day(), "wildlife", "Closed", "postal", "M4L", "", "", ward or w, "t"])
                    for _ in range(round(10 * wave ** follow)):
                        dead.append([day(), "wildlife", "Closed", "postal", "M4L", "", "", w, "t"])
                    for _ in range(4):
                        dead.append([day(), "wildlife", "Closed", "intersection", "", "BIG RD", "MAIN ST", w, "t"])
                    dead.append([day(), "domestic", "Closed", "postal", "M4L", "", "", w, "t"])
        for name, head, rows in (("dead_animals.csv", extract.OUT, dead), ("sick_animals.csv", extract.OUT, sick),
                                 ("places.csv", ["street_a", "street_b", "match", "ids"], [["BIG RD", "MAIN ST", "one", "1"]]),
                                 ("ravines.csv", ["id", "city_class", "road_class"], [["1", "major", "major arterial"]])):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([head, *rows])

    def test_the_answer_is_hidden_until_asked_for(self):
        with tempfile.TemporaryDirectory() as d:
            self.city(d)
            args = ("--boot", "100", "--days", "0", "--from", "2018", "--to", "2022", d)
            code, out, err = run(sickness, *args)
            self.assertEqual((code, err), (0, ""))
            self.assertIn("hidden", out)
            self.assertNotIn("MAIN", out)
            self.assertNotIn("verdict", out)
            code, shown, _ = run(sickness, "--reveal", *args)
            self.assertEqual(code, 0)
            self.assertTrue(shown.startswith(out[:out.index("  hidden")]))    # the same up to there
            self.assertIn("MAIN: intersections of arterial roads, by ward", shown)
            self.assertIn("Added after the answer was seen", shown)
            self.assertNotIn("Added after", out)
            self.assertIn("verdict", shown)
            self.assertIn("MAIN: intersections of arterial roads, by area", run(sickness, "--reveal", "--by", "area", *args)[1])

    def test_it_stops_where_the_plan_says(self):
        with tempfile.TemporaryDirectory() as d:
            self.city(d, follow=0.0)                                          # deaths at addresses don't follow sickness
            args = ("--reveal", "--boot", "100", "--from", "2018", "--to", "2022", d)
            code, out, _ = run(sickness, *args)
            self.assertEqual(code, 0)
            self.assertIn("the thermometer doesn't work", out)
            for later in ("2. False alarms", "4. The answer", "MAIN", "verdict"):
                self.assertNotIn(later, out)
            self.city(d)
            old, sickness.OFTEN = sickness.OFTEN, 1.01                        # never sure enough
            try:
                code, out, _ = run(sickness, *args)
            finally:
                sickness.OFTEN = old
            self.assertEqual(code, 0)
            self.assertIn("recognised less than", out)
            self.assertNotIn("MAIN", out)

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run(sickness, d)[0], 1)                          # nothing there
            self.city(d, ward="Atlantis (99)")
            code, _, err = run(sickness, "--from", "2018", "--to", "2022", d)
            self.assertEqual(code, 1)
            self.assertIn("ward", err)
            self.assertEqual(run(sickness, "--from", "2010", "--to", "2016", d)[0], 1)   # no reports in those years
            self.city(d)
            self.assertIn("4 years", run(sickness, "--from", "2018", "--to", "2021", d)[2])
        for bad in (["--boot", "3"], ["--boot"], ["--days", "nan"], ["--from", "2020", "--to", "2019"], ["--by", "street"], ["--by"], ["--what"], ["a", "b"]):
            self.assertEqual(run(sickness, *bad)[0], 1)


def dots_bytes(points):
    """A minimal shapefile of points; None gives an empty record."""
    body = b""
    for n, p in enumerate(points, 1):
        rec = struct.pack("<i", 0) if p is None else struct.pack("<i2d", 1, *p)
        body += struct.pack(">ii", n, len(rec) // 2) + rec
    return struct.pack(">i", 9994) + b"\0" * 96 + body


def dbf_bytes(fields, rows):
    """A minimal dbf table: fields as (name, width), rows of text."""
    width = 1 + sum(w for _, w in fields)
    head = struct.pack("<4BIHH", 3, 0, 0, 0, len(rows), 32 + 32 * len(fields) + 1, width) + b"\0" * 20
    for name, w in fields:
        head += name.encode().ljust(11, b"\0") + b"C" + b"\0" * 4 + bytes([w]) + b"\0" * 15
    return head + b"\r" + b"".join(b" " + b"".join(v.encode().ljust(w) for v, (_, w) in zip(r, fields)) for r in rows)


def xlsx(path, rows, skip=()):
    """A minimal spreadsheet: text as shared strings, numbers as numbers. Cells in skip aren't written at all."""
    words, body = [], ""
    for i, row in enumerate(rows, 1):
        body += f'<row r="{i}">'
        for k, v in enumerate(row):
            ref = "ABCDEFGH"[k] + str(i)
            if ref in skip:
                continue
            if isinstance(v, str):
                words.append(v)
                body += f'<c r="{ref}" t="s"><v>{len(words) - 1}</v></c>'
            else:
                body += f'<c r="{ref}"><v>{v}</v></c>'
        body += "</row>"
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{body}</sheetData></worksheet>")
        z.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t xml:space='preserve'>{w}</t></si>" for w in words) + "</sst>")


def census_rows(*hoods):
    """The census sheet for neighbourhoods given as (number, people, older, homes, detached, renters, income, language, born abroad)."""
    s = surroundings
    line = lambda label, k: [label] + [h[k] for h in hoods]
    return [["Neighbourhood Name"] + [f"Place {h[0]}" for h in hoods], line("Neighbourhood Number", 0),
            line(s.AGE, 1), ["  0 to 14 years"] + [1] * len(hoods), line("  65 years and over", 2),
            ["Total - Distribution (%) of the population by broad age groups - 25% sample data"] + [100] * len(hoods),
            ["  65 years and over"] + [99] * len(hoods),               # the same words in another table
            line(s.HOMES, 3), line("  Single-detached house", 4),
            line(s.INCOME, 3), line("  Median total income of household in 2020 ($)", 6),
            line(s.TENURE, 3), ["  Owner"] + [1] * len(hoods), line("  Renter", 5),
            line(s.SPOKEN, 1), ["    Official languages"] + [5] * len(hoods), line("    Non-official languages", 7),
            line(s.CAME, 1), line("  Immigrants", 8)]


class Surroundings(unittest.TestCase):
    LAT, LON = 43.70, -79.40

    def at(self, dx, dy):
        """(lon, lat) so many metres east and north of the test's centre."""
        return [self.LON + dx / (ravines.M_DEG * ravines.KX), self.LAT + dy / ravines.M_DEG]

    def box(self, x0, y0, x1, y1):
        return [self.at(x0, y0), self.at(x1, y0), self.at(x1, y1), self.at(x0, y1), self.at(x0, y0)]

    def area(self, *boxes):
        return json.dumps({"type": "MultiPolygon", "coordinates": [[self.box(*b)] for b in boxes]})

    def test_share_of_a_circle(self):
        g = surroundings.Grid(0, 0, 2000, 2000)
        self.assertEqual(g.share(1000, 1000, 250), 0)
        g.add([[(1000, 0), (2000, 0), (2000, 2000), (1000, 2000)]])        # everything east of x = 1000
        self.assertAlmostEqual(g.share(1000, 1000, 250), 0.5, delta=0.001)
        self.assertEqual(g.share(1400, 1000, 250), 1)
        self.assertEqual(g.share(600, 1000, 250), 0)
        g.add([[(1000, 0), (2000, 0), (2000, 2000), (1000, 2000)]])        # the same land again doesn't count twice
        self.assertAlmostEqual(g.share(1000, 1000, 250), 0.5, delta=0.001)
        self.assertAlmostEqual(g.share(2000, 1000, 250), 0.5, delta=0.02)  # beyond the edge there is nothing
        ring = surroundings.Grid(0, 0, 1000, 1000)
        ring.add([[(100, 100), (900, 100), (900, 900), (100, 900)], [(400, 400), (600, 400), (600, 600), (400, 600)]])
        self.assertEqual(ring.share(500, 500, 90), 0)                      # inside the hole
        self.assertAlmostEqual(ring.share(500, 500, 250), 1 - 200 * 200 / (math.pi * 250 ** 2), delta=0.01)
        ring.add([[(-5000, 480), (5000, 480), (5000, 520), (-5000, 520)]]) # sticks out on both sides
        self.assertAlmostEqual(ring.share(500, 500, 90), 0.28, delta=0.04)
        with self.assertRaises(ValueError):
            surroundings.Grid(0, 0, 10 ** 7, 100)

    def test_share_agrees_with_points(self):
        rng = random.Random(3)
        star = [(1000 + rng.uniform(150, 600) * math.cos(a / 12 * math.pi), 1000 + rng.uniform(150, 600) * math.sin(a / 12 * math.pi)) for a in range(24)]
        g = surroundings.Grid(0, 0, 2000, 2000)
        g.add([star])
        areas = ravines.Areas([[star]])
        for x, y in ((1000, 1000), (1203, 911), (777, 1300)):
            inside = n = 0
            for i in range(-50, 51):
                for j in range(-50, 51):
                    if math.hypot(i, j) <= 50:
                        n += 1
                        inside += areas.inside(x + 5 * i, y + 5 * j)
            self.assertAlmostEqual(g.share(x, y, 250), inside / n, delta=0.01)

    def test_only_what_can_be_seen(self):
        a, b = surroundings.Grid(0, 0, 1000, 995), surroundings.Grid(0, 0, 1000, 995)
        a.add([[(0, 0), (600, 0), (600, 1000), (0, 1000)]])
        b.add([[(300, 200), (1000, 200), (1000, 1000), (300, 1000)]])
        self.assertAlmostEqual(a.share(300, 500, 250), 1, delta=0.001)                # asked before, so the totals have to be made anew
        a.only(b)
        self.assertAlmostEqual(a.share(300, 500, 250), 0.5, delta=0.001)
        self.assertEqual((a.share(450, 500, 90), a.share(800, 500, 90), a.share(450, 90, 90)), (1, 0, 0))
        self.assertAlmostEqual(b.share(800, 600, 90), 1)                               # the other one stays as it was
        self.assertEqual([a.around(*p) for p in ((311, 211), (301, 211), (301, 201), (299, 201), (289, 211), (599, 500), (601, 500), (611, 500), (450, 994), (450, 1004), (450, 1015),
                                                 (-1, 500), (-500, 500), (500, -500), (500, 5000), (5000, 500))], [9, 6, 4, 2, 0, 6, 3, 0, 6, 3, 0, 0, 0, 0, 0, 0])
        self.assertEqual((b.around(995, 500), b.around(1005, 500)), (6, 3))                  # the grid is one square wider than the city
        for other in (surroundings.Grid(0, 0, 1000, 1005), surroundings.Grid(10, 0, 1010, 995)):
            with self.assertRaises(ValueError):
                a.only(other)
        self.assertEqual([surroundings.whole(*v) for v in ((3, 1), (3, 0.5), (0.2, 0.5), (0, 0.5), (0, 0), (0.0, 0.0))], [3, 6, 0.4, 0, None, None])

    def test_which_area(self):
        square = lambda x0, x1: [[[(x0, 0), (x1, 0), (x1, 1000), (x0, 1000)]]]
        r = surroundings.Regions([("a", square(0, 1000)), ("b", square(1000, 2000)), ("c", square(2000, 3000))])
        self.assertEqual(r.near(800, 500, 300), [(0.0, "a"), (200.0, "b")])
        self.assertEqual([n for _, n in r.near(1500, 500, 300)], ["b"])
        self.assertEqual((r.at(1999, 500), r.at(2001, 500), r.at(500, -100), r.at(500, -400)), ("b", "c", "a", None))
        with self.assertRaises(ValueError):
            surroundings.Regions([("nowhere", [])])

    def test_an_area_far_outside_the_city_is_refused(self):
        far, hole, near = self.box(0, 0, 10 ** 6, 100), self.box(10, 10, 20, 20), self.box(0, 0, 100, 100)
        self.assertEqual([len(r) for r in ravines.outline([near, hole])], [5, 5])
        for rings in ([far, hole], [near, far]):                           # not the hole as if it were land
            with self.assertRaises(ValueError):
                ravines.outline(rings)
        row = lambda *polygons: {"geometry": json.dumps({"type": "MultiPolygon", "coordinates": polygons})}
        self.assertEqual([len(p) for p in surroundings.shapes(row([near, hole], [near]))], [2, 1])
        with self.assertRaises(ValueError):
            surroundings.shapes(row([near], [far, hole]))

    def test_a_zip_that_lies_about_its_size(self):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("a", b"0" * 5000)
        was, surroundings.MAX_PART = surroundings.MAX_PART, 5000
        try:
            with zipfile.ZipFile(b) as z:
                self.assertEqual(len(surroundings.unpacked(z, "a")), 5000)
                surroundings.MAX_PART = 4999
                with self.assertRaises(ValueError):
                    surroundings.unpacked(z, "a")
            lie = bytearray(b.getvalue())
            at = lie.rfind(b"PK\x01\x02") + 24                             # the size in the zip's own list of files
            lie[at:at + 4] = struct.pack("<I", 10)
            with zipfile.ZipFile(io.BytesIO(bytes(lie))) as z:
                with self.assertRaises((ValueError, zipfile.BadZipFile)):
                    surroundings.unpacked(z, "a")
            b = io.BytesIO()
            with zipfile.ZipFile(b, "w", zipfile.ZIP_BZIP2) as z:
                z.writestr("a", b"0")
            with zipfile.ZipFile(b) as z:
                with self.assertRaises(ValueError):
                    surroundings.unpacked(z, "a")
        finally:
            surroundings.MAX_PART = was

    def test_spots(self):
        s = surroundings.Spots([(0, 0), (0, 250), (0, 251), (-249, 0), (300, 300), (0, 0)])
        self.assertEqual((s.count(0, 0), s.count(5000, 0)), (4, 0))

    def test_collection_by_day_or_night(self):
        fields = [("AREA_LONG_", 20), ("AREA_NAME", 30)]
        squares = [[self.box(0, 0, 100, 100)], [self.box(100, 0, 200, 100)]]

        def write(d, names, shapes=squares):
            p = os.path.join(d, "c.zip")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("a.shp", shp_bytes(shapes))
                z.writestr("a.dbf", dbf_bytes(fields, names))
            return p
        with tempfile.TemporaryDirectory() as d:
            got = surroundings.collection_areas(write(d, [("D1TU1", "Tuesday 1"), ("D2NIT", "No Collection")]))
            self.assertEqual([g[0] for g in got], ["1", "0"])
            for names in ([("D1TU1", "Tuesday 1")], [("D1TU1", "Tuesday 1"), ("D2NIT", "Friday 1")], [("D1TU1", "Tuesday 1"), ("D2TU2", "No Collection")]):
                with self.assertRaises(ValueError):
                    surroundings.collection_areas(write(d, names))
        whole = dbf_bytes(fields, [("A", "B")])
        self.assertEqual(surroundings.dbf(whole), [{"AREA_LONG_": "A", "AREA_NAME": "B"}])
        for bad in (b"", whole[:40], whole[:-1]):
            with self.assertRaises(ValueError):
                surroundings.dbf(bad)

    def test_single_trees(self):
        table = dbf_bytes([("A", 3), ("HIGH", 6), ("B", 2)], [("x", str(n), "7") for n in range(9000)] + [("y", "", "8"), ("z", "1.5", "")])
        got = surroundings.dbf_column(io.BytesIO(table), "HIGH")               # more rows than are read at once
        self.assertEqual((got[:3], got[8999:], len(got)), ([0, 1, 2], [8999, None, 1.5], 9002))
        self.assertEqual(surroundings.dbf_column(io.BytesIO(table), "B")[-2:], [8, None])
        for bad, name in ((table[:8] + b"\x1f\0" + table[10:], "HIGH"), (table, "NOPE"), (table[:-1], "HIGH"), (table[:-11], "HIGH"), (table[:40], "HIGH"), (b"", "HIGH")):
            with self.assertRaises(ValueError):
                surroundings.dbf_column(io.BytesIO(bad), name)
        near, far = self.at(10, 0), [10.0, 10.0]
        shp = dots_bytes([near, None, far, self.at(20, 0)])
        self.assertEqual([p and list(p) for p in surroundings.dots(shp)], [near, None, far, self.at(20, 0)])
        for bad in (b"", shp[:-1], shp[:-24], shp_bytes([[self.box(0, 0, 9, 9)]])):
            with self.assertRaises(ValueError):
                surroundings.dots(bad)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.zip")
            for heights, want in ((["20", "30", "40", ""], [20, None]), (["20"], None)):
                with zipfile.ZipFile(p, "w") as z:
                    z.writestr("t.shp", shp)
                    z.writestr("t.dbf", dbf_bytes([("DERIVED_HE", 9)], [(h,) for h in heights]))
                if want is None:
                    with self.assertRaises(ValueError):                        # one height for four trees
                        surroundings.trees_from_the_air(p)
                else:                                                          # the empty record and the one far away are gone, with their heights
                    self.assertEqual([h for _, _, h in surroundings.trees_from_the_air(p)], want)
        tree = lambda name, trunk, at=near: {"SPECIES_COMMON_NAME": name, "TREE_SIZE_DBH": trunk, "geometry": json.dumps(
            at and {"type": "MultiPoint", "coordinates": [at]})}
        thick, food = surroundings.city_trees([
            tree("Oak, red", "60"), tree("Maple, Norway", "59.9"), tree("Maple, silver", "250"), tree("Elm", "250.1"), tree("Elm", "100000"),
            tree("Blue Beech", "10"), tree("Mountain ash, oak leaf", "10"), tree("Horsechestnut", ""), tree("Butternut hybrid", ""),
            tree("Apple, Sargents", "None"), tree("Oak, bur", "90", None), tree("Oak, bur", "90", far)])
        self.assertEqual((len(thick), len(food)), (2, 3))

    def test_census(self):
        rows = census_rows((7, 1000, 200, 400, 100, 300, 80000, 250, 500), (12, 3000, 300, 0, 0, 10, 60000, 30, 1500))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "c.xlsx")
            xlsx(p, rows)
            got = surroundings.census(p)
            self.assertEqual(set(got), {"7", "12"})
            self.assertEqual(got["7"], {"people": 1000, "older": 200, "homes": 400, "detached": 100, "households": 400, "renters": 300,
                                        "income": 80000, "speakers": 1000, "language": 250, "residents": 1000, "born_abroad": 500})
            f = surroundings.neighbourhood_facts(got["7"], 2.0)
            self.assertEqual(f, {"density": 500, "older": 0.2, "detached": 0.25, "income": 80000, "renters": 0.75, "language": 0.25, "born_abroad": 0.5})
            f = surroundings.neighbourhood_facts(got["12"], 2.0)       # no homes counted: not known, and no division by zero
            self.assertEqual((f["detached"], f["renters"], f["older"]), (None, None, 0.1))
            xlsx(p, rows, skip=("B5",))                                 # a gap in a row must not shift the others
            got = surroundings.census(p)
            self.assertEqual((got["7"]["older"], got["12"]["older"]), (None, 300))
            for bad in (rows[:4] + rows[5:], rows[1:2] + rows, rows + [rows[2]], rows[:1] + rows[2:]):
                xlsx(p, bad)                                            # a line gone, the heading twice, a table twice, no heading
                with self.assertRaises(ValueError):
                    surroundings.census(p)
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("xl/sharedStrings.xml", "<!DOCTYPE a [<!ENTITY b 'c'>]><sst/>")
            with self.assertRaises(ValueError):
                surroundings.census(p)
        self.assertIsNone(surroundings.neighbourhood_facts(dict.fromkeys(surroundings.CENSUS, 5), 0.0)["density"])   # an area without any size
        self.assertEqual([surroundings.column(c) for c in ("A1", "Z9", "AA1", "FC30")], [1, 26, 27, 159])

    def test_area(self):
        square = lambda a, b: [(a, a), (b, a), (b, b), (a, b), (a, a)]
        self.assertAlmostEqual(surroundings.area([[square(0, 2000), square(500, 1500)[::-1]], [square(5000, 6000)]]), 4 - 1 + 1)

    def test_other_requests(self):
        row = lambda a, b, kind, office="Transportation Services,Road Operations", year=2015: \
            f"{year}-05-01 08:00:00.0000000,Closed,Intersection,{a},{b},Ward (01),{kind},{office}\r\n"
        count = collections.Counter()
        surroundings.other_requests(
            HEAD + row("Main St", "Side Rd", "Road - Pot hole") + row("Side  Rd", "MAIN ST", "Signs")
            + row("Main St", "Side Rd", "CADAVER WILDLIFE", "Municipal Licensing & Standards,Toronto Animal Services")
            + row("Main St", "Side Rd", "SERVICES PROT CUST", "Municipal Licensing & Standards,Toronto Animal Services")   # nothing in its name says so
            + row("Main St", "Side Rd", "Dead Animal On Expressway") + row("Main St", "Side Rd", "Dogs off Leash")
            + row("Main St", "Side Rd", "Staff Service Complaint", "311,Operations")
            + row("Main St", "Side Rd", "Staff Service, Complaint", "311,Operations")                                      # shifted by a comma
            + row("Main St", "Side Rd", "Raccoon Removal, Dead")
            + row("Main St", "Side Rd", "Road - Pot hole", year=2016) + row("Main St", "", "Road - Pot hole")
            + row("Far Rd", "Side Rd", "Prohibited Waste", "Solid Waste,Transfer, Disposal")                               # a comma too many
            + "2015-05-01 08:00:00.0000000,Closed,M4L,,,Ward (01),Noise,MLS,X\r\n2015-05-01,Closed\r\n", 2015, count)
        self.assertEqual(count, {("MAIN ST", "SIDE RD"): 2, ("FAR RD", "SIDE RD"): 1})
        with self.assertRaises(ValueError):
            surroundings.other_requests("a,b\r\n", 2015, count)

    def test_sharing_streets_and_limits(self):
        idx = {("A", "B"): [(43.7, -79.4, True, "1"), (43.7001, -79.4, True, "2")], ("A", "C"): [(43.7, -79.4, True, "1"), (43.8, -79.4, True, "3")],
               ("A", "D"): [(43.7, -79.4, True, "9")]}
        got, lost = surroundings.spread_requests({("A", "B"): 4, ("A", "C"): 5, ("A", "D"): 6, ("A", "E"): 7}, idx, {"1", "2", "3"})
        self.assertEqual((dict(got), lost), ({"1": 2, "2": 2}, 18))        # two places far apart, one not compared, one unknown
        got, _ = surroundings.spread_requests({("A", "B"): 4}, idx, {"2"})
        self.assertEqual(dict(got), {"2": 4})
        line = lambda i, a, b, kind="Local": {"CENTRELINE_ID": i, "FROM_INTERSECTION_ID": a, "TO_INTERSECTION_ID": b, "FEATURE_CODE_DESC": kind}
        streets = [line("1", "10", "11", "Major Arterial"), line("1", "10", "11", "Major Arterial"), line("2", "10", "12"), line("3", "10", "10"),
                   line("4", "10", "13", "Laneway"), line("5", "10", "13", "Trail"), line("6", "11", "", "Minor Arterial")]
        self.assertEqual(surroundings.street_ends(streets), {"10": 4, "11": 2, "12": 1})
        self.assertEqual(surroundings.limits_at([{"id": "1", "before": "60"}, {"id": "6", "before": "50"}, {"id": "2", "before": ""}], streets),
                         {"10": 60, "11": 60})

    def city(self, d):
        """Two intersections a kilometre apart, at (0, 0) and (1000, 0), and something of everything around them."""
        os.makedirs(os.path.join(d, "raw"), exist_ok=True)

        def write(name, header, rows):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([header, *rows])
        spot = lambda *p: json.dumps({"type": "MultiPoint", "coordinates": [self.at(*p)]})
        place = lambda i, x, cls, names, city: [i, f"{self.at(x, 0)[1]:.6f}", f"{self.at(x, 0)[0]:.6f}", cls, names, city]
        write("crossings.csv", places.CROSSINGS, [
            place("1", 0, "major arterial", 2, "major"), place("2", 1000, "local", 2, "minor"),
            place("3", 500, "major arterial", 2, "pseudo"), place("4", 500, "local", 1, "minor"), place("5", 500, "expressway", 2, "major")])
        write("traffic.csv", traffic.OUT, [["1", "major arterial", "NOT TO BE READ", "12.5", "30000", "144", "1600", "80", "8R", "major"],
                                           ["2", "local", "NOT TO BE READ", "500.0", "", "31", "", "", "", "minor"]])
        write("limits.csv", ["id", "before"], [["s1", "60"], ["s2", ""]])
        write("raw/centreline.csv", ["CENTRELINE_ID", "FROM_INTERSECTION_ID", "TO_INTERSECTION_ID", "FEATURE_CODE_DESC"], [
            ["s1", "1", "2", "Major Arterial"], ["s2", "9", "1", "Major Arterial"], ["s3", "1", "8", "Local"], ["s4", "1", "7", "Laneway"]])
        write("raw/intersections.csv", ["INTERSECTION_ID", "INTERSECTION_DESC", "CLASSIFICATION_DESC", "geometry"], [
            ["1", "Main St / Side Rd", "Major-Single Level", spot(0, 0)], ["2", "Main St / Far Rd", "Minor-Single Level", spot(1000, 0)]])
        with zipfile.ZipFile(os.path.join(d, "raw", "trees.zip"), "w") as z:
            z.writestr("t.shp", shp_bytes([[self.box(0, -400, 400, 400)]]))                # east of the first one
        write("raw/green_spaces.csv", ["AREA_CLASS", "geometry"], [
            ["Park", self.area((600, -400, 1400, 400))], ["Traffic Island", self.area((-300, -300, 300, 300))], ["Meadow", self.area((-300, -300, 300, 300))]])
        write("raw/zoning.csv", ["ZN_ZONE", "geometry"], [
            ["RD", self.area((-400, -400, 0, 400))], ["CR", self.area((0, -400, 400, 400))], ["O", self.area((600, -400, 1400, 400))], ["XX", self.area((0, 0, 9, 9))]])
        write("raw/water.csv", ["geometry"], [[self.area((-50, 100, 50, 200))]])
        write("raw/structures.csv", ["STR_USE", "CATEGORY", "LOC_DESC", "geometry"], [
            ["Culvert", "City Transportation Services", "Main Street over Little Creek", spot(0, 60)],
            ["Road Bridge", "City Transportation Services", "Main Street over CNR", spot(1000, 10)]])
        with zipfile.ZipFile(os.path.join(d, "raw", "tree_points.zip"), "w") as z:
            z.writestr("t.shp", dots_bytes([self.at(0, 10), self.at(0, 249), self.at(0, 251), self.at(1000, 0)]))
            z.writestr("t.dbf", dbf_bytes([("DERIVED_HE", 9)], [("19.9",), ("20",), ("30",), ("",)]))
        write("raw/street_trees.csv", ["_id", "SPECIES_COMMON_NAME", "TREE_SIZE_DBH", "geometry"], [
            ["1", "Oak, red", "80", spot(0, 5)], ["2", "Cherry", "5", spot(5, 0)], ["3", "Elm", "70", spot(1000, 5)], ["4", "Elm", "70", "null"]])
        write("raw/litter_bins.csv", ["STATUS", "geometry"], [
            ["Existing", spot(10, 0)], ["Existing", spot(0, 240)], ["Existing", spot(0, 260)], ["Temporarily Removed", spot(5, 0)]])
        with zipfile.ZipFile(os.path.join(d, "raw", "daytime_collection.zip"), "w") as z:
            z.writestr("a.shp", shp_bytes([[self.box(-900, -900, 500, 900)], [self.box(500, -900, 1900, 900)]]))
            z.writestr("a.dbf", dbf_bytes([("AREA_LONG_", 20), ("AREA_NAME", 30)], [("D1NIT", "No Collection"), ("D1TU1", "Tuesday 1")]))
        halves = [self.area((-1000, -1000, 200, 1000)), self.area((200, -1000, 2000, 1000))]
        write("raw/wards.csv", ["AREA_SHORT_CODE", "geometry"], [["03", halves[0]], ["11", halves[1]]])
        write("raw/neighbourhoods.csv", ["AREA_LONG_CODE", "geometry"], [["007", halves[0]], ["012", halves[1]]])
        xlsx(os.path.join(d, "raw", "census.xlsx"), census_rows((7, 2400, 240, 400, 100, 300, 80000, 600, 1200), (12, 3600, 300, 500, 0, 10, 60000, 0, 0)))
        for year in surroundings.YEARS:
            with zipfile.ZipFile(os.path.join(d, "raw", f"sr{year}.zip"), "w") as z:
                z.writestr("a.csv", HEAD + f"{year}-05-01 08:00:00.0000000,Closed,Intersection,Main St,Side Rd,Ward A,Road - Pot hole,T,R\r\n"
                           f"{year}-05-01 08:00:00.0000000,Closed,Intersection,Main St,Far Rd,Ward A,CADAVER WILDLIFE,MLS,Toronto Animal Services\r\n"
                           f"{year}-05-01 08:00:00.0000000,Closed,Intersection,Main St,Gone Rd,Ward A,Signs,T,R\r\n")

    def test_a_small_city(self):
        with tempfile.TemporaryDirectory() as d:
            self.city(d)                              # without data/dead_animals.csv: the reports aren't needed
            kept = surroundings.table(os.path.join(d, "traffic.csv"), ["id", "ravine_m"])
            self.assertEqual(kept[0], {"id": "1", "ravine_m": "12.5"})                     # and the count of events isn't kept
            code, out, err = run(surroundings, d)
            self.assertEqual(code, 0, err)
            with open(os.path.join(d, "surroundings.csv"), newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(list(rows[0]), surroundings.OUT)
            self.assertEqual([r["id"] for r in rows], ["1", "2"])
            one, two = rows
            same = lambda r, **want: self.assertEqual({k: r[k] for k in want}, want)
            same(one, ward="3", near_wards="11", neighbourhood="7", road_class="major arterial", streets="3", ravine_m="12.5",
                 day_volume="30000", speed85="", vehicles_h="200", walkers_h="10", limit="60", bins="2", daytime="0", requests="8",
                 detached="0.25", income="80000", renters="0.75", older="0.1", language="0.25", born_abroad="0.5", density="1000",
                 green="0", zone_flats="0", zone_work="0", single_trees="2", tall_trees="1", thick_trees="1", food_trees="2")
            same(two, ward="11", near_wards="", neighbourhood="12", streets="1", ravine_m="500", day_volume="", speed85="31", vehicles_h="",
                 walkers_h="", limit="60", bins="0", daytime="1", requests="0", trees="0", green="1", zone_houses="0", zone_shops="0",
                 water_m="500", passage_m="500", detached="0", density="1000", single_trees="1", tall_trees="0", thick_trees="1", food_trees="0")
            for k, want in (("trees", 0.5), ("zone_houses", 0.5), ("zone_shops", 0.5)):
                self.assertAlmostEqual(float(one[k]), want, delta=0.03)
            self.assertAlmostEqual(float(one["water_m"]), 100, delta=0.2)
            self.assertAlmostEqual(float(one["passage_m"]), 60, delta=0.2)
            self.assertIn("16 other 311 requests at intersections, 2013-2020; 8 of them at names or places that aren't compared", out)
            self.assertIn("left out: green space Meadow", err)
            self.assertIn("left out: zone XX", err)
            self.assertNotIn("Traffic Island", err)
            self.assertEqual([r["known"] for r in rows], ["1", "1"])

    def test_the_edge_of_the_city(self):
        """The same city, but everything north of the main street now belongs to someone else, except for a lake there."""
        with tempfile.TemporaryDirectory() as d:
            self.city(d)
            self.assertEqual(run(surroundings, d)[0], 0)
            with open(os.path.join(d, "surroundings.csv"), newline="") as fh:
                before = list(csv.DictReader(fh))
            with open(os.path.join(d, "raw", "wards.csv"), "w", newline="") as fh:
                csv.writer(fh).writerows([["AREA_SHORT_CODE", "geometry"], ["03", self.area((-1000, -1000, 200, 2))], ["11", self.area((200, -1000, 2000, 2))]])
            with open(os.path.join(d, "raw", "water.csv"), "w", newline="") as fh:
                csv.writer(fh).writerows([["geometry"], [self.area((-300, 100, 0, 300))]])
            code, _, err = run(surroundings, d)
            self.assertEqual(code, 0, err)
            with open(os.path.join(d, "surroundings.csv"), newline="") as fh:
                one, two = csv.DictReader(fh)
            land = 0.5 + 2 * 2 / (math.pi * 250)
            lake = 0.25 - (250 * 100 - 100 ** 3 / (6 * 250)) / (math.pi * 250 ** 2)           # a quarter of the circle without its lowest 100 m, nearly
            self.assertAlmostEqual(float(one["known"]), land + lake, delta=0.03)
            self.assertAlmostEqual(float(two["known"]), land, delta=0.03)
            half = land / 2 / (land + lake)                                                     # woods and shops east of it, houses west of it, and none on the lake
            for k, want in (("trees", half), ("zone_shops", half), ("zone_houses", half + lake / (land + lake))):
                self.assertAlmostEqual(float(one[k]), want, delta=0.03, msg=k)                  # the plan of the zones goes on over the lake here
            self.assertEqual((two["green"], two["trees"], two["zone_houses"]), ("1", "0", "0"))   # all park, as far as anyone can see
            self.assertAlmostEqual(float(two["single_trees"]), 1 / float(two["known"]), delta=0.001)
            self.assertEqual((one["single_trees"], one["tall_trees"]), ("0", "0"))
            self.assertAlmostEqual(float(one["bins"]), 1 / float(one["known"]), delta=0.001)   # a bin on the street, in a square that lies mostly outside; what is north of it doesn't count
            same = ("streets", "ravine_m", "passage_m", "day_volume", "requests", "density", "daytime", "ward")
            self.assertEqual([[r[k] for k in same] for r in (one, two)], [[r[k] for k in same] for r in before])

    def test_says_what_is_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.city(d)
            self.assertEqual(run(surroundings, "--nope", d)[0], 1)
            path = os.path.join(d, "traffic.csv")
            with open(path) as fh:
                lines = fh.readlines()
            with open(path, "w") as fh:
                fh.writelines(lines[:2])
            code, _, err = run(surroundings, d)
            self.assertEqual(code, 1)
            self.assertIn("traffic.csv lacks 1 of the 2 intersections", err)
            with open(path, "w") as fh:
                fh.write("id,ravine_m\n")
            self.assertIn("traffic.csv has no column day_volume", run(surroundings, d)[2])
            os.remove(os.path.join(d, "raw", "trees.zip"))
            self.assertEqual(run(surroundings, d)[0], 1)
            self.assertFalse(os.path.exists(os.path.join(d, "surroundings.csv")))


class Explain(unittest.TestCase):
    """The model needs numpy; without it these are skipped, and the other tools don't miss it."""
    HOLES = ("day_volume", "speed85", "vehicles_h", "walkers_h", "limit")

    @classmethod
    def setUpClass(cls):
        global explain, np
        try:
            import numpy as np
        except ImportError:
            raise unittest.SkipTest("numpy isn't installed")
        explain = load("explain")

    def rows(self, per_ward=24, seed=1):
        """A city of 25 wards in a line, the first and last place of each within 300 m of the ward next door."""
        rng, trees, out = random.Random(seed), random.Random(f"trees {seed}"), []
        for ward in range(1, 26):
            for n in range(per_ward):
                r = dict.fromkeys(surroundings.OUT, "")
                r.update({c: f"{rng.random():.4f}" for c in surroundings.OUT[5:] if c != "known" and not c.endswith("_trees")})
                r.update({c: str(trees.randrange(300)) for c in surroundings.OUT if c.endswith("_trees")})
                r.update(known="1", id=f"{ward}-{n}", ward=str(ward), neighbourhood=str(ward * 2 + n % 2), road_class=surroundings.ROADS[n % 4],
                         near_wards=str(ward - 1) if n == 0 and ward > 1 else str(ward + 1) if n == per_ward - 1 and ward < 25 else "",
                         streets=str(rng.choice((2, 3, 4, 5))), ravine_m=f"{rng.uniform(0, 500):.1f}", bins=str(rng.randrange(20)),
                         income=str(rng.randrange(50000, 200000)), requests=str(rng.randrange(100)), daytime=str(rng.randrange(2)))
                for c in self.HOLES:
                    r[c] = "" if rng.random() < 0.4 else str(rng.randrange(20, 90))
                out.append(r)
        return out

    def test_folds(self):
        P = explain.Places(self.rows())
        learn, held = P.fold([10], explain.WARDS)
        self.assertEqual({int(w) for w in P.ward[held]}, {10})
        self.assertEqual({int(w) for w in P.ward[learn]}, set(explain.WARDS) - {10})     # nothing from the wards put away
        ids = {i for i, x in zip(P.ids, learn) if x}
        self.assertFalse(ids & {"9-23", "11-0"})                                         # the neighbours across the line
        self.assertTrue({"9-0", "9-22", "11-1"} <= ids)
        learn, held = P.fold(list(explain.CLOSED), explain.WARDS + explain.CLOSED)
        self.assertEqual({int(w) for w in P.ward[held]}, set(explain.CLOSED))
        self.assertEqual({int(w) for w in P.ward[learn]}, set(explain.WARDS))
        ids = {i for i, x in zip(P.ids, learn) if x}
        self.assertFalse(ids & {"2-0", "2-23", "5-0", "14-23", "16-0", "20-23", "22-0"})
        self.assertEqual(sorted(explain.CLOSED), sorted(random.Random(2027).sample(range(1, 26), 5)))
        self.assertEqual(len(explain.WARDS), 20)

    def test_gaps_and_scale(self):
        rows = self.rows()
        P = explain.Places(rows)
        self.assertEqual([n for n in P.label if n.endswith("not known")], [n + ": not known" for n in (
            "vehicles a day (log)", "vehicles an hour (log)", "measured speed", "speed limit", "pedestrians an hour (log)")])
        self.assertEqual(P.group[-1], "people")                           # a gap belongs to the group of what is missing
        learn, held = P.fold([10], explain.WARDS)
        Z, sd = P.prepared(learn)
        self.assertTrue(np.isfinite(Z).all())
        self.assertTrue(np.allclose(Z[learn].mean(0), 0) and np.allclose(Z[learn].std(0), 1))
        j = P.label.index("measured speed")
        n = next(i for i, r in enumerate(rows) if held[i] and not r["speed85"])
        known = [float(r["speed85"]) for i, r in enumerate(rows) if learn[i] and r["speed85"] and r["road_class"] == rows[n]["road_class"]]
        m = next(i for i, r in enumerate(rows) if held[i] and r["speed85"])   # the hole and a known place differ by exactly what they should
        self.assertAlmostEqual((Z[n, j] - Z[m, j]) * sd[j], statistics.median(known) - float(rows[m]["speed85"]), places=6)
        for r, h in zip(rows, held):                                      # what is known about the held places changes nothing
            if h:
                r["speed85"] = r["speed85"] and "500"
        Z2, _ = explain.Places(rows).prepared(learn)
        self.assertTrue(np.array_equal(Z[learn], Z2[learn]))
        rows[0]["streets"] = rows[0]["ravine_m"] = ""                     # never seen, but it mustn't crash or count as no
        self.assertEqual([n for n, x in zip(explain.Places(rows).label, np.isnan(explain.Places(rows).raw[0])) if x and n in (
            "one or two street ends", "four street ends", "five street ends or more", "ravine within 100 m")],
            ["one or two street ends", "four street ends", "five street ends or more", "ravine within 100 m"])
        for r in rows:
            r["streets"], r["ravine_m"] = r["streets"] or "3", r["ravine_m"] or "9"
            r["bins"] = "3"                                               # the same everywhere
            if r["road_class"] == "local":
                r["limit"] = ""                                           # known at no local street: the middle of all others
        P = explain.Places(rows)
        Z, sd = P.prepared(learn)
        self.assertTrue((Z[:, P.label.index("litter bins (log)")] == 0).all() and np.isnan(sd[P.label.index("litter bins (log)")]))
        self.assertTrue(np.isfinite(Z).all())

    def test_regression(self):
        rng = np.random.default_rng(1)
        Z = rng.normal(size=(4000, 3))
        y = rng.poisson(np.exp(0.5 + 0.6 * Z[:, 0] - 0.3 * Z[:, 1])).astype(float)
        b = explain.fit(Z, y, 1)
        self.assertTrue(np.allclose(b, [0.5, 0.6, -0.3, 0], atol=0.05))
        mu = np.exp(b[0] + Z @ b[1:])
        self.assertAlmostEqual(mu.sum(), y.sum(), delta=1e-3)              # the intercept isn't penalised
        self.assertTrue(np.allclose(Z.T @ (y - mu), b[1:], atol=1e-2))     # the penalised slope is zero
        self.assertLess(np.abs(explain.fit(Z, y, 1e6)[1:]).max(), 0.02)
        y[7] = np.nan
        with self.assertRaises(ValueError):
            explain.fit(Z, y, 1)
        with self.assertRaises(ValueError):
            explain.boost(explain.codes(Z, y == y), y, np.ones(4000, bool), np.ones(4000, bool), (1,))

    def test_trees(self):
        rng = np.random.default_rng(2)
        Z = np.column_stack([rng.normal(size=6000), rng.normal(size=6000), rng.random(6000) < 0.01])
        learn = np.arange(6000) < 4000
        C = explain.codes(Z, learn)
        self.assertEqual((C.min(), C[:, 0].max()), (0, explain.BINS - 1))
        self.assertEqual(sorted(set(C[:, 2])), [0, 1])                     # a rare yes is still told from a no
        self.assertLess(np.ptp(np.bincount(C[learn, 0])), 3)
        rare = np.where(np.arange(6000) % 50 == 0, rng.random(6000) + 0.01, 0.0)[:, None]   # nearly always zero, else many values
        R = explain.codes(rare, learn)[:, 0]
        self.assertEqual({int(c) for c in R[rare[:, 0] == 0]}, {0})
        self.assertTrue((R[rare[:, 0] > 0] > 0).all())
        true = np.where((Z[:, 0] > 0) & (Z[:, 1] > 0), 4.0, 1.0)           # only both together
        y = rng.poisson(true).astype(float)
        few, many = explain.boost(C, y, learn, ~learn, (5, 150))
        self.assertTrue(np.array_equal(few, explain.boost(C, y, learn, ~learn, (5,))[0]))
        off = lambda m: np.abs(m - true[~learn]).mean()
        self.assertLess(off(many), 0.15)
        self.assertLess(off(many), off(few))
        b = explain.fit(Z[learn], y[learn], 1)
        self.assertLess(off(many), off(np.exp(b[0] + Z[~learn] @ b[1:])) / 2)   # which the regression can't see
        flat = explain.boost(C, np.ones(6000), learn, ~learn, (20,))[0]
        self.assertTrue(np.allclose(flat, 1))

    def test_chance_and_past(self):
        mu = np.array([0.05, 0.7, 3.0, 40.0])
        rng = np.random.default_rng(3)
        k = rng.poisson(mu, (200000, 4)).astype(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            seen = (2 * (np.where(k > 0, k * np.log(k / mu), 0) - k + mu)).mean(0)
        self.assertTrue(np.allclose(explain.scatter(mu), seen, rtol=0.02))

        class P:
            kind = np.array([0] * 400 + [1] * 400)
        past = np.concatenate([rng.poisson(5.0, 400), rng.poisson(rng.gamma(1, 5, 400))]).astype(float)
        every = np.ones(800, bool)
        own = explain.pulled(P, past, every, every)
        self.assertLess(own[:400].std(), 0.35 * past[:400].std())          # nothing but chance: nearly the average
        self.assertGreater(own[400:].std(), 0.7 * past[400:].std())        # real differences: mostly its own past
        half = np.arange(800) % 2 == 0
        self.assertTrue(np.isnan(explain.pulled(P, past, every, half)[~half]).all())

    def test_points(self):
        rng = np.random.default_rng(4)
        P = explain.Places(self.rows(per_ward=80))
        rate = rng.gamma(1, 6, len(P.ids))
        past, later = rng.poisson(rate).astype(float), rng.poisson(rate / 2).astype(float)
        s = explain.Score(P, past, later, np.isin(P.ward, explain.WARDS), explain.WARDS)
        some = np.isin(P.ward, explain.WARDS)
        self.assertAlmostEqual(s.points(np.full(len(rate), 7.0)), 0)
        self.assertAlmostEqual(s.points(rate), s.points(rate * 9))         # the total isn't part of the question
        self.assertGreater(s.points(rate), s.points(past + 0.05))
        self.assertAlmostEqual(s.points(rate), 100, delta=12)

        def deviance(m):
            m, y = m[some] * later[some].sum() / m[some].sum(), later[some]
            return 2 * sum((a * math.log(a / b) if a else 0) - a + b for a, b in zip(y, m))
        own = s.own[some] * later[some].sum() / s.own[some].sum()
        worst = deviance(np.ones(len(rate)))
        self.assertAlmostEqual(s.points(rate), 100 * (worst - deviance(rate)) / (worst - explain.scatter(own).sum()), places=6)
        self.assertAlmostEqual(s.points(rate, np.array([range(20)]))[0], s.points(rate))
        for ward, at in ((2, 0), (25, 19)):                                # one ward drawn over and over is that ward on its own
            alone = explain.Score(P, past, later, some, [ward])
            self.assertAlmostEqual(s.points(rate, np.array([[at] * 20]))[0], alone.points(rate), delta=0.05)
            self.assertNotAlmostEqual(alone.points(rate), s.points(rate), delta=0.5)
        more = later * np.where(P.ward == 2, 3, 1)                         # and also if it has three times the events of its past
        self.assertAlmostEqual(explain.Score(P, past, more, some, explain.WARDS).points(rate, np.array([[0] * 20]))[0],
                               explain.Score(P, past, more, some, [2]).points(rate), delta=0.05)
        none = later * (P.ward != 2)                                       # no events there at all: no number, and no crash
        got = explain.Score(P, past, none, some, explain.WARDS).points(rate, np.array([[0] * 20, range(20)]))
        self.assertEqual(list(np.isnan(got)), [True, False])
        with self.assertRaisesRegex(ValueError, "nothing to explain"):
            explain.Score(P, past, np.ones(len(rate)), some, explain.WARDS)
        # events shared by two carriageways come in halves, and scatter half as much
        halves = np.mean([np.where(k > 0, k * np.log(np.where(k > 0, k, 1) / rate), 0) - k + rate for k in rng.poisson(2 * rate, (400, len(rate))) / 2], 0) * 2
        self.assertTrue(np.isclose((0.5 * explain.scatter(rate / 0.5)).sum(), halves.sum(), rtol=0.02))
        half = explain.Score(P, past, later, some, explain.WARDS, np.full(len(rate), 0.5))
        mu = s.own[some] * s.scale
        self.assertAlmostEqual(half.floors[:, 16].sum(), (0.5 * explain.scatter(mu / 0.5)).sum())
        self.assertLess(half.points(rate), s.points(rate))
        later[~some] = past[~some] = np.nan                                # the wards put away have no part in it
        self.assertAlmostEqual(explain.Score(P, past, later, some, explain.WARDS).points(rate), s.points(rate))
        with self.assertRaises(ValueError):
            explain.Score(P, past, later, some, explain.WARDS + (1,))

    def test_draws_that_say_nothing(self):
        v = np.arange(1000, dtype=float)
        whole = explain.middle(v)
        self.assertEqual(whole, tuple(np.percentile(v, [2.5, 97.5])))
        v[500] = np.nan
        self.assertAlmostEqual(explain.middle(v)[0], whole[0], delta=1)    # one bad draw doesn't cost the interval
        v[:51] = np.nan
        self.assertTrue(np.isnan(explain.middle(v)).all())                 # many do

    def test_judgement(self):
        yes, small, unsure = (2.0, 0.5, 3.0), (0.9, 0.5, 1.2), (2.0, -0.1, 4.0)
        self.assertEqual([explain.judge(*x) for x in ((yes, yes), (yes, small), (yes, unsure), (small, yes), (unsure, small))],
                         ["helps", "stands in for something else", "stands in for something else", "only together with the others", "no"])
        self.assertEqual([explain.verdict(x).split()[2] for x in (65.0, 64.9, 50.0)], ["explain", "add", "add"])
        self.assertIn("hardly more", explain.verdict(49.9))

    def city(self, d, closed_times=1, by="bins", per=12, years=range(2013, 2026)):
        rng = random.Random(5)
        rows = self.rows()
        reports, pairs = [], []
        for r in rows:
            pairs.append([f"A{r['id']} ST", f"B{r['id']} ST", "one", "road", "", "", "0", "", r["id"]])
            rate = 0.12 * (4 if r["road_class"] == "major arterial" else 1) * math.exp(float(r[by]) / per)
            for year in years:
                n = sum(rng.random() < rate for _ in range(8)) * (closed_times if int(r["ward"]) in explain.CLOSED else 1)
                for k in range(n):
                    when = datetime.datetime(year, 1, 5, 8) + datetime.timedelta(days=7 * k)
                    reports.append([str(when), "wildlife", "Closed", "intersection", "", f"A{r['id']} ST", f"B{r['id']} ST", "", "x"])
        for name, head, body in (("surroundings.csv", surroundings.OUT, [[r[c] for c in surroundings.OUT] for r in rows]),
                                 ("places.csv", places.OUT, pairs), ("dead_animals.csv", extract.OUT, reports)):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([head, *body])

    def test_which_events_count(self):
        with tempfile.TemporaryDirectory() as d:
            self.city(d)
            pairs = [["A ST", "B ST", "one", "road", "", "", "0", "", "2-0"], ["A ST", "C ST", "near", "road", "", "", "9", "", "2-1 2-2"],
                     ["A ST", "E ST", "one", "road", "", "", "0", "", "2-2"], ["A ST", "F ST", "one", "road", "", "", "0", "", "2-1"]]
            day = lambda when, c="B ST", kind="wildlife": [f"{when} 08:00:00", kind, "Closed", "intersection", "", "A ST", c, "", "x"]
            for name, head, body in (("places.csv", places.OUT, pairs), ("dead_animals.csv", extract.OUT, [
                    day("2012-12-30"), day("2013-01-05"), day("2013-01-07"), day("2013-01-10"),    # two days apart: one event; three: two
                    day("2020-12-31"), day("2021-06-01"), day("2022-01-01"), day("2025-12-31"), day("2026-01-05"),
                    day("2016-05-05", "C ST"), day("2023-05-05", "C ST"), day("2024-05-05", kind="domestic"),
                    day("2014-05-05", "E ST"), day("2021-05-05", "F ST")])):
                with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                    csv.writer(fh).writerows([head, *body])
            P, past, later, share, tied = explain.read(d)
            n = [P.ids.index(i) for i in ("2-0", "2-1", "2-2")]
            self.assertEqual((list(past[n]), list(later[n])), ([3, 0.5, 1.5], [2, 0.5, 0.5]))
            self.assertEqual((past.sum(), later.sum()), (5, 3))
            self.assertEqual((list(share[n]), share.min(), tied), ([1, 0.5, 0.75], 0.5, 0))     # two halves and a whole; 2021 has no part
            # a report shared by a place in ward 2 and one in ward 1, which is put away: half of it would get past the lock
            with open(os.path.join(d, "places.csv"), "a", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(["A ST", "D ST", "near", "road", "", "", "9", "", "2-0 1-23"])
            self.assertEqual(explain.read(d)[4], 1)
            for flag in ("--reveal", "--open"):
                code, out, err = run(explain, flag, d)
                self.assertEqual(code, 1)
                self.assertIn("the lock isn't tight", err)
                self.assertNotIn("points", out)

    def test_the_lock_and_the_choice(self):
        """Without --open the events of the five wards are gone before anything is computed. And the
        trees are used only if they gain enough, and learn from the past alone."""
        seen, study, stages, worth = [], explain.Study, explain.STAGES, explain.WORTH

        def look(P, past, later, wards, *rest):
            seen.append((P, past.copy(), later.copy(), wards))
            raise KeyboardInterrupt
        with tempfile.TemporaryDirectory() as d:
            self.city(d)
            explain.Study = look
            try:
                for flag in ("--reveal", "--open"):
                    with self.assertRaises(KeyboardInterrupt):
                        run(explain, flag, d)
            finally:
                explain.Study = study
            (P, past, later, wards), (_, past2, later2, _) = seen
            real = explain.read(d)
            put_away = np.isin(P.ward, explain.CLOSED)
            self.assertTrue(np.isnan(past[put_away]).all() and np.isnan(later[put_away]).all())
            for got, want in ((past, real[1]), (later, real[2])):
                self.assertTrue(np.array_equal(got[~put_away], want[~put_away]))
            self.assertTrue(np.array_equal(past2, real[1]) and np.array_equal(later2, real[2]))
            self.assertEqual(wards, explain.WARDS)
            try:
                explain.STAGES = (5, 20)
                for explain.WORTH, name in ((999, "regression"), (-999, "trees")):
                    s = explain.Study(P, past, later, wards, 100, explain.one_by_one)
                    self.assertEqual((s.name, s.groups["food"][2]), (name, "helps"))
            finally:
                explain.STAGES, explain.WORTH = stages, worth

    def test_the_two_halves_of_people(self):
        P = explain.Places(self.rows())
        named, compared = explain.halves_of(P)
        people = P.columns("people")
        halves = {h: named["+" + h] & ~named["rest"] for h in explain.HALVES}
        self.assertTrue((named["rest"] == ~people).all() and named["all"].all())
        self.assertTrue((halves["numbers"] ^ halves["background"] == people).all())         # every fact in exactly one half, and its gaps with it
        self.assertEqual([n for n, x in zip(P.label, halves["numbers"]) if x],
                         ["other requests (log)", "pedestrians an hour (log)", "density (log)", "pedestrians an hour (log): not known"])
        self.assertEqual(explain.groups_of(P)[1], {g: ((f"+{g}", "road"), ("all", f"-{g}")) for g in ("cars", "shelter", "food", "people")})
        self.assertTrue((explain.groups_of(P)[0]["-people"] == named["rest"]).all())
        self.assertEqual(compared, {"numbers": (("+numbers", "rest"), ("all", "+background")), "background": (("+background", "rest"), ("all", "+numbers"))})
        stages, explain.STAGES = explain.STAGES, (5, 20)
        try:
            with tempfile.TemporaryDirectory() as d:
                for by, per, want in (("requests", 60, ("helps", "no")), ("renters", 0.7, ("no", "helps"))):
                    self.city(d, by=by, per=per)
                    code, shown, err = run(explain, "--people", "--reveal", "--boot", "100", d)
                    self.assertEqual(code, 0, err)
                    self.assertRegex(shown, rf"numbers +[+-].*  {want[0]}\n +background +[+-].*  {want[1]}\n")
                    self.assertRegex(shown, "numbers instead of the background: " + (r"\+" if by == "requests" else "-"))
                    self.assertEqual([n for _, n, _ in explain.PREDICTORS if n in shown], [])   # no single fact is named
                    self.assertNotIn("The five wards", shown)
                code, hidden, err = run(explain, "--people", "--cities", "1", "--boot", "100", d)
                self.assertEqual(code, 0, err)
                self.assertIn("The answer is hidden", hidden)
                self.assertNotIn("on the twenty wards", hidden)
                self.assertEqual(run(explain, "--people", "--open", d)[0], 1)
        finally:
            explain.STAGES = stages

    def test_what_it_shows_and_what_it_keeps(self):
        stages, explain.STAGES = explain.STAGES, (5, 20)
        try:
            with tempfile.TemporaryDirectory() as d:
                self.city(d)
                code, hidden, err = run(explain, "--cities", "1", "--boot", "100", d)
                self.assertEqual(code, 0, err)
                self.assertIn("600 intersections, 480 of them in the twenty wards; 31 predictors, 5 of them with gaps", hidden)
                self.assertIn("The answer is hidden", hidden)
                self.assertNotIn("The twenty wards, each", hidden)
                code, shown, err = run(explain, "--reveal", "--boot", "100", d)
                self.assertEqual(code, 0, err)
                self.assertIn("The five wards stay closed", shown)
                self.assertNotIn("VERDICT", shown)
                self.assertRegex(shown, r"food +\+\d.*helps")
                self.assertNotIn("invented", shown)
                parts = [n for g, n, _ in explain.PREDICTORS if g == "people"]
                self.assertEqual([n for n in parts if n in shown], [])                 # that group only as a whole
                self.assertRegex(shown, r"litter bins \(log\) +step x 1\.[3-9]")       # it is e to the power bins / 12 there
                code, opened, err = run(explain, "--open", "--boot", "100", d)
                self.assertEqual(code, 0, err)
                self.assertRegex(opened, r"VERDICT: -?\d+\.\d points: ")
                self.assertEqual(opened.split("\nThe five wards")[0], shown.split("\nThe five wards")[0])
                P, past, later, share, _ = explain.read(d)
                s = explain.Score(P, past, later, np.isin(P.ward, explain.WARDS), explain.CLOSED, share)   # pulled towards the averages of the twenty
                self.assertRegex(opened.split("\nThe five wards")[1], rf"own past, pulled +{s.points(s.own):.1f}\n")
                self.city(d, closed_times=3)                                           # other events in the five wards:
                self.assertEqual(run(explain, "--reveal", "--boot", "100", d)[1], shown)   # nothing shown may change
                self.assertNotEqual(run(explain, "--open", "--boot", "100", d)[1], opened)
                for bad in (["--boot", "5"], ["--cities", "0"], ["--boot"], ["--nope"], ["--size", "0"], ["--size", "nan"], ["--cities", "1.5"]):
                    self.assertEqual(run(explain, *bad, d)[0], 1)
                self.assertIn("effects 0.5 times as strong", run(explain, "--size", "0.5", "--cities", "1", "--boot", "100", d)[1])
                os.remove(os.path.join(d, "surroundings.csv"))
                self.assertEqual(run(explain, d)[0], 1)
        finally:
            explain.STAGES = stages


class Forecast(unittest.TestCase):
    """Needs numpy, like tools/explain."""
    HOLES, rows, city = Explain.HOLES, Explain.rows, Explain.city

    @classmethod
    def setUpClass(cls):
        global forecast
        Explain.setUpClass()
        forecast = load("forecast")

    def places(self):
        rows = self.rows()
        return explain.Places(rows), explain.Places(rows, forecast.explain.PREDICTORS + forecast.TREES)

    def test_the_pull(self):
        P, _ = self.places()
        rng = np.random.default_rng(1)
        everywhere = np.ones(len(P.ids), dtype=bool)
        past = rng.poisson(rng.gamma(0.7, 6, len(P.ids))).astype(float)
        plain = forecast.towards(P, past, forecast.average(P, past))
        np.testing.assert_allclose(plain, explain.pulled(P, past, everywhere, everywhere))      # the plain one is the one tools/explain compares with
        expected = rng.uniform(2, 20, len(P.ids))
        chance = rng.poisson(expected).astype(float)                                            # they differ from it by chance alone
        self.assertLess(np.abs(forecast.towards(P, chance, expected) / expected - 1).mean(), 0.1)
        wild = expected * rng.choice([0.1, 3], len(P.ids))                                      # by far more than chance
        got = forecast.towards(P, wild, expected)
        self.assertLess(np.abs(got - wild).mean(), 0.2 * np.abs(got - expected).mean())
        self.assertTrue(((got - expected) * (wild - expected) >= 0).all())
        past[P.kind == 3] = 0
        self.assertTrue((forecast.towards(P, past, forecast.average(P, past))[P.kind == 3] == 1e-6).all())

    def test_no_past_gets_in_twice(self):
        P, with_trees = self.places()
        past = np.random.default_rng(2).poisson(5, len(P.ids)).astype(float)
        was = forecast.model(P, past)
        other = past.copy()
        other[P.ward == 7] *= 9
        now = forecast.model(P, other)
        np.testing.assert_array_equal(now[P.ward == 7], was[P.ward == 7])                       # what a ward had says nothing about what is expected there
        self.assertTrue((now[P.ward != 7] != was[P.ward != 7]).all())
        self.assertEqual(len(with_trees.label) - len(P.label), 4)
        city = forecast.City(P, with_trees, None, None, None, None)
        made = forecast.forecasts(city, past)
        self.assertEqual(list(made), list(forecast.KINDS))
        with_trees.raw[:, [n in {t[1] for t in forecast.TREES} for n in with_trees.label]] = 1.0         # the same trees everywhere
        same = forecast.forecasts(city, past)
        np.testing.assert_allclose(same["trees"], made["surroundings"])
        np.testing.assert_array_equal(same["surroundings"], made["surroundings"])
        self.assertGreater(np.abs(made["trees"] - made["surroundings"]).max(), 1e-6)

    def test_the_rule(self):
        P, _ = self.places()
        rng = np.random.default_rng(3)
        true = rng.gamma(1, 6, len(P.ids)) + 0.1
        later, drawn, alike = rng.poisson(true).astype(float), forecast.draws(300), np.ones(len(true))
        score = explain.Score(P, None, later, None, forecast.ALL, own=true)
        self.assertEqual(forecast.compare(score, true, alike, drawn)[3], "better")
        self.assertEqual(forecast.compare(score, alike, true, drawn)[3], "worse")
        gain, low, high, says = forecast.compare(score, true, true * 2, drawn)                  # only the differences between places count
        self.assertEqual((round(gain, 9), says), (0, "can't tell"))
        nearly = true * 0.999 + alike * 0.001
        self.assertEqual(forecast.compare(score, true, nearly, drawn)[3], "can't tell")          # surely better perhaps, but by less than a point
        top = np.zeros(len(true))
        top[5:105] = 1
        self.assertEqual(forecast.at_the_top(top, later), later[5:105].sum() / later.sum())

    def test_which_year_and_what_part(self):
        day = lambda y, part: (datetime.datetime(y, 6, 1), part)
        events, share = forecast.events_in({"a": [day(2012, 1), day(2013, 1), day(2014, 0.5)], "b": [day(2014, 0.5), day(2014, 0.5)], "c": [day(2012, 0.5)]},
                                           {"a": 0, "b": 1, "c": 2}, (2013, 2014))
        self.assertEqual(({y: list(v) for y, v in events.items()}, [round(float(s), 6) for s in share]), ({2013: [1, 0, 0], 2014: [0.5, 1, 0]}, [0.833333, 0.5, 1]))

    def test_sharing_doesnt_depend_on_the_year(self):
        with tempfile.TemporaryDirectory() as d:
            line = lambda when, a: [f"{when} 08:00:00", "wildlife", "Closed", "intersection", "", a, "B ST", "", "x"]
            for name, head, body in (("places.csv", places.OUT, [["A ST", "B ST", "near", "road", "", "", "9", "", "1 2"], ["C ST", "B ST", "one", "road", "", "", "0", "", "3"]]),
                                     ("dead_animals.csv", extract.OUT, [line("2020-05-05", "A ST"), line("2027-05-05", "C ST")])):
                with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                    csv.writer(fh).writerows([head, *body])
            events, share, last, names = forecast.reported(d, ["1", "2", "3"], range(2013, 2028))
            self.assertEqual((list(events[2027]), list(events[2020]), list(share)), ([0, 0, 1], [0.5, 0.5, 0], [0.5, 0.5, 1]))
            self.assertEqual((last.year, names["3"]), (2027, "C St / B St"))

    def test_from_the_trial_to_the_score(self):
        with tempfile.TemporaryDirectory() as top:
            d, path = os.path.join(top, "data"), os.path.join(top, "forecast", "2027.csv")
            os.mkdir(d)

            def more(*days):
                with open(os.path.join(d, "dead_animals.csv"), "a", newline="", encoding="utf-8") as fh:
                    csv.writer(fh).writerows([f"{day} 08:00:00", "wildlife", "Closed", "intersection", "", "A1-0 ST", "B1-0 ST", "", "x"] for day in days)
            self.city(d, years=range(2013, 2027))
            with open(os.path.join(d, "crossings.csv"), "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([places.CROSSINGS] + [[r["id"], "43.7", "-79.4", r["road_class"], 2, "minor"] for r in self.rows()])
            code, out, err = run(forecast, "--years", "4", "--boot", "100", d)
            self.assertEqual(code, 0, err)
            self.assertEqual(sum("against" in line for line in out.splitlines()), 9)
            code, out, err = run(forecast, "--back", "--boot", "100", d)
            self.assertEqual(code, 0, err)
            self.assertRegex(out, r"2023, from 2013 to 2022 \(\d+ events\)")
            self.assertRegex(out, r"2026, up to \w+ \d\d, from 2013 to 2025")
            self.assertEqual(out.count("plain against bare past"), 4)

            def refused(why, *options):
                code, out, err = run(forecast, "--write", *options, d)
                self.assertEqual((code, os.path.exists(path)), (1, False))
                self.assertIn(why, err)
            refused("600 intersections, and the plan is about 19337")
            forecast.PLACES = 600
            refused("more than December is missing", "--without-december")
            more("2026-11-29")
            refused("If December still isn't there")
            forecast.today = lambda: datetime.date(2027, 1, 24)
            refused("If December still isn't there", "--without-december")
            forecast.today = lambda: datetime.date(2027, 1, 25)
            refused("If December still isn't there")
            self.assertEqual(run(forecast, "--write", "--without-december", d)[0], 0)
            with open(path, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual((len(rows), list(rows[0]), rows[0]["intersection"]), (600, forecast.OUT, "A1-0 St / B1-0 St"))
            city = forecast.read(d)
            past = forecast.before(city, 2027)
            made = forecast.forecasts(city, past)
            usual = np.mean([city.events[y].sum() for y in (2022, 2023, 2024, 2025)])
            for k in forecast.KINDS:
                np.testing.assert_allclose([float(r[k]) for r in rows], made[k] / made[k].sum() * usual, rtol=1e-3)
            np.testing.assert_allclose([float(r["past"]) for r in rows], past)
            code, out, err = run(forecast, "--write", "--without-december", d)
            self.assertEqual(code, 1)
            self.assertIn("made once", err)

            more("2026-12-20")
            os.rename(path, path + ".kept")
            self.assertEqual(run(forecast, "--write", d)[0], 0)                        # with December it needs no permission
            os.replace(path + ".kept", path)
            code, out, err = run(forecast, "--score", d)
            self.assertEqual(code, 1)
            self.assertIn("isn't over", err)
            os.rename(path, path + ".kept")
            with open(os.path.join(d, "dead_animals.csv"), "a", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerow(["2027-01-02 08:00:00", "domestic", "Closed", "address", "M1M", "", "", "", "x"])   # any kind will do
            refused("too late")
            os.rename(path + ".kept", path)

            more("2027-01-20", "2027-12-27")
            self.assertIn("isn't over", run(forecast, "--score", d)[2])
            with open(os.path.join(d, "dead_animals.csv"), "a", newline="", encoding="utf-8") as fh:       # a street that places.csv doesn't know
                csv.writer(fh).writerow(["2028-01-05 08:00:00", "wildlife", "Closed", "intersection", "", "NEW ST", "NEWER ST", "", "x"])
            code, out, err = run(forecast, "--score", "--boot", "100", d)
            self.assertEqual(code, 0, err)
            self.assertIn("No reports at all in month 2, 3, 4", out)
            self.assertIn("no verdict", out)
            self.assertNotIn("points", out)
            self.city(d, years=range(2013, 2028))
            more("2027-12-28")
            few, forecast.FEWEST = forecast.FEWEST, 100
            try:
                code, out, err = run(forecast, "--score", "--boot", "100", d)
            finally:
                forecast.FEWEST = few
            self.assertEqual(code, 0, err)
            self.assertRegex(out, r"trees against surroundings: [+-]\d+\.\d \(.*\)   (better|worse|can't tell)")
            with open(path, encoding="utf-8") as fh:
                whole = fh.readlines()
            with open(path, "w", encoding="utf-8") as fh:
                fh.writelines(whole[:-1])
            self.assertIn("doesn't have the 600 intersections", run(forecast, "--score", d)[2])
            for bad in (["--nope"], ["--boot", "5"], ["--years"], ["--without-december"], ["--back", "--score"]):
                self.assertEqual(run(forecast, *bad, d)[0], 1)
            os.remove(os.path.join(d, "surroundings.csv"))
            self.assertEqual(run(forecast, "--back", d)[0], 1)


class Recheck(unittest.TestCase):
    """Needs numpy, like tools/explain."""

    @classmethod
    def setUpClass(cls):
        global recheck
        Explain.setUpClass()
        recheck = load("recheck")

    def test_like_with_like(self):
        rng = np.random.default_rng(1)
        n = 3000
        kind, ward = rng.integers(0, 4, n), rng.integers(1, 26, n)
        requests, events = rng.poisson(rng.gamma(1, 8, n)).astype(float), rng.poisson(3, n).astype(float)
        volume = np.where(rng.random(n) < 0.3, np.nan, rng.random(n))
        near = rng.random(n) < 0.25
        cell = recheck.cells(kind, (requests, 10))
        groups = []
        for c in range(cell.max() + 1):                                    # one road class in each group, and no number of requests in two groups of it
            at = cell == c
            self.assertEqual(len(set(kind[at])), 1)
            others = (kind == kind[at][0]) & ~at
            self.assertFalse(set(requests[at]) & set(requests[others]))
            groups.append((list(events[at & near]), list(events[at & ~near])))
        self.assertGreater(cell.max(), 30)
        ratio, low, high, alone = recheck.compare(ward, events, near, ~near, cell, recheck.weights(500))
        self.assertAlmostEqual(ratio, lib.pooled(groups))                  # the same sum as in all the other tools
        self.assertTrue(low < ratio < high and alone == 0)
        two = recheck.cells(kind, (requests, 10), (volume, 3))
        self.assertTrue(((two == -1) == np.isnan(volume)).all())
        for c in range(two.max() + 1):                                     # finer groups lie inside groups by requests alone at the same places
            self.assertEqual(len(set(recheck.cells(kind, (np.where(np.isnan(volume), np.nan, requests), 10))[two == c])), 1)
        self.assertEqual(sorted(recheck.holdings(kind, requests, volume, volume)), ["a", "b", "d", "requests"])
        self.assertEqual(set(recheck.cells(kind)), {0, 1, 2, 3})

    def test_wards_are_drawn_whole(self):
        ward = np.repeat(np.arange(1, 26), 40)
        near = np.tile(np.arange(40) < 20, 25)
        events = np.where(near, np.where(ward <= 5, 10.0, 1.0), 1.0)      # all of the difference is in five wards
        cell = np.zeros(1000, dtype=int)
        times = recheck.weights(400)
        self.assertEqual((times.shape, set(times.sum(1))), ((400, 25), {25.0}))
        ratio, low, high, _ = recheck.compare(ward, events, near, ~near, cell, times)
        self.assertAlmostEqual(ratio, 2.8)
        by_hand = sorted(1 + 9 * t[:5].sum() / 25 for t in times)
        self.assertAlmostEqual(low, np.percentile(by_hand, 2.5))
        self.assertAlmostEqual(high, np.percentile(by_hand, 97.5))
        cell[:] = np.where(near & (ward == 1), 1, 0)                       # these have no far place like them
        self.assertAlmostEqual(recheck.compare(ward, events, near, ~near, cell)[3], 200 / 1400)
        self.assertTrue(math.isnan(recheck.compare(ward, events, near, ~near, cell - 9)[0]))
        self.assertTrue(math.isnan(recheck.compare(ward, events * 0, near, ~near, cell, times)[0]))
        cell[:] = 0
        self.assertEqual(recheck.compare(ward, events * near, near, ~near, cell, times)[:1], (math.inf,))        # as lib.pooled has it
        got = recheck.compare(ward, np.where(near | (ward == 1), 1.0, 0.0), near, ~near, cell, times)            # some draws miss the one ward with far events
        self.assertEqual((got[0], recheck.verdict(*got[:3])), (25.0, "can't tell"))

    def test_the_verdict(self):
        says = [recheck.verdict(*x) for x in ((1.4, 1.1, 1.7), (1.23, 1.01, 1.5), (1.2, 1.01, 1.4), (1.1, 0.95, 1.22), (1.1, 0.9, 1.23), (1.3, 0.9, 1.8),
                                              (0.8, 0.7, 0.9), (1.3, math.nan, math.nan))]
        self.assertEqual(says, ["it stands"] * 2 + ["something, but mostly how busy the corners are", "it was how busy the corners are"] + ["can't tell"] * 2
                         + ["the other way round", "can't tell"])

    def test_the_road_a_corner_speaks_for(self):
        lines = [("1", "bend", "local", 100.0), ("bend", "2", "local", 300.0),         # 400 m between them: 200 each
                 ("2", "end", "local", 70.0),                                         # a dead end belongs to the last corner
                 ("1", "3", "collector", 50.0), ("3", "3", "collector", 30.0),       # a loop
                 ("x", "y", "local", 999.0), ("", "1", "local", 5.0), ("1", "2", "trail", 10.0)]
        got = recheck.main_streets(lines, {"1": "local", "2": "local", "3": "collector", "4": "local"})
        self.assertEqual(got, {"1": 200.0, "2": 270.0, "3": 55.0})                    # the collector says nothing for a local corner
        got = recheck.main_streets([("1", "m", "local", 10.0), ("m", "2", "local", 10.0), ("m", "far", "local", 500.0)], {"1": "local", "2": "local"})
        self.assertEqual(sum(got.values()), 520.0)
        self.assertEqual(recheck.main_streets(lines[::-1], {"1": "local", "2": "local"}), {"1": 200.0, "2": 270.0})
        line = json.dumps({"type": "MultiLineString", "coordinates": [[[-79.4, 43.7], [-79.4, 43.701]], [[-79.4, 43.8], [-79.4, 43.801]]]})
        self.assertAlmostEqual(recheck.metres_of(line), 222.4, places=1)              # the gap between the parts isn't street
        with self.assertRaises(ValueError):
            recheck.metres_of('{"type": "Point", "coordinates": [1, 2]}')

    def test_which_requests(self):
        ours = "Transportation Services"
        for kind in ("Road - Pot hole", "Traffic Signal Maintenance", "Missing/Damaged Signs", "PXO Maintenance", "Sidewalk Icy|| Needs Sand/Salt"):
            self.assertTrue(recheck.no_valley(kind, ours), kind)
        for kind in ("Pot hole on Expressway", "Bridge Icy Needs Sand/Salt", "Road - Sinking", "Storm Clean Up", "Investigate Policing", "Road - Cleaning/Debris"):
            self.assertFalse(recheck.no_valley(kind, ours), kind)
        self.assertFalse(recheck.no_valley("Election Signs", "Municipal Licensing & Standards"))
        count, line = collections.Counter(), "2015-05-01 08:00:00.0000000,Closed,Intersection,A St,B St,Ward A,{},Transportation Services,x\r\n"
        text = HEAD + line.format("Road - Pot hole") + line.format("Road - Sinking")
        recheck.surroundings.other_requests(text, 2015, count, recheck.no_valley)
        self.assertEqual(dict(count), {("A ST", "B ST"): 1})
        surroundings.other_requests(text, 2015, count)                                 # without a wish, all of them
        self.assertEqual(dict(count), {("A ST", "B ST"): 3})

    def made_up(self, n=12000):
        """Corners near a ravine are twice as busy."""
        rng = np.random.default_rng(5)
        kind, ward, near = rng.integers(0, 4, n), rng.integers(1, 26, n), rng.random(n) < 0.25
        requests = rng.poisson(rng.gamma(2, 15, n) * (1 + near)).astype(float)
        length = np.where(rng.random(n) < 0.02, np.nan, rng.gamma(4, 50, n))
        volume = np.where(rng.random(n) < 0.3, np.nan, rng.gamma(2, 5000, n))
        return recheck.City(ward, ward * 2 + rng.integers(0, 2, n), kind, np.where(near, 50.0, 400.0), near, requests, np.ones(4), requests, volume, length,
                            rng.poisson(3, n).astype(float))

    def test_the_truth_is_found(self):
        city = self.made_up()
        self.assertTrue((recheck.roughness(city.requests, city.requests, city.kind) == 1).all())
        rng = np.random.default_rng(6)
        true = rng.gamma(2, 4, 12000)
        halves = [3.0 * rng.poisson(true * x) for x in (1, 2)]                         # three calls at a time, and one half has twice as many
        self.assertTrue(np.allclose(recheck.roughness(*halves, city.kind), 3, atol=0.3))
        for effect in recheck.EFFECTS:
            raw, held = [], []
            for n in range(6):
                requests, events = recheck.invent(city, effect, 1.0, 1.0, np.random.default_rng(n))
                raw.append(recheck.compare(city.ward, events, city.near, ~city.near, recheck.cells(city.kind))[0])
                held.append(recheck.compare(city.ward, events, city.near, ~city.near, recheck.cells(city.kind, (requests, 10)))[0])
            self.assertGreater(np.mean(raw), 1.6 * effect)
            self.assertAlmostEqual(np.mean(held) / effect, 1, delta=0.12)
        self.assertAlmostEqual(requests.sum() / city.requests.sum(), 1, delta=0.05)

    def test_the_answer_is_hidden(self):
        city = self.made_up()
        was, recheck.read = recheck.read, lambda data: city
        shown, recheck.reveal = recheck.reveal, lambda *a: self.fail("the answer was computed")
        try:
            code, out, err = run(recheck, "--cities", "1", "--boot", "100")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("The answer is hidden", out)
            recheck.reveal = shown
            self.assertIn("Times the events within 100 m of a ravine area", run(recheck, "--reveal", "--boot", "100")[1])
        finally:
            recheck.read, recheck.reveal = was, shown
        for wrong in (["--cities"], ["--cities", "0"], ["--boot", "x"], ["--open"]):
            self.assertEqual(run(recheck, *wrong)[0], 1)
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("could not read the inputs", run(recheck, d)[2])


class OddPlaces(unittest.TestCase):
    """Needs numpy, like tools/explain."""

    @classmethod
    def setUpClass(cls):
        global odd, recheck
        Explain.setUpClass()
        odd = load("odd")
        recheck = odd.recheck

    def invented(self, per_ward=80, seed=3):
        """25 wards of corners 200 m apart in a line, wards 2 km apart, with events that follow the number of bins."""
        rows = Explain.rows(self, per_ward)
        for r in rows:
            r["length"] = "" if r["id"] == "4-4" else "120"
            w, n = map(int, r["id"].split("-"))
            r.update(at=(43.6, -79.6), name=r["id"], xy=(n * 200.0, w * 2000.0))
        P = odd.explain.Places([{k: v for k, v in r.items() if k not in ("at", "name", "xy")} for r in rows], odd.explain.PREDICTORS + odd.LENGTH)
        rng = np.random.default_rng(seed)
        rate = np.exp(np.array([float(r["bins"]) for r in rows]) / 20) * np.where(P.kind <= 1, 1.0, 0.3)
        return odd.City(P, {y: rng.poisson(rate).astype(float) for y in odd.YEARS}, odd.Near([r["xy"] for r in rows]), rows), rng

    HOLES, rows = Explain.HOLES, Explain.rows

    def test_neighbours(self):
        rng = random.Random(1)
        points = [(rng.uniform(-900, 900), rng.uniform(-900, 900)) for _ in range(300)] + [(0.0, 5000.0), (250.0, 5000.0), (500.1, 5000.0)]
        near, values = odd.Near(points), np.arange(303.0)
        for n, p in enumerate(points):
            by_hand = {m for m, q in enumerate(points) if math.dist(p, q) <= 250}
            self.assertEqual((set(near.of[n]), len(near.of[n])), (by_hand, len(by_hand)))
            self.assertEqual(near.total(values)[n], sum(by_hand))
        self.assertEqual([len(near.of[n]) for n in (300, 301, 302)], [2, 2, 1])

    def test_how_sure(self):
        x = np.array([0.01, 0.5, 1.9, 2.1, 7.0, 40.0, 300.0])
        np.testing.assert_allclose(odd.above(1.0, x), np.exp(-x), rtol=1e-9)                       # these two are known exactly
        for shape in (2, 7, 40):
            by_hand = [sum(math.exp(k * math.log(v) - v - math.lgamma(k + 1)) for k in range(shape)) for v in x]
            np.testing.assert_allclose(odd.above(float(shape), x), by_hand, rtol=1e-9, atol=1e-13)
        rng = np.random.default_rng(1)
        for shape in (0.05, 0.4, 2.5, 60.3, odd.FIRMEST):
            drawn = rng.gamma(shape, 1, 400_000)
            for v in np.percentile(drawn, [30, 50, 95]):
                self.assertAlmostEqual(odd.above(np.array([shape]), v)[0], (drawn > v).mean(), delta=0.004)
        self.assertGreater(odd.above(np.array([0.05]), 0.5 * 0.25)[0], 0.05)                       # nothing seen, hardly anything expected: not sure of anything

    def test_what_is_expected(self):
        city, _ = self.invented()
        P, events = city.P, odd.total(city, odd.YEARS)
        s = odd.expect(P, events)
        np.testing.assert_allclose(odd.by_ward(P, s), odd.by_ward(P, events))                      # each ward has its own total
        self.assertGreater(np.corrcoef(s, events)[0, 1], 0.8)
        self.assertEqual(P.label.count("length of road (log)"), 1)
        other = events.copy()
        n = P.ids.index("9-5")
        other[n] += 50                                                                           # what is reported at a corner changes nothing about how the
        t = odd.expect(P, other)                                                                 # corners of its ward compare with each other
        at = P.ward == 9
        np.testing.assert_allclose(t[at] / t[at].sum(), s[at] / s[at].sum())
        self.assertGreater(odd.firmness(P, events, s).min(), 5)                                  # nothing but chance here: a firm pull
        self.assertLess(odd.firmness(P, events * np.where(np.arange(len(s)) % 2, 3, 0.1), s).max(), 3)

    def test_which_are_odd(self):
        city, rng = self.invented()
        P = city.P
        self.assertFalse(odd.judge(city, odd.total(city, odd.YEARS)).more.any())
        rate = odd.expect(P, odd.total(city, odd.YEARS)) / len(odd.YEARS)
        def give(times):                                                                         # {corner: how many times what is expected, by year}
            events = {y: rng.poisson(rate).astype(float) for y in odd.YEARS}
            for ident, by_year in times.items():
                n = P.ids.index(ident)
                for y in odd.YEARS:
                    events[y][n] = np.round(rate[n] * by_year(y) + (0.5 if by_year(y) > 1 else 0))
            return city._replace(events=events)
        big = [i for i, k in zip(P.ids, P.kind) if k <= 1 and rate[P.ids.index(i)] > 1.5 and 2 < int(i.split("-")[1]) < 77]
        a, b, c, d = (next(i for i in big if int(i.split("-")[0]) == w) for w in (6, 8, 10, 12))
        made = give({a: lambda y: 5, b: lambda y: 0, c: lambda y: 9 if y < 2022 else 0, d: lambda y: 5})
        beside = [m for m in city.near.of[P.ids.index(d)] if m != P.ids.index(d)]
        for y in odd.YEARS:
            for m in beside:
                made.events[y][m] = 0                                                              # everybody names d and nobody the corners beside it
            made.events[y][P.ids.index(d)] = np.round(rate[P.ids.index(d)] + rate[beside].sum())
            for m in city.near.of[P.ids.index(b)]:
                made.events[y][m] *= 0.3                                                          # around b it is quiet everywhere
        everything = odd.judge(made, odd.total(made, odd.YEARS))
        got = odd.judge(made, odd.total(made, odd.YEARS), odd.total(made, odd.RECENT))
        n = [P.ids.index(i) for i in (a, b, c, d)]
        self.assertEqual((list(everything.more[n]), list(got.more[n])), ([True, False, True, False], [True, False, False, False]))
        self.assertTrue(got.fewer[n[1]] and not got.more[got.fewer].any())
        self.assertTrue(got.extra[n[0]] > 0 > got.extra[n[1]])

    def test_one_entry_for_one_place(self):
        near = odd.Near([(0, 0), (200, 0), (400, 0), (5000, 0), (9000, 0)] + [(20000 + 1000 * n, 0) for n in range(30)])
        city = odd.City(collections.namedtuple("P", "ids")([str(n) for n in range(35)]), None, near, None)
        extra = np.array([3.0, 5.0, 4.0, -9.0, 1.0] + [0.5] * 30)
        got = odd.listed(city, np.array([True] * 3 + [False, True] + [False] * 30), extra)
        self.assertEqual(got, [(1, [2, 0]), (4, [])])
        self.assertEqual(len(odd.listed(city, np.array([True] * 35), extra)), odd.TOP)
        self.assertEqual(odd.listed(city, np.array([True] * 35), extra)[0], (3, []))              # far fewer counts as much as far more
        self.assertEqual(odd.listed(city, np.zeros(35, dtype=bool), extra), [])

    def test_the_check(self):
        city, rng = self.invented()
        n = [i for i, k in enumerate(city.P.kind) if k <= 1][::9]
        lucky = {y: v.copy() for y, v in city.events.items()}
        for y in odd.YEARS:
            city.events[y][n] = city.events[y][n] * 6 + 3                                        # odd every year
            if y % 2:
                lucky[y][n] = lucky[y][n] * 6 + 3                                                 # odd in every second year only
        ratio, low, high, corners, holds = odd.check(city, 300)["more"]
        self.assertTrue(holds and ratio > 3 and corners == 2 * odd.TOP and low < ratio < high)
        ratio, low, high, corners, holds = odd.check(city._replace(events=lucky), 300)["more"]
        self.assertTrue(not holds and ratio < 1.3 and corners == odd.TOP)
        self.assertEqual(odd.check(self.invented()[0], 300)["fewer"][3:], (0, False))

    def test_the_edge(self):
        city, _ = self.invented()
        events = odd.total(city, odd.YEARS)
        self.assertIsNone(odd.at_the_edge(city, events, events, 300))
        for n, r in enumerate(city.rows):
            r["known"] = "0.7999" if n % 40 == 0 else "0.8"
        at = np.arange(len(city.rows)) % 40 == 0
        n, times, low, high = odd.at_the_edge(city, np.where(at, 3.0, 1.0), np.where(at, 2.0, 5.0), 300)
        self.assertEqual(n, 50)
        for got in (times, low, high):
            self.assertAlmostEqual(got, 1.5)
        n, times, low, high = odd.at_the_edge(city, np.where(at, city.P.ward * 1.0, 1.0), np.where(at, 13.0, 5.0), 300)
        self.assertAlmostEqual(times, 1)
        self.assertTrue(0.6 < low < 0.9 and 1.1 < high < 1.4)                                    # whole wards are drawn again

    def files(self, d):
        """What tools/odd reads, for a made-up city. Returns the ids of its corners."""
        Explain.city(self, d, years=range(2013, 2027))
        with open(os.path.join(d, "dead_animals.csv"), "a", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerow(["2026-12-05 08:00:00", "wildlife", "Closed", "intersection", "", "A1-0 ST", "B1-0 ST", "", "x"])      # after the plan's last day
        ids = [f"{w}-{n}" for w in range(1, 26) for n in range(24)]
        os.mkdir(os.path.join(d, "raw"))
        line = lambda n, a, b: [n, a, b, "Local", json.dumps({"type": "LineString", "coordinates": [[-79.4, 43.7], [-79.4, 43.702]]})]
        for name, head, body in (("crossings.csv", places.CROSSINGS, [[i, 43.6 + 0.01 * k, -79.4, "local", 2, "minor"] for k, i in enumerate(ids)]),
                                 ("raw/centreline.csv", recheck.CENTRELINE, [line("7", "1-3", "x"), line("7", "1-3", "x"), line("8", "x", "2-3")]),
                                 ("raw/intersections.csv", ["INTERSECTION_ID", "INTERSECTION_DESC"], [["1-3", "Big Rd / A St / B St"], ["1-3", "again"]])):
            with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([head, *body])
        return ids

    def test_from_the_files(self):
        with tempfile.TemporaryDirectory() as d:
            ids = self.files(d)
            city = odd.read(d)
            n = city.P.ids.index("1-3")
            self.assertEqual((city.P.ids, city.rows[n]["name"], city.rows[0]["name"]), (ids, "Big Rd / A St / B St", ""))
            self.assertAlmostEqual(float(city.rows[n]["length"]), 222.4, places=1)                # half of the 445 m to 2-3, each street once
            self.assertAlmostEqual(city.P.raw[n, city.P.label.index("length of road (log)")], math.log1p(222.4), places=3)
            self.assertEqual(city.rows[0]["length"], "")
            with open(os.path.join(d, "dead_animals.csv"), newline="", encoding="utf-8") as fh:
                self.assertEqual(odd.total(city, odd.YEARS).sum(), len(list(csv.reader(fh))) - 2)   # seven days apart, so each report is an event; but not the last
            self.assertEqual([len(got) for got in city.near.of], [1] * 600)

    def test_hidden_until_asked(self):
        city, _ = self.invented()
        n = [i for i, k in enumerate(city.P.kind) if k <= 1][::9]
        for y in odd.YEARS:
            city.events[y][n] = city.events[y][n] * 6 + 3
        was, odd.read, shown, odd.reveal = odd.read, lambda data: city, odd.reveal, lambda *a: self.fail("the answer was shown")
        try:
            with tempfile.TemporaryDirectory() as d:
                code, out, err = run(odd, "--cities", "1", "--boot", "100", d)
                self.assertEqual((code, err, os.listdir(d)), (0, "", []))
                self.assertIn("The answer is hidden", out)
                odd.reveal = shown
                for r in city.rows[::40]:
                    r["known"] = "0.5"
                code, out, err = run(odd, "--reveal", "--boot", "100", d)
                self.assertEqual((code, err), (0, ""))
                self.assertIn("The 50 corners at the edge of the city", out)
                self.assertIn("FAR MORE than expected", out)
                with open(os.path.join(d, "odd.csv"), newline="", encoding="utf-8") as fh:
                    rows = list(csv.DictReader(fh))
                self.assertEqual((sum(r["kind"] == "more" for r in rows), rows[0]["kind"], rows[0]["rank"]), (odd.TOP, "more", "1"))
                self.assertGreater(float(rows[0]["times"]), 1.5)
                city, _ = self.invented()                                                        # nothing odd in this one
                code, out, err = run(odd, "--reveal", "--boot", "100", d)
                self.assertEqual((code, out.count("IT DOES NOT HOLD: no list"), out.count("than expected:")), (0, 2, 0))
                with open(os.path.join(d, "odd.csv"), newline="", encoding="utf-8") as fh:
                    self.assertEqual(len(list(csv.reader(fh))), 1)
        finally:
            odd.read, odd.reveal = was, shown
        for wrong in (["--cities"], ["--cities", "0"], ["--boot", "x"], ["--open"]):
            self.assertEqual(run(odd, *wrong)[0], 1)
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("could not read the inputs", run(odd, d)[2])


class Eyes(unittest.TestCase):
    """Needs numpy, like tools/explain."""

    @classmethod
    def setUpClass(cls):
        global eyes
        Explain.setUpClass()
        eyes = load("eyes")
        cls.DAY = np.concatenate([np.zeros(7), np.linspace(0, 1, 13), np.ones(5)])        # calls come between seven and seven

    def invented(self, per_ward=60, seed=5):
        """25 wards of corners, a quarter of them in each road class, before anything has happened there."""
        rng = np.random.default_rng(seed)
        n = 25 * per_ward
        kind = np.tile(np.arange(4), n // 4)
        busy = np.log1p(rng.gamma(1.0, 1.0, n) * np.array([60, 30, 15, 8])[kind])
        events = np.array([12.0, 6.0, 3.0, 1.5])[kind]
        near = np.array([(a, b) for a in range(n) for b in (a - 1, a + 1) if 0 <= b < n]).T
        return eyes.City(kind, np.repeat(np.arange(1, 26), per_ward), busy, events, None, None, [(k,) for k in range(n)], tuple(near), ((0.0, 5000 * 24.0),))

    def test_the_hours_of_a_day(self):
        day = eyes.day_by_hour(np.array([8.5, 8.9, 24 + 9.0, 48 + 23.99]))
        self.assertEqual((len(day), day[8], day[9], day[10], day[23], day[24]), (25, 0, 0.5, 0.75, 0.75, 1))
        got = eyes.counted(np.array([3.0, 13.0, 24 + 13.0, 47.0]), self.DAY)
        np.testing.assert_allclose(got, [0, 0.5, 1.5, 2])
        self.assertAlmostEqual(np.diff(eyes.counted(np.array([20.0, 30.0]), self.DAY))[0], 0)       # nobody calls at night

    def test_what_follows_a_first_report(self):
        rng = random.Random(4)
        reports = []
        for spot in range(40):
            t = rng.uniform(0, 300)
            while t < 6000:
                reports.append((spot, t))
                t += rng.choice([0.03, 0.08, 2.0, 11.9, 12.1, 30.0, 71.0, 73.0, 335.0, 337.0, 700.0]) * rng.uniform(0.99, 1.01)
        rng.shuffle(reports)
        near = [(a, b) for a in range(40) for b in (a - 1, a + 1) if 0 <= b < 40]
        rng.shuffle(near)
        spans = ((0.0, 2500.0), (3000.0, 6000.0))
        city = eyes.City(None, None, None, None, np.array([s for s, _ in reports]), np.array([t for _, t in reports]), [(n,) for n in range(40)],
                         tuple(np.array(near).T), spans)
        inside = [(s, t) for s, t in reports if any(a <= t < b for a, b in spans)]
        events = [0] * 40
        for spot in range(40):
            mine = sorted(t for s, t in inside if s == spot)
            events[spot] = sum(i == 0 or t - mine[i - 1] >= 72 for i, t in enumerate(mine))
        np.testing.assert_array_equal(eyes.merged(np.array([s for s, _ in inside]), np.array([t for _, t in inside]), 40), events)
        np.testing.assert_array_equal(eyes.events_in(city, spans), events)
        self.assertLess(eyes.events_in(city, spans[1:]).sum(), sum(events))
        for window, nearby in ((12.0, False), (12.0, True), (24.0, False)):
            second, time, new, firsts = [0] * 40, [0.0] * 40, [0.0] * 40, 0
            for s, t in reports:
                if any(q == s and 0 < t - u <= 14 * 24 for q, u in reports) or not any(a <= t - 14 * 24 and t + window <= b for a, b in spans):
                    continue
                firsts += 1
                spots = {s} | ({b for a, b in near if a == s} if nearby else set())
                later = [u for q, u in reports if q in spots and 5 / 60 < u - t <= window]
                until = min(later, default=t + window)
                took = float(np.diff(eyes.counted(np.array([t + 5 / 60, until]), self.DAY))[0])
                second[s] += bool(later)
                time[s] += took
                new[s] += took * (max(events[s] - 1, 0) + sum(events[q] for q in spots - {s})) / (5500 / 24)
            got = eyes.follow(city, self.DAY, window, nearby=nearby)
            self.assertGreater(firsts, 40)
            self.assertGreater(sum(second), 10)
            np.testing.assert_allclose(got.second, second)
            np.testing.assert_allclose(got.time, time, atol=1e-6)
            np.testing.assert_allclose(got.new, new, atol=1e-6)

    def test_right_at_twelve_hours(self):
        spot, minute = np.arange(20_000, 20_060), np.arange(60) / 60
        for later, many in ((12, 60), (12 + 1 / 3600, 0)):
            late = eyes.City(None, None, None, None, np.tile(spot, 2), np.concatenate([8761 + minute, 8761 + minute + later]), [(0,)] * 20_060, None, ((0.0, 9999.0),))
            self.assertEqual(eyes.follow(late, self.DAY).second.sum(), many)

    def test_the_second_week(self):
        def city(*hours):
            return eyes.City(None, None, None, None, np.zeros(len(hours), dtype=int), np.array(hours), [(0,)], None, ((0.0, 2400.0),))
        self.assertEqual(eyes.second_week(city(2200.0, 2201.0), self.DAY), (0, 0))                   # too near the end to know its second week
        self.assertEqual(eyes.second_week(city(1000.0, 1001.0), self.DAY), (0, 0))
        got, expected = eyes.second_week(city(1000.0, 1200.0, 1900.0), self.DAY)
        self.assertEqual(got, 1)
        self.assertAlmostEqual(expected, 2 * np.diff(eyes.counted(np.array([1168.0, 1200.0]), self.DAY))[0] / 100 + 2 * 7 / 100)     # 1900 has seen no other for a week, either

    def test_how_steeply(self):
        rng = np.random.default_rng(2)
        n = 40_000
        kind, busy, time = rng.integers(0, 4, n), rng.normal(3, 1, n), rng.uniform(0, 3, n)
        X = np.column_stack([kind == k for k in range(4)] + [busy]).astype(float)
        true, new = np.array([-3.0, -3.5, -4.0, -4.5, 0.6]), 0.05 * time
        seen = rng.poisson(time * np.exp(X @ true) + new).astype(float)
        b = eyes.fit(X, seen, time, new, np.ones(n))
        np.testing.assert_allclose(b, true, atol=0.12)
        rise = time * np.exp(X @ b)
        np.testing.assert_allclose(X.T @ ((seen / (rise + new) - 1) * rise), 0, atol=1e-3)          # the top of the likelihood
        np.testing.assert_allclose(eyes.fit(X, seen, time, new, np.ones(n), true), b, atol=1e-5)    # from wherever it starts
        ward = rng.integers(1, 26, n)
        whole, drawn = eyes.steep(kind, ward, busy, eyes.Seen(seen, time, new), eyes.recheck.weights(5), eyes.explain.one_by_one)
        np.testing.assert_allclose(whole, b, atol=1e-6)
        times = eyes.recheck.weights(5)[2]
        again = np.repeat(np.arange(n), times[ward - 1].astype(int))                               # a ward drawn twice counts twice
        np.testing.assert_allclose(drawn[2], eyes.fit(X[again], seen[again], time[again], new[again], np.ones(len(again))), atol=1e-5)
        few = np.where(kind == 3, np.where(ward == 1, seen, 0), seen)                              # local streets have second reports in one ward only
        more = np.where(kind == 3, seen[kind == 3].sum() / time[kind == 3].sum() / 5, 0) * time + new
        one = np.zeros((1, 25))
        one[0, :3] = 1
        whole, drawn = eyes.steep(kind, ward, busy, eyes.Seen(few, time, more), one, eyes.explain.one_by_one)
        self.assertLess(whole[3], -12)
        at = one[0][ward - 1] > 0
        by_hand = eyes.fit(X[at], few[at], time[at], more[at], np.ones(at.sum()), true)            # where that ward has weight there is a rate
        self.assertGreater(by_hand[3], -12)
        np.testing.assert_allclose(drawn[0], by_hand, atol=1e-4)

    def test_big_roads_against_small(self):
        kind, ward = np.array([0, 0, 3, 3, 1]), np.array([1, 2, 1, 2, 1])
        seen = eyes.Seen(np.array([10.0, 2, 3, 1, 99]), np.array([4.0, 4, 8, 8, 1]), np.array([2.0, 0, 1, 1, 0]))
        times = np.zeros((2, 25))
        times[0, 0], times[1, 1] = 3, 1
        whole, drawn = eyes.big_against_small(kind, ward, seen, times)
        self.assertAlmostEqual(whole, math.log((10 / 8) / (2 / 16)))
        self.assertAlmostEqual(drawn[0], math.log((8 / 4) / (2 / 8)))
        def second(a, b):
            whole, drawn = eyes.big_against_small(kind[1:3], ward[:2] * 0 + 1, eyes.Seen(np.array([a, b]), np.array([4.0, 40]), np.array([1.0, 1])), times[:1])
            return whole, drawn[0]
        self.assertTrue(np.isnan(second(1.0, 0.5)).all())                                          # no rate on either: nothing to compare
        for (whole, drawn), sign in ((second(1.0, 3), -1), (second(3.0, 1), 1)):                   # on one only: no number, but the interval is to know
            self.assertTrue(math.isnan(whole) and sign * drawn > 15)
        none = eyes.big_against_small(kind[:2], ward[:2], eyes.Seen(*(v[:2] for v in seen)), times[:1])
        self.assertTrue(math.isnan(none[0]) and np.isnan(none[1]).all())

    def test_the_verdict(self):
        much, part, no, open_ = eyes.VERDICTS
        for got, want in (((0.5, 0.1, 0.9, 1.0), much), ((0.49, 0.1, 0.9, 1.0), part), ((0.1, -0.1, 0.49, 1.0), no), ((0.1, -0.1, 0.5, 1.0), open_),
                          ((0.9, -0.1, 1.9, 1.0), open_), ((-0.5, -0.8, -0.2, 1.0), no), ((0.5, 0.1, 0.9, -1.0), open_), ((0.5, math.nan, math.nan, 1.0), open_)):
            self.assertEqual(eyes.verdict(*got), want, got)
        self.assertAlmostEqual(eyes.reported(0.5, 2), 0.5)

    def test_invented_cities(self):
        city = self.invented()
        for world, much in ((0, True), (1, False)):
            made, unseen = eyes.invent(city, self.DAY, *eyes.WORLDS[world][1:], np.random.default_rng(1))
            self.assertAlmostEqual(made.events.sum() / city.events.sum(), 1, delta=0.15)
            self.assertEqual(len(made.hours), len(made.spot))
            self.assertTrue(((made.hours % 24 >= 7) & (made.hours % 24 <= 19.001)).all())           # nobody calls at night here
            seen = eyes.follow(made, self.DAY)
            self.assertTrue(0.02 < seen.second.sum() / made.events.sum() < 0.08)
            rate = [(seen.second[made.kind == k].sum() - seen.new[made.kind == k].sum()) / seen.time[made.kind == k].sum() for k in (0, 3)]
            self.assertEqual(rate[0] / rate[1] > 3, much, rate)
            self.assertEqual(unseen[4] - unseen[1] > 0.1, much, unseen)

    def test_reported_by_nobody(self):
        city = eyes.City(np.array([0, 3, 3]), None, np.array([0.0, 0, math.log(2)]), None, None, None, None, None, None)
        b = np.array([math.log(1.0), 0, 0, math.log(0.5), 1.0])                                    # rates 1, 0.5 and 1 a day: with 3 days 3/4, 3/5 and 3/4 get reported
        got = eyes.missed(city, np.array([6.0, 3, 6]), b, 3)
        np.testing.assert_allclose([got[0], got[1], got[4]], [1 - 15 / 21, 1 - 6 / 8, 1 - 9 / 13])

    def test_from_the_files(self):
        with tempfile.TemporaryDirectory() as d:
            dead = [["2014-05-01 08:00:00", "wildlife", "A ST", "B ST"], ["2014-05-01 10:00:00", "wildlife", "A ST", "B ST"], ["2014-05-01 10:00:00", "domestic", "A ST", "B ST"],
                    ["2023-05-01 06:00:00", "wildlife", "A ST", "C ST"], ["2023-05-01 09:00:00", "wildlife", "A ST", "D ST"], ["2023-05-01 09:00:00", "wildlife", "A ST", "FAR ST"],
                    ["2021-12-01 09:00:00", "wildlife", "A ST", "B ST"], ["2012-12-01 09:00:00", "wildlife", "A ST", "B ST"], ["2026-12-01 09:00:00", "wildlife", "A ST", "B ST"]]
            tables = {"surroundings.csv": [["id", "ward", "road_class", "requests"], ["1", "1", "local", "0"], ["2", "3", "major arterial", "7"], ["3", "3", "major arterial", "9"]],
                      "crossings.csv": [["id", "lat", "lon"], ["1", "43.7", "-79.4"], ["2", "43.701", "-79.4"], ["3", "43.7012", "-79.4"], ["4", "43.9", "-79.4"]],
                      "places.csv": [["street_a", "street_b", "match", "ids"], ["A ST", "B ST", "one", "1"], ["A ST", "C ST", "near", "3 2"], ["A ST", "D ST", "near", "2 3 4"], ["A ST", "FAR ST", "one", "4"]],
                      "dead_animals.csv": [extract.OUT] + [[t, k, "Closed", "intersection", "", a, b, "", "x"] for t, k, a, b in dead]}
            def save():
                for name, rows in tables.items():
                    with open(os.path.join(d, name), "w", newline="", encoding="utf-8") as fh:
                        csv.writer(fh).writerows(rows)
            save()
            city = eyes.read(d)
            self.assertEqual((list(city.kind), list(city.ward), list(city.spot), city.of), ([3, 0, 0], [1, 3, 3], [0, 0, 1, 1], [(0,), (1, 2)]))      # two names, one place
            np.testing.assert_allclose(city.events, [1, 0.5, 0.5])
            np.testing.assert_allclose(city.busy, np.log([1, 8, 10]))
            self.assertEqual(sorted(zip(*(v.tolist() for v in city.near))), [(0, 1), (1, 0)])        # about 120 m apart
            self.assertEqual(city.spans[0][0], 0)
            seen = eyes.corners(city, eyes.follow(city, eyes.day_by_hour(city.hours)))
            np.testing.assert_allclose(seen.second, [1, 0.5, 0.5])
            tables["dead_animals.csv"].append(["2024-05-01 08:00:00", "wildlife", "Closed", "intersection", "", "NEW ST", "NEWER ST", "", "x"])
            save()
            self.assertIn("run tools/places again", run(eyes, d)[2])

    def test_hidden_until_asked(self):
        made, _ = eyes.invent(self.invented(), self.DAY, *eyes.WORLDS[1][1:], np.random.default_rng(3))
        half = made.spans[0][1] / 2
        made = made._replace(near=self.invented().near, spans=((0.0, half), (half, 2 * half)))
        was, eyes.read, shown, eyes.reveal = eyes.read, lambda data: made, eyes.reveal, lambda *a: self.fail("the answer was shown")
        try:
            code, out, err = run(eyes, "--cities", "1", "--boot", "100")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("The answer is hidden", out)
            self.assertRegex(out, "The method can be used|the answer stays unknown")
            eyes.reveal = shown
            code, out, err = run(eyes, "--reveal", "--boot", "100")
            self.assertEqual((code, err), (0, ""))
            for words in ("1  with other requests", "2  local streets to major arterials", "1  within 6 hours", "2  2022 to 2026", "1  a corner within 250 m counts as well", "everywhere"):
                self.assertIn(words, out)
            self.assertNotIn("nan", out)
            self.assertRegex(out, r"2  local streets to major arterials \(log\).* it isn't who calls")
            keep = (made.kind[made.spot] != 0) | (made.hours < half) | (made.spot % 12 == 0)            # later on hardly any of the major arterials
            made = made._replace(spot=made.spot[keep], hours=made.hours[keep])
            events = eyes.events_in(made, made.spans[1:])
            code, out, err = run(eyes, "--reveal", "--boot", "100")
            self.assertRegex(out, rf"2  2022 to 2026 .*\) +\{math.log(events[made.kind == 0].sum() / events[made.kind == 3].sum()):+.2f} \(")
        finally:
            eyes.read, eyes.reveal = was, shown
        for wrong in (["--cities"], ["--cities", "0"], ["--boot", "x"], ["--open"]):
            self.assertEqual(run(eyes, *wrong)[0], 1)
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("could not read the inputs", run(eyes, d)[2])


class Cancelled(unittest.TestCase):
    """Needs numpy, like tools/explain."""

    @classmethod
    def setUpClass(cls):
        global cancelled
        OddPlaces.setUpClass()
        cancelled = load("cancelled")

    HOLES, rows, invented, files, city = Explain.HOLES, Explain.rows, OddPlaces.invented, OddPlaces.files, Explain.city

    def some(self, n=2500, seed=1, wards=6, spots=60):
        """Reports at random, half of them at addresses, many of the others at the same few corners."""
        rng = np.random.default_rng(seed)
        hours = np.sort(rng.uniform(0, 9000, n))
        spot = np.where(rng.random(n) < 0.5, -1, rng.integers(-1, spots, n))
        ward = np.where(spot >= 0, spot % wards, rng.integers(0, wards, n))
        near = np.array([(a, b) for a in range(spots) for b in (a - 2, a - 1, a + 1, a + 2) if 0 <= b < spots])
        rng.shuffle(near)
        nearest = np.array([[(w + 1) % wards, (w + 2) % wards, (w + 3) % wards, -1] for w in range(wards)])
        return cancelled.Reports(ward, hours, (hours // 720).astype(int), (spot < 0) & (rng.random(n) < 0.8), rng.random(n) < 0.3, spot, [(k,) for k in range(spots)],
                                 tuple(near.T), nearest, ((0.0, 4000.0), (4500.0, 9000.0)))

    def test_first_reports(self):
        d = self.some(600)
        for days in (3, 14):
            by_hand = [n for n in range(600) if d.spot[n] >= 0 and any(a <= d.hours[n] - 336 and d.hours[n] + 24 * days <= b for a, b in d.spans)
                       and not any(d.spot[m] == d.spot[n] and 0 < d.hours[n] - d.hours[m] <= 336 for m in range(600))]
            self.assertGreater(len(by_hand), 20)
            self.assertEqual(cancelled.firsts(d, days).tolist(), by_hand)

    def test_before_and_after(self):
        d = self.some()
        first = cancelled.firsts(d, 3)[::7]
        for start, end, which in ((0, 3, np.ones(2500, dtype=bool)), (0, 3, d.address), (1, 2, ~d.address)):
            for nearest in (False, True):
                by_hand = []
                for n in first:
                    def count(at, a, b):                                                       # before, after
                        gap = d.hours[n] - d.hours[at & which]
                        return np.array([((gap > a * 24) & (gap <= b * 24)).sum(), ((-gap > a * 24) & (-gap <= b * 24)).sum()])
                    mine = d.ward == d.ward[n]
                    others = np.isin(d.ward, d.nearest[d.ward[n]]) if nearest else ~mine
                    part = count(mine, 0, 90).sum() / count(others, 0, 90).sum()
                    before, after = count(mine & (d.spot != d.spot[n]), start, end) - part * count(others, start, end)
                    by_hand.append(before - after)
                np.testing.assert_allclose(cancelled.excess(d, first, start, end, which, nearest), by_hand, atol=1e-9)
        xy = np.random.default_rng(3).uniform(0, 3000, (60, 2))
        xy[7] = xy[8]                                                                           # two corners in one place aren't one corner
        few = d._replace(xy=xy, spans=((0.0, 9000.0),))
        sums, many = np.zeros((2, 2, 8)), [0, 0]
        for n in cancelled.firsts(few, 7):
            g = 0 if d.cancelled[n] else 1
            many[g] += 1
            for m in np.flatnonzero((d.spot >= 0) & (np.arange(2500) != n)):
                gap = abs(d.hours[m] - d.hours[n]) / 24
                far = math.dist(xy[d.spot[m]], xy[d.spot[n]])
                ring = 0 if d.spot[m] == d.spot[n] else 1 + sum(far > r for r in cancelled.RINGS[1:])
                sums[g, 0, ring] += 1e-3 / 24 < gap <= 1
                sums[g, 1, ring] += 6 < gap <= 7
        for g, got in enumerate(cancelled.how_far(few)):
            np.testing.assert_allclose(got, np.stack([sums[g, 0] - sums[g, 1], sums[g, 1]], 1) / many[g], atol=1e-9)
        near = [sum((0 < d.hours[n] - d.hours[m] <= 72) * 1.0 - (0 < d.hours[m] - d.hours[n] <= 72) for m in range(2500)
                    if d.spot[m] >= 0 and 1 <= abs(d.spot[m] - d.spot[n]) <= 2) for n in first]
        self.assertGreater(np.abs(near).sum(), 5)
        np.testing.assert_allclose(cancelled.close_by(d, first, 3), near)

    def test_wards_with_a_new_name(self):
        d = self.some()
        ward = np.where(d.hours < 5000, d.ward, d.ward + 6)                                     # all of them get a new name one day
        ward[d.hours < 20] = 12                                                                 # nobody knows where that is
        d = d._replace(ward=ward, nearest=np.concatenate([d.nearest, d.nearest + 6, np.full((1, 4), -1)]))
        first = np.arange(2500)
        alone = d.nearest.copy()
        alone[4] = -1                                                                           # a ward that has no others near it
        without = cancelled.settled(d._replace(nearest=alone), first, 3)
        ok, hours = cancelled.settled(d, first, 3), d.hours
        self.assertTrue(ok[ward == 4].any() and not without[ward == 4].any() and (without == ok)[ward != 4].all())
        self.assertTrue(ok[((hours > 200) & (hours < 4850)) | ((hours > 5150) & (hours < 8850))].all())
        self.assertFalse(ok[(np.abs(hours - 5000) < 72) | (hours < 20)].any())
        seen = []
        was, cancelled.excess = cancelled.excess, lambda d, first, *a: seen.append(first) or np.zeros(len(first))
        try:
            cancelled.share(d, 100, 3), cancelled.share(d, 100, 3, need=14)
        finally:
            cancelled.excess = was
        for got, days in zip(seen, (3, 14)):
            every = cancelled.firsts(d, days)
            self.assertEqual(got.tolist(), every[cancelled.settled(d, every, days)].tolist())
        self.assertLess(len(seen[1]), len(seen[0]))

    def test_company(self):
        d = self.some(900)
        for which in (np.ones(900, dtype=bool), ~d.cancelled):
            by_hand = {True: [0, 0], False: [0, 0]}
            first = cancelled.firsts(d, 7)
            for n in first[cancelled.settled(d, first, 7)]:
                gap = np.abs(d.hours - d.hours[n])[which & (d.ward == d.ward[n]) & (np.arange(900) != n)] / 24
                by_hand[bool(d.cancelled[n])][0] += not (gap <= 1).any()
                by_hand[bool(d.cancelled[n])][1] += not ((gap > 6) & (gap <= 7)).any()
            for gone, (share, low, high) in zip((True, False), cancelled.company(d, 200, which)):
                today, another = by_hand[gone]
                self.assertGreater(another, 20)
                self.assertAlmostEqual(share, 1 - today / another)
                self.assertTrue(low < share < high)
        d = self.some(9000, spots=4000, wards=20)._replace(spans=((0.0, 9000.0),))                # quiet enough for days without a report
        for w in (0, 1, 3):
            found = [cancelled.company(cancelled.invent(d, *cancelled.WORLDS[w][1:], np.random.default_rng(n)), 100)[0][0] for n in range(5)]
            self.assertAlmostEqual(np.mean(found), 0.632 * cancelled.WORLDS[w][1], delta=0.08)

    def test_the_nearest_wards(self):
        ward = np.repeat(np.arange(14), 50)
        xy = np.stack([ward % 7 * 1000.0, np.zeros(700)], 1) + np.random.default_rng(1).normal(0, 10, (700, 2))
        hours = np.tile(np.linspace(0, 100, 50), 14) + np.where(ward < 7, 0, 100)                 # new wards in the same places, later
        xy[::5] = np.nan                                                                       # reports at addresses
        xy[ward == 6] = np.nan                                                                  # one without any corner
        got = cancelled.nearest_wards(ward, hours, xy)
        self.assertEqual([sorted(got[w]) for w in (0, 3, 5, 9)], [[1, 2, 3, 4], [1, 2, 4, 5], [1, 2, 3, 4], [7, 8, 10, 11]])
        self.assertEqual(got[6].tolist(), [-1] * 4)
        self.assertEqual(sorted(cancelled.nearest_wards(ward[:150], hours[:150], xy[:150])[0]), [-1, -1, 1, 2])

    def test_the_verdict(self):
        mostly, some, nothing, open_ = cancelled.VERDICTS
        for got, want in (((0.5, 0.9), mostly), ((0.49, 0.9), open_), ((0.01, 0.49), some), ((0.01, 0.5), open_), ((0, 0.4), nothing), ((-0.1, 0.5), open_),
                          ((-0.3, -0.1), nothing), ((math.nan, math.nan), open_)):
            self.assertEqual(cancelled.verdict(*got), want, got)
        self.assertEqual(cancelled.both((0.7, 0.6, 0.8), (0.9, 0.8, 1)), mostly)
        self.assertEqual(cancelled.both((0.7, 0.6, 0.8), (0.1, 0.0, 0.2)), open_)

    def test_whole_months(self):
        month = np.repeat(np.arange(100), 30)
        mean, low, high = cancelled.average((month % 2).astype(float), month, 2000)
        self.assertEqual(mean, 0.5)
        self.assertAlmostEqual(high - low, 2 * 1.96 * 0.5 / 10, delta=0.02)                       # as for 100 months, not 3000 reports
        self.assertTrue(all(map(math.isnan, cancelled.average(np.zeros(0), np.zeros(0, dtype=int), 100))))

    def test_events_without_an_animal(self):
        spot, hours, gone = zip((0, 0, 1), (0, 71, 0), (0, 142, 1), (0, 214, 1), (0, 215, 1), (1, 10, 1), (-1, 11, 1), (1, 9000, 0), (0, 9000, 1))
        month = [2014 * 12 + 11] * 7 + [2015 * 12] * 2
        d = cancelled.Reports(None, np.array(hours, dtype=float), np.array(month), None, np.array(gone, dtype=bool), np.array(spot), [(0,), (1, 2)], None, None, None)
        got = cancelled.events_of(d)
        self.assertEqual((got.spot.tolist(), got.year.tolist(), got.gone.tolist()), ([0, 0, 0, 1, 1], [2014, 2014, 2015, 2014, 2015], [False, True, True, True, False]))
        by_year = cancelled.at_corners(d, got, ~got.gone, 4)
        self.assertEqual((by_year[2014].tolist(), by_year[2015].tolist(), by_year[2020].sum()), ([1, 0, 0, 0], [0, 0.5, 0.5, 0], 0))
        rng = np.random.default_rng(1)
        events = cancelled.Events(None, rng.integers(2013, 2016, 900), rng.random(900) < np.tile([0.1, 0.5, 0.9], 300))
        kind = np.tile([0, 1, 2], 300)
        keep = [cancelled.by_chance(events, kind, np.random.default_rng(n)) for n in (1, 2)]
        self.assertTrue((keep[0] != keep[1]).any() and (keep[0] & events.gone).any())
        for k in range(3):
            for y in (2013, 2014, 2015):
                at = (kind == k) & (events.year == y)
                self.assertEqual((~keep[0][at]).sum(), events.gone[at].sum())

    def test_invented_cities(self):
        d = self.some(60_000, spots=4000)._replace(spans=((0.0, 9000.0),))
        found = {}
        for w, (name, truth, busy) in enumerate(cancelled.WORLDS):
            made = cancelled.invent(d, truth, busy, np.random.default_rng(w))
            self.assertEqual((made.address.sum(), made.spot[made.address].max()), (d.address.sum(), -1))
            self.assertAlmostEqual(made.cancelled[~made.address].sum() / d.cancelled[cancelled.firsts(d, 3)].sum(), 1, delta=0.08)
            first = cancelled.firsts(made, 3)
            self.assertGreater(len(first), 0.85 * (~made.address).sum())                         # each at a corner of its own, so nearly all are first
            found[name] = cancelled.share(made, 100)[0][0]
        none, every, _, half, *_ = found.values()
        self.assertTrue(abs(none) < 0.35 and abs(every - 1) < 0.35 and abs(half - 0.5) < 0.35, found)

    def test_from_the_files(self):
        with tempfile.TemporaryDirectory() as d:
            ids = self.files(d)
            path = os.path.join(d, "dead_animals.csv")
            with open(path, newline="", encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            for n, r in enumerate(rows):
                r["ward"] = f"Somewhere ({n % 3})" if n > 1 else ""
                r["status"] = "Cancelled" if n % 4 == 1 else "Closed"
            last = dict(rows[-1])
            rows += [dict(last, created="2020-05-05 08:00:00", place="postal", fsa="M1M", street_a="", street_b="", ward="Somewhere (2)", status="Closed"),
                     dict(last, created="2012-12-05 08:00:00"), dict(last, created="2020-05-05 08:00:00", kind="domestic")]           # too early, and a pet
            def save():
                with open(path, "w", newline="", encoding="utf-8") as fh:
                    out = csv.DictWriter(fh, extract.OUT)
                    out.writeheader()
                    out.writerows(rows)
            save()
            got, city, lost = cancelled.read(d)
            self.assertEqual((lost, got.address.sum(), city.P.ids), (2, 1, ids))
            inside = [r for r in rows if r["kind"] == "wildlife" and "2013" <= r["created"] < "2026-12"]
            self.assertEqual((len(got.ward), got.cancelled.sum()), (len(inside), sum(r["status"] == "Cancelled" for r in inside)))
            self.assertEqual(len(set(got.ward.tolist())), 5)                                  # two that don't say where are not from the same ward
            self.assertEqual(sum(v.sum() for v in cancelled.at_corners(got, cancelled.events_of(got), True, len(ids)).values()), cancelled.odd.total(city, cancelled.odd.YEARS).sum())
            rows.append(dict(last, created="2020-05-05 08:00:00", street_a="NEW ST", street_b="NEWER ST"))
            save()
            self.assertIn("could not read the inputs", run(cancelled, d)[2])

    def whole(self, never=()):
        """A city with some odd corners, and its reports. never: the corners where nearly all reports were cancelled."""
        city, rng = self.invented(per_ward=40)
        for y in odd.YEARS:
            city.events[y][[i for i, k in enumerate(city.P.kind) if k <= 1][::9]] *= 6
        spot, hours, month = [], [], []
        for y in odd.YEARS:
            start = (datetime.datetime(y, 1, 1) - datetime.datetime(2013, 1, 1)).total_seconds() / 3600
            for n in np.flatnonzero(city.events[y]):
                for t in rng.uniform(0, 300 * 24, int(city.events[y][n])):
                    spot.append(n), hours.append(start + t), month.append(y * 12 + int(t // 720))
        spot, n = np.array(spot), len(spot)
        gone = rng.random(n) < np.where(np.isin(spot, never), 0.95, 0.3)
        spot, hours, month, gone = (np.concatenate([v, w]) for v, w in ((spot, np.full(n, -1)), (hours, hours), (month, month), (gone, gone)))          # and as many at addresses
        near = np.array([(a, b) for b, got in enumerate(city.near.of) for a in got if a != b])
        d = cancelled.Reports(np.concatenate([city.P.ward[spot[:n]]] * 2), hours, month, spot < 0, gone, spot, [(k,) for k in range(len(city.P.ids))], tuple(near.T),
                              np.array([[(w + k) % 25 + 1 for k in range(4)] for w in range(26)]), ((0.0, 77_000.0), (79_000.0, 122_000.0)), np.array([r["xy"] for r in city.rows]))
        return d, city._replace(events=cancelled.at_corners(d, cancelled.events_of(d), True, len(city.P.ids))), 0

    def test_hidden_until_asked(self):
        made = self.whole()
        was, cancelled.read = cancelled.read, lambda data: made
        shown = cancelled.why, cancelled.after, cancelled.matters
        cancelled.why = cancelled.after = cancelled.matters = lambda *a: self.fail("the answer was shown")
        try:
            code, out, err = run(cancelled, "--cities", "1", "--boot", "100")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("The answer is hidden", out)
            cancelled.why, cancelled.after, cancelled.matters = shown
            code, out, err = run(cancelled, "--reveal", "--boot", "100", "--draws", "12")
            self.assertEqual((code, err), (0, ""))
            for words in ("THE VERDICT: ", "1 day ", "14 days", "only addresses", "corners up to 250 m away", "2022 to 2026", "10 to 14 days", "AFTER THE ANSWER", "the same corner", "more than 8000 m", "it stands", "it holds"):
                self.assertIn(words, out)
            self.assertNotIn("nan", out)
            self.assertNotIn("IT DOES NOT STAND: cancelled events pile up", out)
            d, city, _ = made
            was_odd = cancelled.odd.judge(city, cancelled.odd.total(city, cancelled.odd.YEARS), cancelled.odd.total(city, cancelled.odd.RECENT))
            made = self.whole(never=[n for n, _ in cancelled.odd.listed(city, was_odd.more, was_odd.extra)][:15])
            code, out, err = run(cancelled, "--reveal", "--boot", "100", "--draws", "12")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("IT DOES NOT STAND: cancelled events pile up", out)
            self.assertGreaterEqual(out.count("   NO "), 8)
        finally:
            cancelled.read, (cancelled.why, cancelled.after, cancelled.matters) = was, shown
        for wrong in (["--cities"], ["--draws", "0"], ["--boot", "x"], ["--open"]):
            self.assertEqual(run(cancelled, *wrong)[0], 1)
        with tempfile.TemporaryDirectory() as d:
            self.assertIn("could not read the inputs", run(cancelled, d)[2])


class Fetch(unittest.TestCase):
    def test_records_from_a_stream(self):
        items = [{"a": "x, [1] é", "b": [1, {"c": 2}]}, {"a": 'say "value": [', "b": []}, {"n": 3}]
        body = json.dumps({"head": {"at": [0]}, "value": items, "tail": 1}, ensure_ascii=False).encode()
        for step in (1, 2, 7, 1000):
            self.assertEqual(list(fetch.records(io.BytesIO(body), step=step)), items)
        self.assertEqual(list(fetch.records(io.BytesIO(b'{"value": []}'))), [])
        for bad in (body[:-20], b'{"value": [{"a": 1}, {"a": ', b"<html>", b""):
            with self.assertRaises(ValueError):
                list(fetch.records(io.BytesIO(bad), step=5))
        with self.assertRaises(ValueError):
            list(fetch.records(io.BytesIO(body), limit=10))

    def test_limits_keep_no_names(self):
        full = by_law("Main Street", "A Road and B Road", 40, ("2020-01-01", "Added"))
        full["Owner2"] = "Somebody"
        full["regulationActions"][0]["regulationOwner"] = "Somebody"
        full["geoData"] = [{"from": "Main St", "to": "A Rd", "lat": 43.7, "lon": -79.4, "geoID": 7}]
        parking = {"tableData": [{"key": "Highway", "value": "Main Street"}, {"key": "Maximum Period Permitted", "value": "1 hour"}]}
        got = fetch.limits([parking, full, {"tableData": None}])
        self.assertEqual(len(got), 1)
        self.assertNotIn("Somebody", json.dumps(got))
        self.assertEqual(got[0]["geoData"], [{"from": "Main St", "to": "A Rd", "lat": 43.7, "lon": -79.4}])
        self.assertEqual(got[0]["regulationActions"], [{"regulationEffective": "2020-01-01", "regulationAction": "Added"}])

    def test_usable(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f")
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("SR2025.csv", "a")
            self.assertTrue(fetch.usable(p, "year") and fetch.usable(p, "zip"))
            self.assertFalse(fetch.usable(p, "shp"))
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("A.SHP", "a")
                z.writestr("A.dbf", "a")
            self.assertTrue(fetch.usable(p, "shp"))
            self.assertFalse(fetch.usable(p, "year"))
            with open(p, "w") as f:
                f.write("<html>maintenance</html>")
            self.assertFalse(any(fetch.usable(p, w) for w in ("year", "zip", "shp", "csv:geometry")))
            with open(p, "w") as f:
                f.write("_id,NAME,geometry\n1,x,{}\n")
            self.assertFalse(fetch.usable(p, "csv:geometry"))   # cut off after one row
            with open(p, "w") as f:
                f.write('"_id","NAME","geometry"\n' + '1,x,"{""a"": 1}"\n' * 1000)
            self.assertTrue(fetch.usable(p, "csv:geometry"))
            with open(p, "w") as f:
                f.write("_id,NAME\n" + "1,x\n" * 1000)
            self.assertFalse(fetch.usable(p, "csv:geometry"))   # no geometry column
            self.assertTrue(fetch.usable(p, "csv:NAME"))
            with open(p, "w") as f:
                f.write("_id,geometry\n" + "1,x\n" * 25)
            self.assertTrue(fetch.usable(p, "csv:geometry:25"))   # a table known to be short: the wards
            self.assertFalse(fetch.usable(p, "csv:geometry:26") or fetch.usable(p, "csv:geometry"))
            self.assertFalse(fetch.usable(os.path.join(d, "missing"), "csv:geometry"))

    def test_a_download_cut_off(self):
        class Answer(io.BytesIO):
            headers = {}

        class Opener:
            def open(self, req, timeout):
                return answer
        real, url = fetch.OPENER, "https://ckan0.cf.opendata.inter.prod-toronto.ca/x"
        fetch.OPENER = Opener()
        try:
            for said, good in (("5", True), (None, True), ("9", False)):
                answer = Answer(b"12345")
                answer.headers = {"Content-Length": said} if said else {}
                if good:
                    self.assertEqual(fetch.get(url, 5), b"12345")
                else:
                    with self.assertRaisesRegex(ValueError, "got 5 of 9 bytes"):
                        fetch.get(url, 5)
            answer = Answer(b"123456")
            with self.assertRaisesRegex(ValueError, "larger than"):
                fetch.get(url, 5)
        finally:
            fetch.OPENER = real

    def test_check_refuses_other_hosts(self):
        fetch.check("https://ckan0.cf.opendata.inter.prod-toronto.ca/x")
        for bad in ("http://ckan0.cf.opendata.inter.prod-toronto.ca/x", "https://example.com/x", "file:///etc/passwd",
                    "https://www.toronto.ca.example.com/x"):
            with self.assertRaises(ValueError):
                fetch.check(bad)


if __name__ == "__main__":
    unittest.main()
