"""Shared by the tools: reading the extracted table and merging reports into events."""
import collections, csv, datetime, struct, zipfile

MAX_SHP = 256 * 1024 * 1024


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
