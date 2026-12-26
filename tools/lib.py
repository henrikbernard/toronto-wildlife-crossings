"""Shared by the tools: reading the extracted table and merging reports into events."""
import collections, concurrent.futures, csv, datetime, math, multiprocessing, os, struct, zipfile

MAX_SHP = 256 * 1024 * 1024
# The city's kinds of street, ranked: a crossing's road class is that of the biggest
# street reaching it. Anything not listed (trails, rivers, "Other") is 0, offroad.
RANK = {"Expressway": 6, "Expressway Ramp": 6, "Major Arterial": 5, "Major Arterial Ramp": 5,
        "Minor Arterial": 4, "Minor Arterial Ramp": 4, "Collector": 3, "Collector Ramp": 3, "Local": 2,
        "Laneway": 1, "Access Road": 1, "Other Ramp": 1, "Busway": 1}
CLASSES = {6: "expressway", 5: "major arterial", 4: "minor arterial", 3: "collector", 2: "local", 1: "lane", 0: "offroad"}
# The city's own classes for an intersection where streets meet (city_class in
# crossings.csv). Its file lists half as many places again that aren't that: a street
# meeting a trail, a walkway, a lane, a river or a railway, or passing over or under
# something. Hardly anyone names those in a report, so they are listed but never
# counted as intersections when rates are compared.
STREETS = ("major", "minor")


def events(rows, days):
    """rows: (place, datetime) pairs. Returns {place: [event start times]}.

    Reports at the same place less than `days` after the one before belong to the
    same event, since several people often report the same animal.
    """
    by = collections.defaultdict(list)
    for where, when in rows:
        by[where].append(when)
    gap = datetime.timedelta(days=days)
    out = {}
    for where, times in by.items():
        times.sort()
        kept = [times[0]]
        last = times[0]
        for t in times[1:]:
            if t - last >= gap:
                kept.append(t)
            last = t  # a chain of reports stays one event
        out[where] = kept
    return out


def wildlife_at_intersections(path, first_year, last_year=None):
    """((street_a, street_b), datetime) for each wildlife report placed at an intersection."""
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["kind"] != "wildlife" or r["place"] != "intersection":
                continue
            when = datetime.datetime.strptime(r["created"], "%Y-%m-%d %H:%M:%S")
            if when.year < first_year or (last_year is not None and when.year > last_year):
                continue
            out.append(((r["street_a"], r["street_b"]), when))
    return out


def shapefile_polygons(data):
    """Rings of every polygon record in the bytes of a .shp file: [[ring, ...], ...]."""
    if len(data) < 100 or struct.unpack(">i", data[:4])[0] != 9994:
        raise ValueError("not a shapefile")
    polys = []
    off = 100
    while off + 8 <= len(data):
        length = struct.unpack(">i", data[off + 4:off + 8])[0] * 2
        rec = data[off + 8:off + 8 + length]
        off += 8 + length
        if length < 4 or len(rec) < length:
            raise ValueError("shapefile record cut short")
        if struct.unpack("<i", rec[:4])[0] not in (5, 15, 25):  # polygon, with or without Z/M
            continue  # e.g. an empty "null shape"
        if length < 44:
            raise ValueError("shapefile polygon cut short")
        nparts, npoints = struct.unpack("<ii", rec[36:44])
        if nparts < 1 or npoints < 1 or 44 + 4 * nparts + 16 * npoints > len(rec):
            raise ValueError("shapefile polygon larger than its record")
        starts = list(struct.unpack(f"<{nparts}i", rec[44:44 + 4 * nparts])) + [npoints]
        if starts[0] != 0 or any(a >= b for a, b in zip(starts, starts[1:])):
            raise ValueError("shapefile polygon with parts out of order")
        base = 44 + 4 * nparts
        xy = struct.unpack(f"<{2 * npoints}d", rec[base:base + 16 * npoints])
        polys.append([[(xy[2 * k], xy[2 * k + 1]) for k in range(a, b)] for a, b in zip(starts, starts[1:])])
    return polys


def read_shp(zpath):
    """Polygons of the one shapefile inside a zip, as shapefile_polygons gives them (lon, lat)."""
    with zipfile.ZipFile(zpath) as z:
        shp = [i for i in z.infolist() if i.filename.lower().endswith(".shp")]
        if len(shp) != 1 or shp[0].file_size > MAX_SHP:
            raise ValueError("expected one .shp of reasonable size in the zip")
        with z.open(shp[0]) as f:
            data = f.read(MAX_SHP + 1)
    return shapefile_polygons(data)


def rate(counts):
    return sum(counts) / len(counts) if counts else float("nan")


def ratio(near, far):
    """Events per crossing in the first group, divided by events per crossing in the
    second. Infinite if only the first has events; not a number if neither group has any, or one is empty."""
    if not near or not far:
        return float("nan")
    n, f = rate(near), rate(far)
    if f > 0:
        return n / f
    return float("inf") if n > 0 else float("nan")


def pooled(groups):
    """One ratio for many groups of (first, second) counts: the first groups' events
    over the events they would have at their own group's second rate. Whatever
    the groups were formed by (road class, traffic volume) is thereby held equal."""
    seen = expected = 0.0
    for near, far in groups:
        if not near or not far:
            continue
        seen += sum(near)
        expected += len(near) * rate(far)
    if expected > 0:
        return seen / expected
    return float("inf") if seen > 0 else float("nan")


def interval(stat, groups, boot, rng):
    """95% bootstrap interval of stat(groups); groups is a list of (first, second) count
    lists, each drawn again with replacement on its own."""
    got = []
    for _ in range(boot):
        v = stat([(rng.choices(n, k=len(n)) if n else n, rng.choices(f, k=len(f)) if f else f) for n, f in groups])
        got.append(v)
    # A resample with no events far away gives an infinite ratio, and that belongs in
    # the range. One with no events at all gives nothing; if that happens at all
    # often the data are too thin for an interval.
    if sum(math.isnan(v) for v in got) > boot // 20:
        return float("nan"), float("nan")
    got = [v for v in got if not math.isnan(v)]
    got.sort()
    return got[int(0.025 * (len(got) - 1))], got[int(math.ceil(0.975 * (len(got) - 1)))]


def nice(name):
    """BAYVIEW AVE -> Bayview Ave; O'CONNOR -> O'Connor; SEWELL'S -> Sewell's; MCCOWAN -> McCowan."""
    words = []
    for w in name.split():
        head, sep, tail = w.partition("'")
        head = "Mc" + head[2:].capitalize() if head.upper().startswith("MC") else head.capitalize()
        words.append(head + sep + (tail.capitalize() if len(tail) > 1 else tail.lower()))
    return " ".join(words)


def crossing_events(reports, places, days, compared):
    """Tie reports to crossings, then merge them into events.

    reports: ((street_a, street_b), datetime) pairs; places: the rows of places.csv by
    pair; compared: the crossing ids that count. Returns
      {crossing id: [(event start, share), ...]}  and  {reason: events not given to any}.
    Reports are tied to their crossing first and merged afterwards, so two reports of
    one animal count once even if they name different pairs of the streets that meet
    there. A pair that meets at several crossings close together shares each event
    equally between those of them that are compared (share 1/2, 1/3, ...): the report
    doesn't say which carriageway.
    """
    rows = []
    for pair, when in reports:
        p = places.get(pair)
        if p is None:
            raise ValueError(f"places.csv has no row for {' / '.join(pair)}: run tools/places again")
        ids = sorted(set(p["ids"].split()))
        if p["match"] not in ("one", "near"):
            key = ("lost", p["match"], pair)
        elif not ids:
            key = ("lost", "no id", pair)
        else:
            good = tuple(i for i in ids if i in compared)
            key = ("at", good) if good else ("lost", "elsewhere", tuple(ids))
        rows.append((key, when))
    at = collections.defaultdict(list)
    lost = collections.Counter()
    for key, times in events(rows, days).items():
        if key[0] == "at":
            for ident in key[1]:
                at[ident] += [(t, 1 / len(key[1])) for t in times]
        else:
            lost[key[1]] += len(times)
    return at, lost


_work = None


def spread(work, jobs):
    """[work(job) for job in jobs], on all processors where the system can do that simply. The
    order stays; work must not depend on what another job did."""
    global _work
    jobs, workers = list(jobs), os.cpu_count() or 1
    if "fork" not in multiprocessing.get_all_start_methods() or workers < 2 or len(jobs) < 2:
        return [work(j) for j in jobs]
    _work = work      # the children are copies of this process, so they find it here
    try:
        with concurrent.futures.ProcessPoolExecutor(workers, multiprocessing.get_context("fork")) as pool:
            return list(pool.map(_do, jobs, chunksize=max(1, len(jobs) // (8 * workers))))
    finally:
        _work = None


def _do(job):
    return _work(job)
