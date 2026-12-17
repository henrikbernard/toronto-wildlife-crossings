#!/usr/bin/env python3
"""Tests for the tools. Run: python3 -I test/test_tools.py"""
import contextlib, csv, datetime, importlib.machinery, importlib.util, io, json, os, struct, sys, tempfile, unittest, zipfile

sys.dont_write_bytecode = True  # loading tools/extract would otherwise leave tools/__pycache__

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load(name):
    loader = importlib.machinery.SourceFileLoader(name, os.path.join(ROOT, "tools", name))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


extract, hotspots, places, mapper, fetch = (load(n) for n in ("extract", "hotspots", "places", "map", "fetch"))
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
            for bad in ("-1", "nan", "inf", "soon"):
                self.assertEqual(run(hotspots, "--days", bad, path)[0], 1)
                self.assertEqual(run(mapper, "--days", bad)[0], 1)
            self.assertEqual(run(hotspots, "--bogus")[0], 1)


def crossing(ident, desc, lat, lon):
    return {"INTERSECTION_ID": ident, "INTERSECTION_DESC": desc,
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
        self.idx, self.skipped = places.index([
            crossing("1", "Main St / O'Connor Dr", 43.70, -79.40),
            crossing("1", "Main St / O'Connor Dr", 43.70, -79.40),          # the same place, second level
            crossing("2", "Main St / Creek Trl / Side Rd", 43.71, -79.40),
            crossing("4", "Creek Trl / Park Trl", 43.72, -79.41),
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
        ], lines)

    def test_index(self):
        self.assertEqual(self.skipped, 2)
        self.assertEqual(self.idx[("MAIN ST", "OCONNOR DR")], [(43.70, -79.40, True)])
        self.assertIn(("CREEK TRL", "SIDE RD"), self.idx)   # every pair of a three-way meeting
        self.assertNotIn(("LOST RD", "NOWHERE ST"), self.idx)

    def test_locate(self):
        self.assertEqual(places.locate("O'CONNOR DR", "MAIN ST", self.idx), ["one", "road", "43.700000", "-79.400000", "0", ""])
        self.assertEqual(places.locate("CREEK TRL", "PARK TRL", self.idx)[:2], ["one", "offroad"])
        near = places.locate("SPLIT RD", "WIDE AVE", self.idx)
        self.assertEqual(near[:4], ["near", "road", "43.730250", "-79.420000"])
        self.assertEqual(near[4], "56")
        far = places.locate("LONG RD", "WINDING RD", self.idx)
        self.assertEqual((far[0], far[2], far[3]), ("several", "", ""))
        self.assertEqual(far[5], "43.600000 -79.500000 road;43.610000 -79.500000 offroad")
        self.assertAlmostEqual(int(far[4]), 1112, delta=3)
        self.assertEqual(places.locate("MAIN ST", "NO SUCH ST", self.idx), ["none", "", "", "", "", ""])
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
                w.writerow(["INTERSECTION_ID", "INTERSECTION_DESC", "geometry"])
                w.writerow(["1", "A Ave / B St", '{"type": "MultiPoint", "coordinates": [[-79.4, 43.7]]}'])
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
            self.assertEqual(got, [places.OUT, ["A AVE", "B ST", "one", "road", "43.700000", "-79.400000", "0", ""],
                                   ["A AVE", "Z ST", "none", "", "", "", "", ""]])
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

    def test_nice(self):
        self.assertEqual(mapper.nice("O'CONNOR DR"), "O'Connor Dr")
        self.assertEqual(mapper.nice("SEWELL'S RD"), "Sewell's Rd")
        self.assertEqual(mapper.nice("BAYVIEW AVE"), "Bayview Ave")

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


class Fetch(unittest.TestCase):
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
            self.assertFalse(any(fetch.usable(p, w) for w in ("year", "zip", "shp", "csv")))
            with open(p, "w") as f:
                f.write("_id,NAME,geometry\n1,x,{}\n")
            self.assertFalse(fetch.usable(p, "csv"))   # cut off after one row
            with open(p, "w") as f:
                f.write('"_id","NAME","geometry"\n' + '1,x,"{""a"": 1}"\n' * 1000)
            self.assertTrue(fetch.usable(p, "csv"))
            with open(p, "w") as f:
                f.write("_id,NAME\n" + "1,x\n" * 1000)
            self.assertFalse(fetch.usable(p, "csv"))   # no geometry column
            self.assertFalse(fetch.usable(os.path.join(d, "missing"), "csv"))

    def test_check_refuses_other_hosts(self):
        fetch.check("https://ckan0.cf.opendata.inter.prod-toronto.ca/x")
        for bad in ("http://ckan0.cf.opendata.inter.prod-toronto.ca/x", "https://example.com/x", "file:///etc/passwd",
                    "https://www.toronto.ca.example.com/x"):
            with self.assertRaises(ValueError):
                fetch.check(bad)


if __name__ == "__main__":
    unittest.main()
